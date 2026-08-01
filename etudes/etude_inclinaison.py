# -*- coding: utf-8 -*-
"""
Incliner davantage le montant avant : gain net ou nul ?

Le gain d'imbrication tete-beche vaut exactement TOP_X. L'augmenter permet
donc une profondeur plus grande a nombre de flancs constant :
    (2D - T + S) + (D + S) <= 1220   ->   D <= (1208 + T) / 3

Mais le triangle retire est en HAUT A L'AVANT : plus on incline, plus le
centre de gravite du flanc recule. Les deux effets se combattent, et rien ne
dit lequel gagne. On calcule.
"""
import math

FW, S, TH, RHO = 1220.0, 6.0, 18.0, 680e-9
HEIGHT = 880.0
LARG_PIECE, LARG_RAIL = 376.0, 364.0
PLATEAU_P, MARCHE_P = 255.0, 110.0
MARCHE_X0 = 55.0
ENF_TAILLE, ENF_POIDS, K_CDG = 800.0, 11.0, 0.58
PLATEAU_Z, G = 440.0, 9.81
# part de matiere enlevee par les ouvertures, mesuree sur le modele
AJOURS = 0.72


def prof_max(T):
    return (FW - 2 * S + T) / 3.0


def cdg_flanc(D, T):
    """Centroide en X du trapeze (0,0)-(D,0)-(D,H)-(T,H)."""
    num = (D - T) * (T + D) / 2.0 + T * T / 3.0
    return num / (D - T / 2.0)


def aire_flanc(D, T):
    return HEIGHT * (D - T / 2.0)


def tour(D, T):
    """Masses et moments des pieces principales. Renvoie (masse, cdg_x)."""
    pieces = []
    a = aire_flanc(D, T) * AJOURS
    pieces.append((a * TH * RHO, cdg_flanc(D, T)))          # flanc gauche
    pieces.append((a * TH * RHO, cdg_flanc(D, T)))          # flanc droit
    x0 = D - PLATEAU_P
    pieces.append((PLATEAU_P * LARG_PIECE * TH * RHO, (x0 + D) / 2.0))
    pieces.append((MARCHE_P * LARG_PIECE * TH * RHO,
                   MARCHE_X0 + MARCHE_P / 2.0))
    pieces.append((137.0 * LARG_RAIL * TH * RHO, D - 21.0))  # P07
    pieces.append((90.0 * LARG_RAIL * TH * RHO, D - 31.0))   # P09
    # tourillons : hetre, au sommet du montant avant et en bas
    r = math.pi * 14.0 ** 2 * LARG_RAIL * 710e-9
    pieces.append((r, T + 30.0))                             # prehension
    pieces.append((r, 79.0))                                 # cale-pied
    m = sum(p[0] for p in pieces)
    return m, sum(p[0] * p[1] for p in pieces) / m


def pire_cas(D, T):
    m, gx_t = tour(D, T)
    x_enf = (D - 30.0) - 50.0            # dos au comptoir, contre le dossier
    z_enf = PLATEAU_Z + K_CDG * ENF_TAILLE
    mt = m + ENF_POIDS
    gx = (gx_t * m + x_enf * ENF_POIDS) / mt
    return m, gx_t, mt * G * (D - gx) / z_enf


print("=== profondeur permise et resultat net, pire cas ===\n")
print("TOP_X   D max   masse   CdG tour   arete   marge   force")
ref = None
for T in (185.0, 220.0, 250.0, 285.0, 320.0, 350.0):
    D = math.floor(prof_max(T) / 5.0) * 5.0
    m, gxt, f = pire_cas(D, T)
    if ref is None:
        ref = f
    print("  %3.0f    %5.0f   %5.2f kg   %5.0f     %5.0f   %5.0f   %4.1f N  %s"
          % (T, D, m, gxt, D, D - gxt, f,
             "" if T == 185.0 else "%+.0f %%" % (100 * (f / ref - 1))))

print("\n  (la marge est la distance de l'arete arriere au CdG de la tour seule)")

print("\n=== d'ou vient le resultat ===\n")
for T in (185.0, 250.0, 350.0):
    D = math.floor(prof_max(T) / 5.0) * 5.0
    print("  TOP_X %3.0f : l'arete recule de %+4.0f mm, le CdG du flanc de %+4.0f mm"
          % (T, D - 460.0, cdg_flanc(D, T) - cdg_flanc(460.0, 185.0)))

print("\n=== et le tourillon de prehension ? ===\n")
print("  il doit tenir dans le sommet du flanc, entre TOP_X et D :")
for T in (185.0, 250.0, 320.0, 350.0):
    D = math.floor(prof_max(T) / 5.0) * 5.0
    print("    TOP_X %3.0f : sommet de %3.0f a %3.0f = %3.0f mm de large  %s"
          % (T, T, D, D - T, "" if D - T > 120.0 else "<- trop etroit"))
