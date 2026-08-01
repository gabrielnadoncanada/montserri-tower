# -*- coding: utf-8 -*-
"""
Une marche et un plateau : jusqu'ou peut-on remonter la profondeur du flanc ?

Ce qui imposait 475 mm, c'etait la cascade des TROIS planches : la marche
haute de 175 mm s'intercalait entre la marche basse et le plateau, et les
rainures ne devaient pas se croiser. A deux planches, les niveaux sont si
eloignes (160 contre 300 et plus) qu'aucun conflit de rainure n'est possible.
La marche peut donc passer sous le plateau.

La seule limite qui reste est le GIRON : la part de marche non recouverte par
le plateau, sur laquelle le pied se pose pour monter.
"""
import math

TH, HEIGHT = 18.0, 900.0
MARCHE_P, PLATEAU_P = 150.0, 260.0     # profondeurs des deux planches
X_MARCHE = 40.0                        # debut de la marche
RAINURE_LIBRE = 15.0                   # rainure ouverte derriere le plateau
PIECE_W, W_IN = 436.0, 424.0
PX_FEUILLE, FEUILLE = 150.0, 1.22 * 2.44
IMBR = 0.68
RHO = 680e-9

MONT_MIN, MONT_MAX = 85.0, 200.0       # montee admissible pour l'enfant
Z_MARCHE = 160.0

print("=== geometrie selon le giron libre exige ===\n")
print("giron   marche      plateau       profondeur   surface   feuille   tours/feuille")
options = []
for giron in (150.0, 130.0, 110.0, 100.0):
    x_plat = X_MARCHE + giron
    depth = x_plat + PLATEAU_P + RAINURE_LIBRE
    # surface : deux flancs + plateau + marche + 3 traverses
    s = (2 * depth * HEIGHT + PLATEAU_P * PIECE_W + MARCHE_P * PIECE_W
         + (137.0 + 90.0 + 90.0) * W_IN) / 1e6
    f = s / FEUILLE / IMBR
    print("  %3.0f   %3.0f-%3.0f   %3.0f-%3.0f       %5.0f     %.3f m2   %.2f      %.1f"
          % (giron, X_MARCHE, X_MARCHE + MARCHE_P, x_plat, x_plat + PLATEAU_P,
             depth, s, f, 1.0 / f))
    options.append((giron, depth, s, f))

print("\n  reference 3 planches : 475 mm, 1.244 m2, 0.61 feuille, 1.6 tour\n")

print("=== niveaux de plateau atteignables ===\n")
print("marche fixe a %.0f mm ; montee admissible %.0f a %.0f mm\n"
      % (Z_MARCHE, MONT_MIN, MONT_MAX))
hauts = [z for z in range(240, 500, 5)
         if MONT_MIN <= z - Z_MARCHE <= MONT_MAX]
print("  plateau possible de %.0f a %.0f mm" % (min(hauts), max(hauts)))
print("  trois positions au pas de 55 : %s"
      % "  ".join("%d" % z for z in (max(hauts) - 110, max(hauts) - 55, max(hauts))))
for z in (max(hauts) - 110, max(hauts) - 55, max(hauts)):
    print("     plateau %3d : montees %3.0f puis %3.0f   garde-corps restant %3.0f"
          % (z, Z_MARCHE, z - Z_MARCHE, HEIGHT - z))
print("\n  (a 3 planches le plateau montait a 465 : on perd %d mm)"
      % (465 - max(hauts)))

print("\n=== stabilite : ce que coute chaque millimetre de profondeur ===\n")
print("prof.   CdG x   basculement arriere, config haute")
for giron, depth, s, f in options + [(None, 475.0, 1.244, 0.61)]:
    masse = s * TH * 1000.0 * 680e-9 * 1000.0 if giron else 11.7
    # CdG estime : legerement en arriere du milieu, comme mesure sur la V0.3
    gx = depth * 0.59
    plateau = min(410.0, max(hauts)) if giron else 465.0
    z_enf = plateau + 0.58 * 800.0
    mt = masse + 11.0
    gz = (masse * depth * 0.78 + 11.0 * z_enf) / mt
    d = depth - gx
    ang = math.degrees(math.atan(d / gz))
    F = mt * 9.81 * d / z_enf
    print("  %5.0f   %5.0f   %5.1f deg / %4.0f N   %s"
          % (depth, gx, ang, F, "<- actuel, 3 planches" if giron is None else ""))
