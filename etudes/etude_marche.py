# -*- coding: utf-8 -*-
"""
La marche est-elle trop longue ?

Elle mesure 150 mm de profondeur (x 40 a 190) mais deux choses la rognent :
le plateau la surplombe a partir de 145, et le montant avant du flanc est
incline — a mesure qu'on monte la marche, le bord du flanc recule et la
planche finit par depasser dans le vide.
"""
HEIGHT, TOP_X, TH = 880.0, 185.0, 18.0
M_X0, M_X1 = 40.0, 190.0
P_X0 = 145.0
NIVEAUX = {'C': 160.0, 'B': 210.0, 'A': 260.0}
PLATEAU = {'C': 320.0, 'B': 380.0, 'A': 440.0}


def bord(z):
    """X du montant avant du flanc a la hauteur z."""
    return TOP_X * z / HEIGHT


print("=== emprise reelle de la marche ===\n")
print("cfg  niveau  bord du flanc   depassement   giron sous plateau   utile")
for c in ("C", "B", "A"):
    z = NIVEAUX[c]
    b_bas, b_haut = bord(z - TH), bord(z)      # la planche a 18 mm d'epaisseur
    dep = b_haut - M_X0
    # part de la marche cachee sous le plateau
    sous = M_X1 - P_X0
    # giron libre : du bord du flanc jusqu'a l'aplomb du plateau
    utile = P_X0 - max(M_X0, b_haut)
    print("  %s   %3.0f     %5.1f a %5.1f   %+6.1f mm      %4.0f mm            %5.1f mm"
          % (c, z, b_bas, b_haut, dep, sous, utile))

print("\n  depassement positif = la planche sort du profil du flanc,")
print("  en porte-a-faux et sans appui de rainure.\n")

print("=== hauteur libre au-dessus de la marche, sous le plateau ===\n")
for c in ("C", "B", "A"):
    libre = PLATEAU[c] - TH - NIVEAUX[c]
    print("  cfg %s : %3.0f mm  -> le pied %s sous le plateau"
          % (c, libre, "passe" if libre > 120 else "NE PASSE PAS"))

print("\n=== si on raccourcit la marche ===\n")
print("  x0    x1   profondeur  depassement max   giron mini   surface")
for x0, x1 in ((40.0, 190.0), (40.0, 160.0), (55.0, 165.0), (55.0, 145.0),
               (60.0, 150.0)):
    dep = max(bord(NIVEAUX[c]) - x0 for c in NIVEAUX)
    gir = min(P_X0 - max(x0, bord(NIVEAUX[c])) for c in NIVEAUX)
    s = (x1 - x0) * 376.0 / 1e6
    print("  %4.0f  %4.0f    %4.0f mm      %+6.1f mm       %5.1f mm    %.3f m2  %s"
          % (x0, x1, x1 - x0, dep, gir, s,
             "<- actuel" if (x0, x1) == (40.0, 190.0) else ""))
