# -*- coding: utf-8 -*-
"""
Ou l'enfant se cogne-t-il ?

L'enfant n'est pas debout quand il se cogne : il est en train de franchir.
On mesure donc le gabarit de passage — l'ouverture par laquelle la tete
traverse — plutot que la hauteur sous plafond.

Reperes : X = 0 a l'entree, 475 au comptoir. Z = 0 au sol.
"""
DEPTH, HEIGHT = 475.0, 900.0
P06 = dict(x0=165.0, x1=183.0, z0=710.0, z1=780.0, nom="P06 barre de securite")
P07 = dict(x0=445.0, x1=463.0, z0=795.0, z1=885.0, nom="P07 traverse sup comptoir")
PLATEAU_X = (200.0, 460.0)
CONFIGS = {'A': 465.0, 'B': 405.0, 'C': 345.0}

# tete d'enfant 18 mois - 4 ans : 45e au 95e percentile
TETE_LARG, TETE_HAUT = 150.0, 190.0

print("=== gabarit de passage vers le plateau ===\n")
for cfg in ("A", "B", "C"):
    z = CONFIGS[cfg]
    # l'enfant arrive de l'avant : il passe sous P06, au-dessus du plateau
    libre = P06['z0'] - z
    print("config %s  plateau %3.0f" % (cfg, z))
    print("   ouverture verticale sous P06 : %3.0f mm  (tete %3.0f) -> %s"
          % (libre, TETE_HAUT, "passe" if libre >= TETE_HAUT else "IL SE BAISSE"))
    # une fois sur le plateau, en se redressant, que rencontre le crane ?
    print("   arete basse de P06 a %3.0f mm au-dessus du plateau" % (P06['z0'] - z))
    print("   arete basse de P07 a %3.0f mm au-dessus du plateau" % (P07['z0'] - z))
    print()

print("=== ce que la tete rencontre en se redressant ===\n")
print("l'enfant se redresse dans la bande X = %.0f a %.0f (au-dessus du plateau)"
      % (PLATEAU_X[0], PLATEAU_X[1]))
for p in (P06, P07):
    dans = not (p['x1'] < PLATEAU_X[0] or p['x0'] > PLATEAU_X[1])
    # marge horizontale entre la piece et l'aplomb du plateau
    if p['x1'] <= PLATEAU_X[0]:
        d = PLATEAU_X[0] - p['x1']
        ou = "%3.0f mm en avant du plateau" % d
    elif p['x0'] >= PLATEAU_X[1]:
        d = p['x0'] - PLATEAU_X[1]
        ou = "%3.0f mm en arriere du plateau" % d
    else:
        ou = "A L'APLOMB du plateau"
    print("%-28s %s   %s" % (p['nom'], ou,
                             "<-- dans le volume de la tete" if dans else ""))

print("\n=== l'angle vif ===\n")
print("chant de contreplaque 18 mm : l'arete presente %.0f mm de portee" % 18.0)
print("un tourillon O30 presente une surface convexe : au contact la charge")
print("s'etale au lieu de se concentrer sur une arete de 18 mm.")
