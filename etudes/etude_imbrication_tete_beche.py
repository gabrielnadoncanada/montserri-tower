# -*- coding: utf-8 -*-
"""
Le flanc n'est pas un rectangle : c'est un trapeze.

ERREUR corrigee ici. Tout le calcul de nesting precedent prenait le rectangle
englobant du flanc — 400 x 880 — et en deduisait qu'il fallait passer sous
406 mm pour caser trois colonnes. Faux : le montant avant est incline de
(0,0) a (TOP_X, HEIGHT). Un second flanc tourne de 180 degres presente un bord
de MEME PENTE, donc les deux s'emboitent exactement.

Une paire imbriquee occupe  2 x DEPTH - TOP_X  au lieu de  2 x DEPTH.
On recupere TOP_X = 185 mm sur chaque paire, gratuitement.
"""
FW, FL = 1220.0, 2440.0
S = 6.0
HEIGHT, TOP_X = 880.0, 185.0
# accessoires (inchanges, ils ne dependent pas de la profondeur du flanc)
BANDE_ACC = 382.0 + 143.0 + 96.0        # verifie dans etude_nesting_v2

print("=== largeur occupee par les flancs, selon la methode ===\n")
print("prof.   2 flancs cote a cote   2 flancs tete-beche   gain")
for d in (400.0, 425.0, 450.0, 460.0, 475.0):
    droit = 2 * d
    imbr = 2 * d - TOP_X
    print("  %3.0f          %4.0f mm             %4.0f mm         %3.0f mm"
          % (d, droit, imbr, droit - imbr))

print("\n=== combien de flancs par rangee de %.0f mm ===\n" % FW)
print("prof.   disposition                        largeur   flancs/rangee")
for d in (400.0, 425.0, 450.0, 460.0, 475.0):
    p = 2 * d - TOP_X + S            # une paire imbriquee
    solo = d + S
    best, desc = 0, ""
    # on essaie 0, 1 ou 2 paires, puis des flancs seuls dans ce qui reste
    for np in (2, 1, 0):
        larg = np * p
        if larg > FW:
            continue
        ns = int((FW - larg) // solo)
        n = 2 * np + ns
        if n > best:
            best = n
            desc = "%d paire(s) + %d seul(s)" % (np, ns)
            lg = larg + ns * solo
    print("  %3.0f   %-34s %5.0f mm       %d" % (d, desc, lg, best))

print("\n=== verdict : profondeur maximale a 6 flancs par feuille ===\n")
rangs = int(FL // (HEIGHT + S))
bande = FL - rangs * (HEIGHT + S)
print("  %d rangees de %.0f mm, bande libre %.0f mm" % (rangs, HEIGHT + S, bande))
print("  les accessoires de 3 tours demandent %.0f mm  -> %s\n"
      % (BANDE_ACC, "ok" if BANDE_ACC <= bande else "NE TIENT PAS"))
for d in (400.0, 425.0, 450.0, 460.0, 470.0, 475.0):
    p = 2 * d - TOP_X + S
    solo = d + S
    best = 0
    for np in (2, 1, 0):
        if np * p > FW:
            continue
        best = max(best, 2 * np + int((FW - np * p) // solo))
    tours = (best * rangs) // 2
    print("  profondeur %3.0f : %d flancs/rangee x %d rangees = %d flancs -> %d tours %s"
          % (d, best, rangs, best * rangs, min(tours, 3),
             "" if best * rangs >= 6 else "<- moins de 3 tours"))
