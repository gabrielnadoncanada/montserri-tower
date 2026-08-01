# -*- coding: utf-8 -*-
"""
Combien de tours entrent VRAIMENT dans une feuille ?

On n'achete pas des metres carres, on achete des feuilles entieres : ce qui
decide du cout, c'est un nombre ENTIER de tours par feuille.

PIEGE : une premiere version utilisait un shelf-packing generique. Il place un
seul flanc par bande, gaspille 314 mm de largeur, et annoncait un seuil a
400 mm qui n'existe pas. Les flancs font 71 % de la surface : on les place donc
en GRILLE, exactement, et on verifie que le reste tient dans le residu.
"""
import math

FEUILLE_W, FEUILLE_L = 1220.0, 2440.0
FEUILLE_S = FEUILLE_W * FEUILLE_L / 1e6
PX = 150.0
MARGE = 6.0


def grille(a, b):
    """Nombre de rectangles a x b dans la feuille, meilleure des 2 grilles."""
    a, b = a + MARGE, b + MARGE
    return max(int(FEUILLE_W // a) * int(FEUILLE_L // b),
               int(FEUILLE_W // b) * int(FEUILLE_L // a))


def autres(w_in=424.0, plateau_p=260.0, marche_p=150.0):
    pw = w_in + 12.0
    return [(plateau_p, pw), (marche_p, pw), (137.0, w_in),
            (90.0, w_in), (90.0, w_in)]


S_AUTRES = sum(a * b for a, b in autres()) / 1e6

print("=== flancs places en grille ===\n")
print("prof.  haut.   flancs/feuille  tours possibles  residu   autres pieces   verdict")
for d, h in ((475.0, 900.0), (425.0, 900.0), (400.0, 900.0), (400.0, 860.0),
             (380.0, 860.0), (380.0, 800.0), (360.0, 800.0)):
    nf = grille(d, h)
    t_flancs = nf // 2
    residu = FEUILLE_S - nf * d * h / 1e6
    t = t_flancs
    while t > 0 and t * S_AUTRES > residu + (t_flancs - t) * d * h / 1e6 * 2:
        t -= 1
    print("  %3.0f    %3.0f         %d              %d          %.2f m2   %.2f m2      %s"
          % (d, h, nf, t_flancs, residu, t_flancs * S_AUTRES,
             "%d tour(s) -> %.0f $" % (t, PX / t) if t else "aucune"))

print("\n=== ce qu'il faudrait pour 3 tours par feuille ===\n")
print("il faut 6 flancs ET 3 jeux d'accessoires dans 2.98 m2 :")
for d in (400.0, 380.0, 360.0):
    for h in (900.0, 860.0, 800.0):
        besoin = 6 * d * h / 1e6 + 3 * S_AUTRES
        nf = grille(d, h)
        ok = nf >= 6 and besoin <= FEUILLE_S
        print("   %3.0f x %3.0f : %d flancs caseables, %.2f m2 requis  %s"
              % (d, h, nf, besoin, "OK" if ok else ""))

print("\n=== la chute, a 2 tours par feuille ===\n")
d, h = 425.0, 900.0
util = 2 * (2 * d * h / 1e6 + S_AUTRES)
print("  utilise %.2f m2 sur %.2f  ->  %.2f m2 jetes, soit %.0f $ par feuille"
      % (util, FEUILLE_S, FEUILLE_S - util,
         (FEUILLE_S - util) / FEUILLE_S * PX))

print("\n=== le prix du panneau, a 2 tours par feuille ===\n")
for essence, px in (("bouleau BB/BB (actuel)", 150.0), ("bouleau BB/CP", 118.0),
                    ("bouleau C/C, chants a plaquer", 95.0),
                    ("peuplier contreplaque", 82.0)):
    print("  %-32s %5.0f $ -> %5.2f $/tour   (%+.0f %%)"
          % (essence, px, px / 2, 100.0 * (px / 150.0 - 1.0)))
