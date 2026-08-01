# -*- coding: utf-8 -*-
"""
Pourquoi deux fentes et pas une seule ?

Regle d'emprisonnement, issue de la pratique des aires de jeu : une ouverture
doit etre soit assez etroite pour que le torse ne s'y engage pas (< 89 mm),
soit assez large pour que la tete ressorte librement (> 230 mm). Entre les
deux, un enfant engage la tete et ne peut plus la retirer.

C'est la PLUS PETITE dimension de l'ouverture qui compte.
"""
DEPTH, HEIGHT, TOP_X = 400.0, 880.0, 185.0
PETIT, GRAND = 89.0, 230.0
FENTES = [(215.0, 275.0, 500.0, 820.0), (310.0, 370.0, 500.0, 820.0)]
MARGE_BORD = 20.0            # bois a garder entre l'ouverture et un bord


def bord_avant(z):
    return TOP_X * z / HEIGHT


def verdict(l, h):
    p = min(l, h)
    if p < PETIT:
        return "OK (le torse ne passe pas)"
    if p > GRAND:
        return "OK (la tete ressort)"
    return "INTERDIT — zone %g-%g" % (PETIT, GRAND)


print("=== ce qu'on a aujourd'hui ===\n")
for x0, x1, z0, z1 in FENTES:
    print("  fente %3.0f-%3.0f x %3.0f-%3.0f : %3.0f x %3.0f mm  -> %s"
          % (x0, x1, z0, z1, x1 - x0, z1 - z0, verdict(x1 - x0, z1 - z0)))
pont = FENTES[1][0] - FENTES[0][1]
print("\n  pont central : %.0f mm de large sur %.0f de haut (elancement %.1f:1)"
      % (pont, FENTES[0][3] - FENTES[0][2], (FENTES[0][3] - FENTES[0][2]) / pont))

print("\n=== si on les fusionnait en une seule ===\n")
l = FENTES[1][1] - FENTES[0][0]
print("  %3.0f-%3.0f = %3.0f mm de large  -> %s"
      % (FENTES[0][0], FENTES[1][1], l, verdict(l, FENTES[0][3] - FENTES[0][2])))

print("\n=== une seule fente VERTICALE assez large est-elle possible ? ===\n")
print("  il faudrait %g mm de large. Le montant avant est incline :" % GRAND)
for z in (500.0, 600.0, 700.0, 820.0):
    dispo = (DEPTH - MARGE_BORD) - (bord_avant(z) + MARGE_BORD)
    print("    a z = %3.0f : bord du flanc a %5.1f, largeur disponible %5.1f mm  %s"
          % (z, bord_avant(z), dispo, "" if dispo >= GRAND else "<- trop etroit"))
print("\n  la fente monte jusqu'a 820 : c'est la que le flanc est le plus mince.")

print("\n=== une seule ouverture HORIZONTALE, alors ? ===\n")
print("  large de %g+ et haute de moins de %g : les deux criteres passent." % (GRAND, PETIT))
for haut in (80.0, 75.0, 70.0):
    z0 = 520.0
    z1 = z0 + haut
    x0 = bord_avant(z1) + MARGE_BORD
    x1 = DEPTH - MARGE_BORD
    print("    %3.0f-%3.0f x %3.0f-%3.0f : %3.0f x %2.0f mm  -> %s"
          % (x0, x1, z0, z1, x1 - x0, haut, verdict(x1 - x0, haut)))

print("\n=== et si on veut garder l'allure verticale ===\n")
print("  trois fentes plus fines au lieu de deux :")
for n, larg in ((3, 45.0), (3, 40.0), (4, 32.0)):
    total = n * larg + (n - 1) * 35.0
    print("    %d fentes de %2.0f mm + ponts de 35 : emprise %3.0f mm  -> %s"
          % (n, larg, total, verdict(larg, 320.0)))
