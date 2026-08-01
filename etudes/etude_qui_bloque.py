# -*- coding: utf-8 -*-
"""
Qui bloque vraiment l'ajour ?

Avec des appuis courts aux deux bouts, la fenetre a besoin d'une bande
verticale libre sur toute la hauteur du flanc. On fait varier une pièce a la
fois et on mesure cette bande. Celle qui la fait bouger est la coupable.
"""
DEPTH, APPUI_L = 475.0, 60.0
MARGE = 20.0
SEUIL = 230.0


def bande(p03_prof=260.0, p04_prof=175.0, p05_prof=150.0, appui=APPUI_L):
    """Plus grande bande verticale libre, en mm, et son utile apres marges."""
    p03 = (460.0 - p03_prof, 460.0)
    p04 = (130.0, 130.0 + p04_prof)
    p05 = (40.0, 40.0 + p05_prof)
    occ = []
    for x0, x1 in (p03, p04, p05):
        occ += [(x0, x0 + appui), (x1 - appui, x1)]
    occ += [(174.0 - 6, 174.0 + 6), (454.0 - 6, 454.0 + 6),   # traverses
            (79.0 - 6, 79.0 + 6), (444.0 - 6, 444.0 + 6)]
    occ.sort()
    fus, cur = [], list(occ[0])
    for a, b in occ[1:]:
        if a <= cur[1]:
            cur[1] = max(cur[1], b)
        else:
            fus.append(tuple(cur)); cur = [a, b]
    fus.append(tuple(cur))
    bornes = ([(0.0, fus[0][0])] +
              [(fus[i][1], fus[i + 1][0]) for i in range(len(fus) - 1)] +
              [(fus[-1][1], DEPTH)])
    l, a, b = max(((b - a, a, b) for a, b in bornes))
    return l, a, b, max(0.0, l - 2 * MARGE)


ref = bande()
print("reference V0.2 : bande %.0f mm (X %.0f-%.0f), utile %.0f mm\n"
      % ref)

print("A. on fait varier la PLATEFORME P03 (les autres inchangees)")
print("%-14s %-12s %-12s %s" % ("profondeur", "bande", "position", "utile"))
for p in (200.0, 230.0, 260.0, 290.0, 320.0, 360.0):
    l, a, b, u = bande(p03_prof=p)
    print("%-14.0f %-12.0f X%3.0f-%3.0f    %.0f mm %s"
          % (p, l, a, b, u, "<- 230 OK" if u >= SEUIL else ""))

print("\nB. on fait varier la MARCHE HAUTE P04")
print("%-14s %-12s %-12s %s" % ("profondeur", "bande", "position", "utile"))
for p in (175.0, 150.0, 130.0, 110.0, 90.0, 70.0):
    l, a, b, u = bande(p04_prof=p)
    print("%-14.0f %-12.0f X%3.0f-%3.0f    %.0f mm %s"
          % (p, l, a, b, u, "<- 230 OK" if u >= SEUIL else ""))

print("\nC. on fait varier la MARCHE BASSE P05")
print("%-14s %-12s %-12s %s" % ("profondeur", "bande", "position", "utile"))
for p in (150.0, 130.0, 110.0, 90.0):
    l, a, b, u = bande(p05_prof=p)
    print("%-14.0f %-12.0f X%3.0f-%3.0f    %.0f mm" % (p, l, a, b, u))

print("\nD. on raccourcit les APPUIS")
print("%-14s %-12s %-12s %s" % ("longueur", "bande", "position", "utile"))
for a_ in (60.0, 50.0, 40.0, 30.0):
    l, a, b, u = bande(appui=a_)
    print("%-14.0f %-12.0f X%3.0f-%3.0f    %.0f mm" % (a_, l, a, b, u))

print("\nE. combinaisons qui atteignent 230 mm utiles")
trouve = 0
for p03 in (260.0, 290.0, 320.0, 350.0):
    for p04 in (175.0, 150.0, 130.0, 110.0, 90.0):
        for ap in (60.0, 45.0):
            l, a, b, u = bande(p03_prof=p03, p04_prof=p04, appui=ap)
            if u >= SEUIL:
                print("  plateforme %3.0f  marche haute %3.0f  appui %2.0f  "
                      "->  ajour %3.0f mm (X %3.0f-%3.0f)"
                      % (p03, p04, ap, u, a + MARGE, b - MARGE))
                trouve += 1
if not trouve:
    print("  aucune")
