# -*- coding: utf-8 -*-
"""
18 mm, 5/8 ou 3/4 de pouce ?

Le modele est en 18 mm — epaisseur metrique, celle du bouleau baltique
importe. Le contreplaque nord-americain se vend en fractions de pouce. Si le
fournisseur livre du 5/8, toutes les cotes d'assemblage bougent.
"""
import math

E_CP = 7000.0                      # MPa
RHO = 680e-9
DOWEL_D = 10.2                     # ecrou barillet actuel
DADO_D = 6.0                       # profondeur de rainure
W_TOT = 400.0
PLATEAU_P, PORTEE = 255.0, 364.0
CHARGE = 250.0

EP = [("1/2 po", 12.7), ("5/8 po", 15.875), ("18 mm (modele)", 18.0),
      ("3/4 po", 19.05), ("21 mm", 21.0)]

print("=== l'ecrou barillet, le point qui decide ===\n")
print("un percage O%.1f traverse la piece : combien de bois reste-t-il")
print("de chaque cote ?\n" % ())
print("epaisseur        bois de chaque cote    verdict")
for nom, th in EP:
    reste = (th - DOWEL_D) / 2.0
    v = ("ok" if reste >= 3.5 else
         "LIMITE" if reste >= 2.5 else "IMPOSSIBLE")
    print("  %-16s %5.2f mm              %s" % (nom, reste, v))

print("\n  avec un ecrou O8 au lieu de O10,2 :")
for nom, th in EP:
    reste = (th - 8.0) / 2.0
    v = "ok" if reste >= 3.5 else "LIMITE" if reste >= 2.5 else "IMPOSSIBLE"
    print("  %-16s %5.2f mm              %s" % (nom, reste, v))

print("\n=== fond de rainure : ce qui reste sous une rainure de %.0f mm ===\n" % DADO_D)
for nom, th in EP:
    reste = th - DADO_D
    print("  %-16s %5.2f mm   %s" % (nom, reste,
          "ok" if reste >= 8.0 else "mince"))

print("\n=== fleche du plateau sous %.0f N au centre ===\n" % CHARGE)
for nom, th in EP:
    I = PLATEAU_P * th ** 3 / 12.0
    f = CHARGE * PORTEE ** 3 / (48.0 * E_CP * I)
    print("  %-16s I = %7.0f mm4   fleche %.2f mm   %s"
          % (nom, I, f, "ok" if f < 1.0 else "molle"))

print("\n=== masse et largeur utile, a %.0f mm hors tout ===\n" % W_TOT)
for nom, th in EP:
    w_in = W_TOT - 2 * th
    # surface des pieces inchangee, seule l'epaisseur varie
    s = 0.933
    m = s * th * 1000.0 * RHO * 1000.0
    print("  %-16s largeur interieure %5.1f mm   masse ~%.1f kg"
          % (nom, w_in, m))

print("\n=== ce qu'il faudrait changer pour passer en 5/8 ===\n")
th = 15.875
print("  DADO_H  18,4  ->  %.2f  (rainure a la nouvelle epaisseur)" % (th + 0.4))
print("  W_IN     364  ->  %.1f  (si on garde 400 hors tout)" % (W_TOT - 2 * th))
print("  ecrou   O10,2 ->  O8     (sinon %.2f mm de bois, trop peu)"
      % ((th - DOWEL_D) / 2.0))
print("  masse    8,1  ->  %.1f kg" % (0.933 * th * 1000.0 * RHO * 1000.0))
print("\n  le nesting ne bouge pas : l'epaisseur ne change aucune surface.")
