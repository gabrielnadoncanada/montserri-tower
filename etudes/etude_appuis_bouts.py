# -*- coding: utf-8 -*-
"""
Pourquoi la grande decoupe ne rentre pas chez nous, meme avec des appuis courts.

Correction de la variante D : leurs appuis ne sont pas au MILIEU de la planche
mais a ses DEUX BOUTS, contre les chants du panneau. C'est ce qui libere tout
le centre. On teste cette disposition sur plusieurs jeux de planches.
"""
HEIGHT, DEPTH, TOP_X = 900.0, 475.0, 185.0
TH, DADO_H = 18.0, 18.4
APPUI_L = 60.0                       # longueur d'un appui
MARGE_BORD, MARGE_USIN = 45.0, 20.0
SEUIL_HAUT = 230.0
RHO = 680e-9

RAILS = [(174.0, [730.0, 760.0]), (454.0, [820.0, 860.0]),
         (79.0, [55.0, 95.0]),    (444.0, [55.0, 95.0])]

# planche -> (x0, x1, [hauteurs de dessus])
JEUX = {
    "3 planches (V0.2)": {'P05': (40.0, 190.0, [165.0]),
                          'P04': (130.0, 305.0, [265.0, 315.0]),
                          'P03': (200.0, 460.0, [315.0, 390.0, 465.0])},
    "3 planches, marche haute fixe": {'P05': (40.0, 190.0, [165.0]),
                                      'P04': (130.0, 305.0, [315.0]),
                                      'P03': (200.0, 460.0, [315.0, 390.0, 465.0])},
    "2 planches (comme eux)": {'P05': (40.0, 190.0, [165.0]),
                               'P03': (200.0, 460.0, [315.0, 390.0, 465.0])},
    "2 planches, plateau 310": {'P05': (40.0, 175.0, [165.0]),
                                'P03': (150.0, 460.0, [315.0, 390.0, 465.0])},
}


def dans(x, z):
    return 0.0 <= z <= HEIGHT and x <= DEPTH and x >= TOP_X * z / HEIGHT


def obstacles(jeu):
    """Appuis aux deux bouts de chaque planche + lamures des traverses."""
    obs = []
    for x0, x1, tops in jeu.values():
        for top in tops:
            obs.append((x0, x0 + APPUI_L, top - DADO_H, top))
            obs.append((x1 - APPUI_L, x1, top - DADO_H, top))
            for bx in (x0 + APPUI_L / 2.0, x1 - APPUI_L / 2.0):
                obs.append((bx - 6.0, bx + 6.0, top - 15.0, top - 3.0))
    for bx, bzs in RAILS:
        for bz in bzs:
            obs.append((bx - 6.0, bx + 6.0, bz - 6.0, bz + 6.0))
    return obs


def plus_grand(jeu, pas=5.0):
    obs = obstacles(jeu)

    def libre(x, z):
        if not all(dans(x + a, z + b) for a, b in
                   ((-MARGE_BORD, 0), (MARGE_BORD, 0),
                    (0, -MARGE_BORD), (0, MARGE_BORD))):
            return False
        m = MARGE_USIN
        return not any(a - m <= x <= b + m and c - m <= z <= d + m
                       for a, b, c, d in obs)

    nx, nz = int(DEPTH / pas) + 1, int(HEIGHT / pas) + 1
    g = [[libre(ix * pas, iz * pas) for ix in range(nx)] for iz in range(nz)]
    best, haut = (0.0, None), [0] * nx
    for iz in range(nz):
        for ix in range(nx):
            haut[ix] = haut[ix] + 1 if g[iz][ix] else 0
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


print("%-32s %-16s %-10s %-9s %s"
      % ("jeu de planches", "plus grand ajour", "position", "gain", "verdict"))
for nom, jeu in JEUX.items():
    r = plus_grand(jeu)
    if not r:
        print("%-32s aucun" % nom); continue
    w, h = r[1] - r[0], r[3] - r[2]
    v = "SUR (tete passe)" if w > SEUIL_HAUT else "piegeage (89-230 mm)"
    print("%-32s %3.0f x %3.0f mm     X%3.0f-%3.0f  -%.2f kg  %s"
          % (nom, w, h, r[0], r[1], w * h * TH * RHO, v))

print("\nbande verticale libre sur toute la hauteur (ce qui compte vraiment) :")
for nom, jeu in JEUX.items():
    occup = []
    for x0, x1, tops in jeu.values():
        occup += [(x0, x0 + APPUI_L), (x1 - APPUI_L, x1)]
    occup.sort()
    fus, cur = [], list(occup[0])
    for a, b in occup[1:]:
        if a <= cur[1]:
            cur[1] = max(cur[1], b)
        else:
            fus.append(tuple(cur)); cur = [a, b]
    fus.append(tuple(cur))
    trous = []
    bornes = [(0.0, fus[0][0])] + [(fus[i][1], fus[i + 1][0])
                                   for i in range(len(fus) - 1)] + [(fus[-1][1], DEPTH)]
    for a, b in bornes:
        if b - a > 0:
            trous.append((b - a, a, b))
    trous.sort(reverse=True)
    l, a, b = trous[0]
    print("  %-32s %3.0f mm  (X %3.0f-%3.0f)  utile %3.0f mm apres marges"
          % (nom, l, a, b, max(0.0, l - 2 * MARGE_USIN)))
