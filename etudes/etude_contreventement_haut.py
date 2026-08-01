# -*- coding: utf-8 -*-
"""
Que tient encore le haut du cadre si P07 devient un tourillon ?

Le point qui decide n'est pas la section mais la LIAISON. Une bielle articulee
(tourillon, un seul boulon dans l'axe) tient l'ecartement des flancs et rien
d'autre : si un flanc glisse de d en X, la bielle ne s'allonge que de d^2/2L,
donc elle ne s'oppose au cisaillement qu'au second ordre. Deux bielles n'y
changent rien. Seule une piece boulonnee en DEUX points reprend un moment.
"""
E_CP, E_HETRE = 7000.0, 13000.0        # MPa
TH, DEPTH, HEIGHT = 18.0, 475.0, 900.0
PORTEE = 424.0
PLATEAU = 465.0                        # config A : le dernier appui rigide
F = 100.0                              # poussee laterale en haut, N

print("--- si le haut n'a plus aucune liaison rigide ---")
h = HEIGHT - PLATEAU
I_flanc = DEPTH * TH ** 3 / 12.0
f = F * h ** 3 / (3.0 * E_CP * I_flanc)
print("chaque flanc devient une console de %.0f mm au-dessus du plateau" % h)
print("  I = %.0f mm4    fleche sous %.0f N : %.2f mm" % (I_flanc, F, f))
print("  -> les deux flancs bougent independamment : la tour se dandine\n")

print("--- bielle contre piece boulonnee en deux points ---")
for d in (1.0, 3.0, 5.0):
    print("  glissement de %.0f mm : le tourillon ne s'allonge que de %.3f mm"
          % (d, d ** 2 / (2.0 * PORTEE)))
print("  un allongement de cet ordre ne developpe aucun effort utile.\n")

ENTRAXE = 40.0                         # bz = 820 et 860 sur P07
print("P07 est boulonnee a %.0f mm d'entraxe : elle reprend un couple." % ENTRAXE)
print("  un cisaillement de 1 mm sur %.0f mm de portee met les deux boulons" % PORTEE)
print("  en traction/compression -> effort du premier ordre, pas du second.\n")

print("--- ce que coute l'arrondi integral du chant ---")
R = TH / 2.0
print("chant de %.0f mm arrondi a R%.0f : le profil devient un demi-rond." % (TH, R))
print("  section perdue : %.1f mm2 sur %.0f x %.0f = %.1f %%"
      % (2 * (R * R - 3.14159 * R * R / 4.0), TH, 90.0,
         100.0 * 2 * (R * R - 3.14159 * R * R / 4.0) / (TH * 90.0)))
print("  rayon de contact : R%.0f contre R0.5 aujourd'hui" % R)
print("  (le tourillon offre R16 : plus doux, mais R9 supprime deja l'arete)")
