# -*- coding: utf-8 -*-
"""
Qu'est-ce qui passe, et qu'est-ce qui se coince, dans une ouverture du flanc.

Question de Gabriel le 05-08-2026, apres la photo du concurrent : les fentes
de 32 mm ne peuvent-elles pas prendre un pied ou un bras ?

On ne repond pas a l'instinct. On pose les cotes du corps d'un enfant de 1 a
4 ans, on les compare a la largeur de l'ouverture, et on regarde CE QUI ARRETE
le membre. Deux dangers differents, qu'il faut cesser de confondre :

  CHUTE   — la jambe sort, l'enfant tombe de la hauteur du plateau. C'est la
            photo. Grave. Il faut que la JAMBE ne passe pas.
  COINCEMENT — un membre entre et ne ressort pas. Ca fait pleurer, ca ne fait
            pas tomber. Deux geometries le produisent : une ouverture qui se
            RETRECIT (coin), ou un membre qui passe dans un sens et tourne.

ATTENTION A CE QUE CE SCRIPT NE PEUT PAS FAIRE : ce sont des cotes typiques de
la litterature anthropometrique, pas un gabarit normatif. Aucune norme
canadienne ne couvre les tours d'apprentissage ; la specification ASTM
"learning towers" doit etre lue et les gabarits passes sur le prototype REEL.
Ce calcul dit ou chercher, il ne remplace pas l'essai.
"""

# --- cotes du corps, enfant 12 mois a 4 ans (mm) ---------------------------
# (nom, mini, maxi) — le MINI est ce qui compte pour "est-ce que ca passe"
CORPS = [
    ("doigt (index)",            11.0,  15.0),
    ("main a plat, epaisseur",   18.0,  22.0),
    ("orteils, epaisseur",       18.0,  25.0),
    ("poignet, epaisseur",       26.0,  32.0),
    ("poignet, largeur",         36.0,  44.0),
    ("avant-bras, mini",         42.0,  50.0),
    ("pied, epaisseur au coup",  42.0,  52.0),
    ("cheville",                 48.0,  58.0),
    ("main, largeur",            48.0,  60.0),
    ("avant-pied, largeur",      52.0,  65.0),
    ("bras (biceps)",            55.0,  70.0),
    ("mollet",                   90.0, 110.0),
    ("cuisse",                  110.0, 140.0),
    ("tete (gabarit reglement.)", 89.0, 89.0),
]

# bandes reglementaires connues (jeux exterieurs, ASTM F1487) — reprises ici
# comme garde-fous, meme si elles ne s'appliquent pas litteralement
BANDE_DOIGT = (9.5, 25.4)      # coincement de doigt
BANDE_TETE = (89.0, 230.0)     # coincement tete/cou

CANDIDATS = [
    ("fente fine (variante D)",   32.0, 260.0, "bouts demi-ronds R16"),
    ("poignee haute (retenue)",   40.0, 160.0, "bouts demi-ronds R20"),
    ("poignee basse (V0.3/V0.4)", 56.0, 250.0, "bouts demi-ronds R28"),
    ("fente V0.3 supprimee",      60.0, 320.0, "bouts demi-ronds R30"),
    ("hublot O100 (contre-ex.)", 100.0, 100.0, "cercle"),
    ("ouverture du concurrent",  200.0, 250.0, "photo du 05-08"),
]

print("=" * 78)
print("CE QUI PASSE DANS UNE OUVERTURE DU FLANC")
print("=" * 78)

for nom, larg, lg, forme in CANDIDATS:
    print("\n  %s — %.0f x %.0f mm, %s" % (nom, larg, lg, forme))
    passe = [c for c in CORPS if c[1] < larg]
    bloque = [c for c in CORPS if c[1] >= larg]
    limite = [c for c in CORPS if c[1] <= larg <= c[2]]
    print("     passe   : %s" % (", ".join(c[0] for c in passe) or "rien"))
    if limite:
        print("     LIMITE  : %s (la cote de l'enfant chevauche la largeur)"
              % ", ".join("%s %.0f-%.0f" % c for c in limite))
    premier = bloque[0][0] if bloque else "RIEN NE L'ARRETE"
    print("     arrete par : %s" % premier)

    # 1. la jambe peut-elle sortir ? c'est le danger de chute
    jambe = min(c[1] for c in CORPS if c[0] in
                ("cheville", "mollet", "avant-pied, largeur"))
    print("     CHUTE      : jambe %s (il faudrait %.0f mm, l'ouverture en "
          "fait %.0f)" % ("BLOQUEE  OK" if larg < jambe else "<<< PASSE",
                          jambe, larg))

    # 2. bandes de coincement
    d0, d1 = BANDE_DOIGT
    t0, t1 = BANDE_TETE
    print("     doigt      : %s" % ("<<< DANS LA BANDE %.1f-%.1f"
                                    % BANDE_DOIGT if d0 <= larg <= d1
                                    else "hors bande %.1f-%.1f  OK" % BANDE_DOIGT))
    print("     tete/cou   : %s" % ("<<< DANS LA BANDE %.0f-%.0f"
                                    % BANDE_TETE if t0 <= min(larg, lg) <= t1
                                    else "hors bande %.0f-%.0f  OK" % BANDE_TETE))

print("\n" + "=" * 78)
print("LE POINT QUE GABRIEL A RAISON DE SOULEVER")
print("=" * 78)
print("""
  A 32 mm, le poignet d'un petit (26 a 32 mm d'epaisseur) est PILE a la
  largeur de la fente. Une main passe a plat (18-22), le poignet suit de
  justesse, et l'avant-bras (42-50) bloque. Si l'enfant tourne le poignet de
  90 degres de l'autre cote, il presente 36-44 mm : ca ne revient plus.

  Ce n'est PAS un defaut de la variante D en particulier. La poignee haute de
  40 mm fait exactement pareil — c'est meme sa fonction, on y passe la main.
  Toute ouverture ou une main entre a ce comportement.

  Y a-t-il une largeur sans aucun risque ? Non, et ca se demontre :
    . bloquer la jambe            -> largeur < 48 mm
    . empecher la main d'entrer   -> largeur < 18 mm
    . rester hors bande doigt     -> largeur > 25.4 mm
  Les deux dernieres sont incompatibles. Toute ouverture ou la main n'entre
  pas est une ouverture qui coince un doigt.

  DONC : la seule ouverture a risque nul est l'absence d'ouverture (variante A,
  arche + poignee), ou une fausse fente NON TRAVERSANTE (rainure de 6 mm
  fraisee sur la face exterieure : meme rythme visuel, aucun passage).
""")

print("=" * 78)
print("CE QUI DOIT ETRE VRAI DE TOUTE FACON — le retrecissement")
print("=" * 78)
print("""
  Le vrai piege mecanique n'est pas la largeur, c'est le RETRECISSEMENT. Une
  ouverture qui se termine en pointe balaie toutes les largeurs de 32 a 0, donc
  traverse la bande doigt 9.5-25.4 : le doigt y entre puis se coince en coin.

  Les fentes de la variante D se terminent en DEMI-ROND de rayon 16 : la
  largeur ne descend jamais sous 32 sauf sur les 16 derniers millimetres, ou
  la paroi est un arc de cercle — un doigt s'y arrete au contact et ressort
  tout droit, il ne se coince pas dans un arc.

  C'est la seule chose a ne jamais laisser "embellir" : si quelqu'un transforme
  ces fentes en gouttes, en feuilles ou en losanges pour faire joli, il
  reintroduit un coin et donc un piege a doigt. Bouts demi-ronds, point.
""")

print("=" * 78)
print("VERDICT")
print("=" * 78)
print("""
  Sur la question posee :
    . un PIED ne peut pas passer dans 32 mm (avant-pied 52-65) — au mieux les
      orteils entrent sur 18 mm d'epaisseur de panneau et ressortent.
    . une JAMBE ne peut pas passer (cheville 48-58). Le danger de la photo est
      elimine avec 16 mm de marge sur la cote la plus fine.
    . un BRAS ne peut pas passer (avant-bras 42-50). Il s'arrete au poignet.
    . un POIGNET peut passer et se coincer s'il tourne. Reel, mais c'est un
      danger de pleurs, pas de chute — et la poignee haute a le meme.

  A trancher par Gabriel, parce que c'est un arbitrage et pas un calcul :
    D  fentes traversantes 32 mm : le flanc respire, risque de coincement de
       poignet identique a celui de n'importe quelle poignee.
    D' memes fentes mais NON TRAVERSANTES (rainure 6 mm sur la face
       exterieure) : meme dessin, aucun passage possible. Coute une passe
       d'usinage de plus et perd la lumiere qui traverse.
    A  rien du tout : arche + poignee haute. Le plus sur, le plus austere.

  ET DANS TOUS LES CAS : passer les gabarits reels (doigt, torse 89, tete 230)
  sur le prototype. Ce script dit ou regarder, il ne certifie rien.
""")
