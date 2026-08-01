# -*- coding: utf-8 -*-
"""
Le tourillon peut-il tourner sur lui-meme ?

Rien ne l'en empeche geometriquement : l'ecrou barillet est libre en rotation
dans son logement, et son taraudage reste aligne sur le boulon quand le
tourillon pivote autour de son axe. Ce qui s'y oppose est UNIQUEMENT le
frottement du bout contre la face interne du flanc, donc le serrage du boulon.
"""
import math

D_TOUR, D_BOULON = 28.0, 6.5
MU_BOIS, MU_MAIN = 0.30, 0.60
R = D_TOUR / 2.0
r = D_BOULON / 2.0

# rayon de frottement effectif d'une couronne pleine
R_EFF = (2.0 / 3.0) * (R ** 3 - r ** 3) / (R ** 2 - r ** 2)
print("appui du bout : couronne O%.0f percee a O%.1f" % (D_TOUR, D_BOULON))
print("rayon de frottement effectif : %.2f mm\n" % R_EFF)

print("=== couple qui retient, selon le serrage du M6 ===")
for n in (3000.0, 2000.0, 1000.0, 500.0, 200.0, 0.0):
    c = MU_BOIS * n * R_EFF / 1000.0
    print("  precharge %4.0f N par bout -> %5.2f N.m au total (2 bouts)"
          % (n, 2 * c))

print("\n=== couple que l'on peut appliquer a la main ===")
for qui, f in (("enfant 3 ans, prehension seule", 50.0),
               ("enfant appuye de tout son poids", 150.0),
               ("enfant plus grand qui se suspend", 250.0),
               ("adulte qui force volontairement", 400.0)):
    c = MU_MAIN * f * R / 1000.0
    print("  %-34s %5.0f N -> %.2f N.m" % (qui, f, c))

print("\n=== marge ===")
for etat, n in (("neuf, serre correctement", 2000.0),
                ("apres fluage du bois (-50 %)", 1000.0),
                ("boulon qui a pris du jeu", 200.0)):
    retient = 2 * MU_BOIS * n * R_EFF / 1000.0
    for qui, f in (("enfant appuye", 150.0), ("adulte qui force", 400.0)):
        applique = MU_MAIN * f * R / 1000.0
        print("  %-30s vs %-18s %5.2f / %4.2f  = x%4.1f  %s"
              % (etat, qui, retient, applique, retient / applique,
                 "" if retient / applique > 2.0 else "<-- MARGE FAIBLE"))

print("\nNB : si le tourillon tourne, rien ne casse et rien ne se detache.")
print("Le risque n'est pas la rupture mais la PERTE D'ADHERENCE : la barre")
print("pivote sous la main de l'enfant au moment ou il tire dessus.")
