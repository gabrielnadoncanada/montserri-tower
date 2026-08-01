# -*- coding: utf-8 -*-
"""
Un boulon par cote suffit-il sur le plateau et la marche ?

Le reflexe "un seul boulon = point de defaillance unique" suppose que le
boulon PORTE la planche. Ici il ne la porte pas : la planche est engagee dans
une rainure de 6 mm de profondeur sur toute sa longueur, et c'est le contact
bois contre bois qui reprend la charge verticale. Le boulon ne fait que
l'empecher de coulisser hors de sa rainure et serrer les flancs.
"""
import math

DADO_D = 6.0                       # profondeur de rainure
PLATEAU_L, MARCHE_L = 255.0, 110.0
M6_CISAIL = 5000.0                 # N, capacite d'un M6 classe 8.8
ENFANT = 250.0                     # N, enfant de 25 kg qui saute sur le plateau

print("=== ce qui porte reellement la planche ===\n")
for nom, L in (("plateau", PLATEAU_L), ("marche", MARCHE_L)):
    appui = 2 * L * DADO_D
    print("  %-8s : rainure de %3.0f mm x %.0f de profond, sur 2 flancs"
          % (nom, L, DADO_D))
    print("             surface d'appui %5.0f mm2, pression sous %.0f N : %.3f MPa"
          % (appui, ENFANT, ENFANT / appui))
print("\n  le contreplaque encaisse ~8 MPa en compression perpendiculaire :")
print("  on est deux ordres de grandeur en dessous.\n")

print("=== et si le boulon devait tout reprendre quand meme ===\n")
print("  %.0f N repartis sur 2 boulons -> %.0f N chacun" % (ENFANT, ENFANT / 2))
print("  capacite d'un M6 en cisaillement : %.0f N  -> facteur %.0f"
      % (M6_CISAIL, M6_CISAIL / (ENFANT / 2)))
print("  meme SEUL, un boulon tiendrait %.0f fois la charge.\n"
      % (M6_CISAIL / ENFANT))

print("=== ce qu'un deuxieme boulon couterait ===\n")
niveaux = 6
print("  %d niveaux de rainure, 1 trou par niveau et par flanc :" % niveaux)
print("     aujourd'hui  : %2d trous par flanc" % niveaux)
print("     a 2 boulons  : %2d trous par flanc  (+100 %%)" % (2 * niveaux))
print("  quincaillerie : +4 boulons et 4 ecrous = +4,40 $")
print("  percages      : +12 sur la tour, soit +36 s machine\n")

print("=== ce que ca changerait vraiment ===\n")
for quoi, verdict in (
        ("renversement de la tour", "RIEN — il depend de l'empattement et du\n"
         "                             centre de gravite, pas de la visserie"),
        ("charge verticale", "rien — elle passe par la rainure"),
        ("rotation de la planche", "rien — une planche engagee sur 255 mm dans\n"
         "                             une rainure ne peut pas tourner"),
        ("coulissement hors rainure", "un peu : deux points valent mieux qu'un"),
        ("mode de defaillance reel", "rien — c'est le DESSERRAGE, et il\n"
         "                             frapperait les deux boulons pareil")):
    print("  %-26s %s" % (quoi, verdict))
