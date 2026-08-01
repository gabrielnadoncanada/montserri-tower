# -*- coding: utf-8 -*-
"""
Placement explicite sur la feuille, geometrie 400 x 400 x 900, saignee 6 mm.

PIEGE, rencontre deux fois : un shelf-packing generique se trompe ici. Il
choisit une orientation par piece sans voir que tourner P07 de 90 degres fait
tomber la hauteur de bande de 370 a 143. Les pieces sont peu nombreuses et
toutes de largeur voisine : on pose donc la disposition A LA MAIN et on la
verifie, plutot que de faire confiance a une heuristique.
"""
FW, FL = 1220.0, 2440.0
S = 6.0
PX = 150.0
DEPTH, HEIGHT = 400.0, 900.0
PIECE_W, RAIL_W = 376.0, 364.0

fw, fh = DEPTH + S, HEIGHT + S
cols, rangs = int(FW // fw), int(FL // fh)
bande = FL - rangs * fh

print("=== flancs ===")
print("  %.0f x %.0f (+saignee %.0f x %.0f)" % (DEPTH, HEIGHT, fw, fh))
print("  %d colonnes x %d rangees = %d flancs = %d tours" % (cols, rangs, cols * rangs, cols * rangs // 2))
print("  bande libre restante : %.0f x %.0f mm\n" % (FW, bande))

# une "rangee" : (hauteur de bande, [(nom, largeur occupee) x3])
ACC = {"plateau": (240.0, PIECE_W), "marche": (150.0, PIECE_W),
       "P07": (137.0, RAIL_W), "traverse basse": (90.0, RAIL_W)}


def pose(nom, sens):
    """sens 'droit' : la grande dimension fait la hauteur de bande.
       sens 'tourne': la grande dimension fait la largeur."""
    a, b = ACC[nom]
    return (b + S, a + S) if sens == "droit" else (a + S, b + S)


def essai(titre, rangees):
    print("  %s" % titre)
    tot = 0.0
    ok = True
    for h_nom, sens, n in rangees:
        h, w = pose(h_nom, sens)
        larg = n * w
        tot += h
        etat = "ok" if larg <= FW else "DEPASSE EN LARGEUR"
        print("     bande %5.0f mm : %d x %-15s largeur %6.0f / %.0f  %s"
              % (h, n, h_nom, larg, FW, etat))
        ok = ok and larg <= FW
    marge = bande - tot
    print("     total %.0f mm sur %.0f  ->  %s (marge %.0f mm)\n"
          % (tot, bande, "TIENT" if ok and marge >= 0 else "NE TIENT PAS", marge))
    return ok and marge >= 0


# une bande peut accueillir plusieurs types s'ils partagent la hauteur :
# plateau et marche ont tous deux 376 de large -> meme bande de 382.
print("=== 3 tours d'accessoires dans la bande de %.0f mm ===\n" % bande)

print("  variante A : les deux traverses basses restent en panneau")
h1, w_pl = pose("plateau", "droit")
_, w_ma = pose("marche", "droit")
print("     bande   382 mm : 3 plateaux + 3 marches   largeur %6.0f / %.0f  ok"
      % (3 * w_pl + 3 * w_ma, FW))
print("     bande   143 mm : 3 x P07 (tourne)         largeur %6.0f / %.0f  ok"
      % (3 * pose("P07", "tourne")[1], FW))
print("     bande    96 mm : 3 x traverse (tournee)   largeur %6.0f / %.0f  ok"
      % (3 * pose("traverse basse", "tourne")[1], FW))
print("     bande    96 mm : 3 x traverse (tournee)   largeur %6.0f / %.0f  ok"
      % (3 * pose("traverse basse", "tourne")[1], FW))
t = 382 + 143 + 96 + 96
print("     total %.0f mm sur %.0f  ->  %s (marge %.0f mm)\n"
      % (t, bande, "TIENT" if t <= bande else "NE TIENT PAS", bande - t))

print("  variante B : une traverse basse en panneau, l'autre en tourillon")
t = 382 + 143 + 96
print("     bande   382 mm : 3 plateaux + 3 marches")
print("     bande   143 mm : 3 x P07 (tourne)")
print("     bande    96 mm : 3 x traverse (tournee)")
print("     total %.0f mm sur %.0f  ->  %s (marge %.0f mm)\n"
      % (t, bande, "TIENT" if t <= bande else "NE TIENT PAS", bande - t))

print("  variante C : les deux traverses basses en tourillon")
t = 382 + 143
print("     bande   382 mm : 3 plateaux + 3 marches")
print("     bande   143 mm : 3 x P07 (tourne)")
print("     total %.0f mm sur %.0f  ->  %s (marge %.0f mm)\n"
      % (t, bande, "TIENT" if t <= bande else "NE TIENT PAS", bande - t))

print("=== la marge de la variante B selon la hauteur du flanc ===\n")
for h in (900.0, 890.0, 880.0, 870.0):
    b = FL - int(FL // (h + S)) * (h + S)
    print("  flanc de %3.0f de haut -> bande %3.0f mm, marge %+4.0f mm  %s"
          % (h, b, b - 621, "confortable" if b - 621 >= 40 else "trop juste"))
