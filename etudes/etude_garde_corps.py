# -*- coding: utf-8 -*-
"""
A quelle hauteur descendre la planche arriere ?

Les trois configurations existent pour amener la TETE au meme niveau : le
petit prend le plateau haut, le grand le plateau bas. Donc chaque repere du
corps se retrouve a peu pres a la meme cote absolue dans les trois cas — ce
qui rend une planche a hauteur fixe defendable, mais deplace la question de
"quelle hauteur sur l'enfant" vers "qu'est-ce qui est atteignable sous 900".
"""
HEIGHT = 900.0
TOUR_Z, TOUR_D = 855.0, 32.0
PLANCHE_H = 90.0

# proportions anthropometriques, fraction de la taille debout
REPERES = [("genou", 0.28), ("mi-cuisse", 0.40), ("hanche", 0.52),
           ("nombril", 0.60), ("centre de gravite", 0.58),
           ("pectoraux", 0.72), ("epaule", 0.80)]

# le plateau haut sert au plus petit : on apparie config et taille
CAS = [("A", 465.0, 800.0), ("B", 405.0, 900.0), ("C", 345.0, 1000.0)]

print("=== ou tombe chaque repere du corps, en cote absolue ===\n")
print("repere                 %s" % "  ".join("cfg %s" % c for c, _, _ in CAS))
for nom, k in REPERES:
    ligne = []
    for _, plat, taille in CAS:
        ligne.append("%5.0f" % (plat + k * taille))
    print("%-22s %s" % (nom, "  ".join(ligne)))

print("\nsommet de la tour : %.0f mm" % HEIGHT)
print("\n--- ce qui est atteignable ---")
for nom, k in REPERES:
    hauts = [plat + k * taille for _, plat, taille in CAS]
    dedans = sum(1 for h in hauts if h <= HEIGHT)
    print("  %-22s %d/3 configurations sous le sommet   (%s)"
          % (nom, dedans, "atteignable" if dedans == 3 else "HORS TOUR"))

print("\n=== le tourillon a %.0f est deja a quelle hauteur du corps ? ===\n"
      % TOUR_Z)
for c, plat, taille in CAS:
    frac = (TOUR_Z - plat) / taille
    proche = min(REPERES, key=lambda r: abs(r[1] - frac))
    print("  config %s (enfant %.0f cm) : %.2f de la taille -> %s"
          % (c, taille / 10.0, frac, proche[0]))

print("\n=== ou poser la planche sous le tourillon ===\n")
sous_tour = TOUR_Z - TOUR_D / 2.0
for haut in (790.0, 780.0, 760.0, 740.0):
    bas = haut - PLANCHE_H
    print("planche %3.0f-%3.0f   jeu sous le tourillon %2.0f mm"
          % (bas, haut, sous_tour - haut))
    for c, plat, taille in CAS:
        vide = bas - plat
        frac = ((bas + haut) / 2.0 - plat) / taille
        proche = min(REPERES, key=lambda r: abs(r[1] - frac))
        etat = ("torse bloque" if vide < 89.0 else
                "tete passe" if vide > 230.0 else "ZONE 89-230")
        print("   cfg %s : vide sous la planche %3.0f mm (%s), milieu au %s"
              % (c, vide, etat, proche[0]))
    print()
