# -*- coding: utf-8 -*-
"""
Etude V0.2 : flanc allege.
  - plateforme ramenee a 260 mm de profondeur  -> hors-tout 475 au lieu de 560
  - 5 niveaux de rainure au lieu de 9, partages entre plateforme et marche haute
  - 1 boulon par piece et par cote au lieu de 2
  - recherche du plus grand ajour possible dans ce qui reste libre

N'ecrit rien dans la scene : calcul pur + rapport chiffre.
Repere du plan : X = profondeur (0 = cote entree), Z = hauteur.
"""
import math

# ---------------------------------------------------------------- parametres
TH        = 18.0
W_TOT     = 460.0
HEIGHT    = 900.0
DADO_D    = 6.0
DADO_H    = TH + 0.4
CBORE_D   = 12.0
RHO       = 680e-9          # kg/mm3, contreplaque bouleau

MARGE_BORD  = 45.0          # matiere mini entre ajour et bord du panneau
MARGE_USIN  = 30.0          # matiere mini entre ajour et rainure/percage

# --- V0.1 de reference -----------------------------------------------------
V01 = dict(
    depth=560.0, top_x=185.0,
    pieces={'P05': (40.0, 190.0), 'P04': (130.0, 305.0), 'P03': (200.0, 545.0)},
    bolts={'P05': [75.0, 155.0], 'P04': [170.0, 265.0], 'P03': [250.0, 495.0]},
    niveaux={'P05': [165.0, 130.0, 95.0],
             'P04': [315.0, 255.0, 200.0],
             'P03': [465.0, 385.0, 305.0]},
    rails={'P06': (165.0, 183.0, 710.0, 780.0, 174.0, [730.0, 760.0]),
           'P07': (530.0, 548.0, 795.0, 885.0, 539.0, [820.0, 860.0]),
           'P08': (70.0,   88.0,  30.0, 120.0,  79.0, [55.0,  95.0]),
           'P09': (520.0, 538.0,  30.0, 120.0, 529.0, [55.0,  95.0])},
)

# --- V0.2 proposee ---------------------------------------------------------
# Niveaux de rainure partages : la marche haute en config A et la plateforme
# en config C occupent la MEME rainure (315). D'ou 5 rainures au lieu de 9.
DEC = 85.0                                  # recul du cote comptoir (560 -> 475)
V02 = dict(
    depth=475.0, top_x=185.0,
    pieces={'P05': (40.0, 190.0), 'P04': (130.0, 305.0), 'P03': (200.0, 460.0)},
    bolts={'P05': [115.0], 'P04': [215.0], 'P03': [330.0]},   # 1 boulon / cote
    niveaux={'P05': [165.0], 'P04': [315.0, 265.0], 'P03': [465.0, 390.0, 315.0]},
    rails={'P06': (165.0, 183.0, 710.0, 780.0, 174.0, [730.0, 760.0]),
           'P07': (530.0 - DEC, 548.0 - DEC, 795.0, 885.0, 539.0 - DEC, [820.0, 860.0]),
           'P08': (70.0,        88.0,         30.0, 120.0,  79.0,       [55.0, 95.0]),
           'P09': (520.0 - DEC, 538.0 - DEC,  30.0, 120.0, 529.0 - DEC, [55.0, 95.0])},
)

CONFIGS_V02 = {                     # (P05, P04, P03) : None = piece retiree
    'A': (165.0, 315.0, 465.0),
    'B': (165.0, 265.0, 390.0),
    'C': (165.0, None,  315.0),
}


# ---------------------------------------------------------------- geometrie
def profil(d):
    """Contour exterieur du flanc, sans les congés (suffisant pour l'etude)."""
    return [(0.0, 0.0), (d['depth'], 0.0), (d['depth'], HEIGHT), (d['top_x'], HEIGHT)]


def dans_panneau(x, z, d):
    """Le point est-il dans le trapeze ? Le bord d'entree est la seule oblique."""
    if not (0.0 <= z <= HEIGHT and x <= d['depth']):
        return False
    return x >= d['top_x'] * z / HEIGHT


def obstacles(d):
    """Rectangles interdits : rainures (ouvertes vers l'avant) + lamures."""
    obs = []
    for code, tops in d['niveaux'].items():
        x1 = d['pieces'][code][1]
        for top in tops:
            xf = d['top_x'] * (top - DADO_H) / HEIGHT       # bord avant a cette hauteur
            obs.append((xf - 5.0, x1, top - DADO_H, top, "rainure " + code))
    for code, (rx0, rx1, rz0, rz1, bx, bzs) in d['rails'].items():
        for bz in bzs:
            r = CBORE_D / 2.0
            obs.append((bx - r, bx + r, bz - r, bz + r, "lamure " + code))
    for code, xs in d['bolts'].items():
        for top in d['niveaux'][code]:
            for bx in xs:
                r = CBORE_D / 2.0
                obs.append((bx - r, bx + r, top - 9.0 - r, top - 9.0 + r,
                            "lamure " + code))
    return obs


def aire_panneau(d):
    """Aire du trapeze."""
    return (d['depth'] + (d['depth'] - d['top_x'])) / 2.0 * HEIGHT


def plus_grand_ajour(d, z_min=0.0, z_max=HEIGHT, pas=5.0):
    """Plus grand rectangle libre, par balayage + histogramme."""
    obs = obstacles(d)
    nx = int(d['depth'] / pas) + 1
    nz = int(HEIGHT / pas) + 1
    libre = [[False] * nx for _ in range(nz)]
    for iz in range(nz):
        z = iz * pas
        if not (z_min <= z <= z_max):
            continue
        for ix in range(nx):
            x = ix * pas
            # marge au bord du panneau
            if not (dans_panneau(x - MARGE_BORD, z, d) and
                    dans_panneau(x + MARGE_BORD, z, d) and
                    dans_panneau(x, z - MARGE_BORD, d) and
                    dans_panneau(x, z + MARGE_BORD, d)):
                continue
            m = MARGE_USIN
            if any(ox0 - m <= x <= ox1 + m and oz0 - m <= z <= oz1 + m
                   for ox0, ox1, oz0, oz1, _ in obs):
                continue
            libre[iz][ix] = True

    best = (0.0, None)
    haut = [0] * nx
    for iz in range(nz):
        for ix in range(nx):
            haut[ix] = haut[ix] + 1 if libre[iz][ix] else 0
        pile = []
        for ix in range(nx + 1):
            h = haut[ix] if ix < nx else 0
            deb = ix
            while pile and pile[-1][1] >= h:
                d0, h0 = pile.pop()
                w = (ix - d0) * pas
                ht = h0 * pas
                if w * ht > best[0] and w > 40.0 and ht > 40.0:
                    best = (w * ht, (d0 * pas, ix * pas,
                                     (iz - h0 + 1) * pas, (iz + 1) * pas))
                deb = d0
            pile.append((deb, h))
    return best


# ---------------------------------------------------------------- rapport
def bloc(titre):
    print("\n" + titre)
    print("-" * len(titre))


bloc("1. ENCOMBREMENT")
print("%-14s %-10s %-10s %-10s %-12s" % ("", "prof.", "larg.", "haut.", "empreinte"))
for nom, d in (("V0.1", V01), ("V0.2", V02)):
    print("%-14s %-10.0f %-10.0f %-10.0f %-12.0f cm2"
          % (nom, d['depth'], W_TOT, HEIGHT, d['depth'] * W_TOT / 100.0))
print("%-14s %-10s %-10s %-10s %-12s cm2"
      % ("reference", "387", "400", "902", "1548"))
print("gain V0.1 -> V0.2 : -%.0f mm de profondeur, -%.0f %% d'empreinte"
      % (V01['depth'] - V02['depth'],
         100.0 * (1 - V02['depth'] / V01['depth'])))

bloc("2. USINAGE DU FLANC")
for nom, d in (("V0.1", V01), ("V0.2", V02)):
    n_rain = sum(len(t) for t in d['niveaux'].values())
    n_boul = sum(len(d['bolts'][c]) * len(t) for c, t in d['niveaux'].items())
    n_rail = sum(len(r[5]) for r in d['rails'].values())
    print("%-6s %d rainures | %2d lamures d'ajustement + %d de traverses = %2d percages"
          % (nom, n_rain, n_boul, n_rail, n_boul + n_rail))

bloc("3. ERGONOMIE V0.2 (hauteurs de dessus, mm)")
for cfg, (p05, p04, p03) in CONFIGS_V02.items():
    niv = [0.0, p05] + ([p04] if p04 else []) + [p03]
    m = [niv[i + 1] - niv[i] for i in range(len(niv) - 1)]
    print("  %s  plateforme %3.0f  montees %s  (max %3.0f mm)"
          % (cfg, p03, " / ".join("%3.0f" % v for v in m), max(m)))

bloc("4. ECART ENTRE RAINURES (18,4 mm de haut, il faut >= 38 mm d'entraxe)")
for nom, d in (("V0.1", V01), ("V0.2", V02)):
    tops = sorted(t for ts in d['niveaux'].values() for t in ts)
    ecarts = [tops[i + 1] - tops[i] for i in range(len(tops) - 1)]
    ko = [e for e in ecarts if e < 38.4]
    print("%-6s niveaux %s" % (nom, " ".join("%.0f" % t for t in tops)))
    print("       ecarts  %s   -> %d conflit(s)"
          % (" ".join("%.0f" % e for e in ecarts), len(ko)))

bloc("5. PLUS GRAND AJOUR POSSIBLE")
for nom, d in (("V0.1", V01), ("V0.2", V02)):
    for zone, z0, z1 in (("sous la plateforme", 0.0, 470.0),
                         ("au-dessus", 470.0, HEIGHT),
                         ("tout le flanc", 0.0, HEIGHT)):
        a, r = plus_grand_ajour(d, z0, z1)
        if r:
            print("%-6s %-20s %3.0f x %3.0f mm  en X %3.0f-%3.0f  Z %3.0f-%3.0f  "
                  "(-%.2f kg/flanc)"
                  % (nom, zone, r[1] - r[0], r[3] - r[2], r[0], r[1], r[2], r[3],
                     (r[1] - r[0]) * (r[3] - r[2]) * TH * RHO))
        else:
            print("%-6s %-20s aucun ajour de plus de 40 x 40 mm" % (nom, zone))

bloc("6. MASSE")
for nom, d in (("V0.1", V01), ("V0.2", V02)):
    a = aire_panneau(d)
    print("%-6s flanc plein %.2f kg  ->  les deux : %.2f kg"
          % (nom, a * TH * RHO, 2 * a * TH * RHO))
