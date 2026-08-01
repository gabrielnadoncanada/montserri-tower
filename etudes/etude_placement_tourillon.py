# -*- coding: utf-8 -*-
"""
Ou monter le tourillon de prehension (ex-P06) ?

Le montant avant du flanc est incline : il va de (0, 0) a (TOP_X, HEIGHT).
Monter la barre l'oblige donc a reculer, sinon le percage sort du bois.
La contrainte n'est pas horizontale mais PERPENDICULAIRE au montant.

On cherche le point le plus haut qui garde MARGE mm de bois tout autour.
"""
import math

DEPTH, HEIGHT, TOP_X = 475.0, 900.0, 185.0
DIA = 32.0
MARGE = 12.0                       # bois restant autour du percage
FENTES = [(240.0, 300.0, 500.0, 845.0), (360.0, 420.0, 500.0, 845.0)]
PLATEAUX = {'A': 465.0, 'B': 405.0, 'C': 345.0}
ANCIEN = dict(x0=165.0, x1=183.0, z0=710.0, z1=780.0)

R = DIA / 2.0
BESOIN = R + MARGE
NRM = math.hypot(HEIGHT, TOP_X)    # normale au montant avant


def recul(cz):
    """x minimal du centre pour garder BESOIN mm de bois vers le montant."""
    return (TOP_X * cz + BESOIN * NRM) / HEIGHT


def libre(cx, cz):
    """le percage evite-t-il les deux fentes du flanc ?"""
    for fx0, fx1, fz0, fz1 in FENTES:
        if cz + R + MARGE > fz0 and cz - R - MARGE < fz1:
            if cx + R + MARGE > fx0 and cx - R - MARGE < fx1:
                return False
    return True


print("tourillon O%.0f, %.0f mm de bois exige autour du percage\n" % (DIA, MARGE))
print("  cz    cx mini   bois/montant   bois/sommet   fentes")
best = None
for cz in range(700, 891, 10):
    cx = recul(float(cz))
    d_haut = HEIGHT - cz - R
    if d_haut < MARGE:
        continue
    ok = libre(cx, float(cz))
    d_mont = (HEIGHT * cx - TOP_X * cz) / NRM - R
    print("  %3d   %6.1f   %8.1f     %8.1f      %s"
          % (cz, cx, d_mont, d_haut, "ok" if ok else "TOUCHE LA FENTE"))
    if ok:
        best = (cx, float(cz))

cx, cz = best
print("\nretenu : centre (%.0f, %.0f)   emprise x %.0f-%.0f   z %.0f-%.0f"
      % (cx, cz, cx - R, cx + R, cz - R, cz + R))

print("\n--- ce que le deplacement change ---")
print("               ancienne planche      tourillon O%.0f" % DIA)
print("dessous        z = %.0f              z = %.0f" % (ANCIEN['z0'], cz - R))
for c in ("A", "B", "C"):
    z = PLATEAUX[c]
    print("config %s  passage sous la barre : %3.0f -> %3.0f mm"
          % (c, ANCIEN['z0'] - z, cz - R - z))
print("\nhauteur de la barre au-dessus du plateau (garde-corps) :")
for c in ("A", "B", "C"):
    z = PLATEAUX[c]
    print("  config %s : %3.0f mm  (avant %3.0f)" % (c, cz - z, ANCIEN['z1'] - z))
