# -*- coding: utf-8 -*-
"""
Suite de l'etude V0.2 : ou mettre l'ajour, et sous quelle forme.

Trois pistes comparees :
  a) fenetre basse, sous la plateforme  -> sure, mais petite
  b) fenetre haute, dans le garde-corps -> grande, mais piegeage possible
  c) fentes verticales etroites en haut -> largeur sous le seuil de piegeage

Regle de piegeage retenue (equipement de jeu / lits d'enfant) : une ouverture
doit etre soit < ~89 mm de large (le tronc ne passe pas), soit > ~230 mm (la
tete passe librement). Entre les deux, l'enfant s'engage et reste coince.
On vise 60 mm, valeur des barreaux de lit.
"""
import math

TH, W_TOT, HEIGHT = 18.0, 460.0, 900.0
DADO_H = TH + 0.4
RHO = 680e-9
MARGE_BORD, MARGE_USIN = 45.0, 30.0
SEUIL_BAS, SEUIL_HAUT = 89.0, 230.0     # plage de piegeage

VARIANTES = {
    # 3 configurations, marche haute sur 2 positions  (etude precedente)
    "V0.2  3 configs": dict(
        depth=475.0, top_x=185.0,
        pieces={'P05': (40.0, 190.0), 'P04': (130.0, 305.0), 'P03': (200.0, 460.0)},
        niveaux={'P05': [165.0], 'P04': [315.0, 265.0], 'P03': [465.0, 390.0, 315.0]},
        configs={'A': (165.0, 315.0, 465.0), 'B': (165.0, 265.0, 390.0),
                 'C': (165.0, None, 315.0)}),
    # 2 configurations : la marche haute ne bouge plus du tout
    "V0.2b 2 configs": dict(
        depth=475.0, top_x=185.0,
        pieces={'P05': (40.0, 190.0), 'P04': (130.0, 305.0), 'P03': (200.0, 460.0)},
        niveaux={'P05': [165.0], 'P04': [315.0], 'P03': [465.0, 315.0]},
        configs={'A': (165.0, 315.0, 465.0), 'C': (165.0, None, 315.0)}),
}

RAILS = {'P06': (174.0, [730.0, 760.0]), 'P07': (454.0, [820.0, 860.0]),
         'P08': (79.0, [55.0, 95.0]),    'P09': (444.0, [55.0, 95.0])}


def dans(x, z, d):
    return 0.0 <= z <= HEIGHT and x <= d['depth'] and x >= d['top_x'] * z / HEIGHT


def obstacles(d):
    obs = []
    for code, tops in d['niveaux'].items():
        x1 = d['pieces'][code][1]
        for top in set(tops):
            xf = d['top_x'] * (top - DADO_H) / HEIGHT
            obs.append((xf - 5.0, x1, top - DADO_H, top))
    for bx, bzs in RAILS.values():
        for bz in bzs:
            obs.append((bx - 6.0, bx + 6.0, bz - 6.0, bz + 6.0))
    return obs


def libre(x, z, d, obs):
    if not all(dans(x + dx, z + dz, d) for dx, dz in
               ((-MARGE_BORD, 0), (MARGE_BORD, 0), (0, -MARGE_BORD), (0, MARGE_BORD))):
        return False
    m = MARGE_USIN
    return not any(a - m <= x <= b + m and c - m <= z <= e + m
                   for a, b, c, e in obs)


def plus_grand(d, z0, z1, pas=5.0):
    obs = obstacles(d)
    nx, nz = int(d['depth'] / pas) + 1, int(HEIGHT / pas) + 1
    grille = [[z0 <= iz * pas <= z1 and libre(ix * pas, iz * pas, d, obs)
               for ix in range(nx)] for iz in range(nz)]
    best, haut = (0.0, None), [0] * nx
    for iz in range(nz):
        for ix in range(nx):
            haut[ix] = haut[ix] + 1 if grille[iz][ix] else 0
        pile = []
        for ix in range(nx + 1):
            h = haut[ix] if ix < nx else 0
            deb = ix
            while pile and pile[-1][1] >= h:
                d0, h0 = pile.pop()
                w, ht = (ix - d0) * pas, h0 * pas
                if w * ht > best[0] and w > 40.0 and ht > 40.0:
                    best = (w * ht, (d0 * pas, ix * pas,
                                     (iz - h0 + 1) * pas, (iz + 1) * pas))
                deb = d0
            pile.append((deb, h))
    return best[1]


def verdict(largeur):
    if largeur < SEUIL_BAS:
        return "SUR   (< 89 mm, le tronc ne passe pas)"
    if largeur > SEUIL_HAUT:
        return "SUR   (> 230 mm, la tete passe librement)"
    return "RISQUE de piegeage (89-230 mm)"


print("=" * 78)
print("A. LES DEUX VARIANTES DE RAINURAGE")
print("=" * 78)
for nom, d in VARIANTES.items():
    niv = sorted(set(t for ts in d['niveaux'].values() for t in ts))
    ec = [niv[i + 1] - niv[i] for i in range(len(niv) - 1)]
    n_boul = len(set((c, t) for c, ts in d['niveaux'].items() for t in ts))
    print("\n%s" % nom)
    print("  niveaux de rainure : %s   (%d rainures distinctes)"
          % (" ".join("%.0f" % t for t in niv), len(niv)))
    print("  ecarts             : %s   (mini %.0f mm, il faut >= 38)"
          % (" ".join("%.0f" % e for e in ec), min(ec)))
    print("  percages / flanc   : %d d'ajustement + 8 de traverses = %d"
          % (n_boul, n_boul + 8))
    for cfg, (p05, p04, p03) in d['configs'].items():
        n = [0.0, p05] + ([p04] if p04 else []) + [p03]
        m = [n[i + 1] - n[i] for i in range(len(n) - 1)]
        print("    %s  plateforme %3.0f  montees %s"
              % (cfg, p03, " / ".join("%3.0f" % v for v in m)))

print("\n" + "=" * 78)
print("B. FENETRE UNIQUE : OU, ET EST-CE SUR ?")
print("=" * 78)
print("%-18s %-20s %-14s %-9s %s"
      % ("variante", "zone", "taille", "gain/flanc", "piegeage"))
for nom, d in VARIANTES.items():
    for zone, z0, z1 in (("basse (sous plat.)", 0.0, 300.0),
                         ("haute (garde-corps)", 470.0, HEIGHT)):
        r = plus_grand(d, z0, z1)
        if not r:
            print("%-18s %-20s aucune" % (nom, zone)); continue
        w, h = r[1] - r[0], r[3] - r[2]
        print("%-18s %-20s %3.0f x %3.0f mm  %-9s %s"
              % (nom, zone, w, h, "-%.2f kg" % (w * h * TH * RHO), verdict(w)))

print("\n" + "=" * 78)
print("C. FENTES VERTICALES DANS LE GARDE-CORPS (largeur 60 mm)")
print("=" * 78)
FENTE_W, ENTRE = 60.0, 45.0
for nom, d in VARIANTES.items():
    r = plus_grand(d, 470.0, HEIGHT)
    if not r:
        continue
    x0, x1, z0, z1 = r
    # combien de fentes de 60 mm separees de 45 mm de matiere tiennent dans la bande
    n = int((x1 - x0 + ENTRE) // (FENTE_W + ENTRE))
    gain = n * FENTE_W * (z1 - z0) * TH * RHO
    print("%-18s bande X %3.0f-%3.0f  Z %3.0f-%3.0f  ->  %d fentes de %.0f x %.0f mm"
          % (nom, x0, x1, z0, z1, n, FENTE_W, z1 - z0))
    print("%-18s gain %.2f kg/flanc  (%.2f kg sur le produit)   %s"
          % ("", gain, 2 * gain, verdict(FENTE_W)))

print("\n" + "=" * 78)
print("D. BILAN MASSE")
print("=" * 78)


def aire(d):
    return (2 * d['depth'] - d['top_x']) / 2.0 * HEIGHT


base = (2 * 560.0 - 185.0) / 2.0 * HEIGHT * TH * RHO
autres = 15.2 - 2 * base
print("V0.1              flancs %.2f kg + reste %.2f kg = %.2f kg"
      % (2 * base, autres, 2 * base + autres))
for nom, d in VARIANTES.items():
    f = aire(d) * TH * RHO
    for etiq, gain in (("flanc plein", 0.0),
                       ("+ fenetre basse 185x175", 185.0 * 175.0 * TH * RHO),
                       ("+ 3 fentes 60x355", 3 * 60.0 * 355.0 * TH * RHO)):
        tot = 2 * (f - gain) + autres
        print("%-18s %-26s %.2f kg   (%+.0f %% vs V0.1)"
              % (nom, etiq, tot, 100.0 * (tot / 15.2 - 1)))
