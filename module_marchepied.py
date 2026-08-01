# -*- coding: utf-8 -*-
"""
Module produit : marchepied deux marches pour enfant.

D'apres la photo de reference. Cotes ESTIMEES : rien n'est mesure sur l'objet.

Produit NON reglemente au Canada, contrairement au lit ([[module-lit-enfant]]) :
pas de DORS specifique aux marchepieds. Restent les regles de bon sens qui
valent pour tout meuble ou un enfant monte, et qu'on s'impose :
  - basculement : c'est le seul vrai danger d'un marchepied ;
  - coincement : aucune ouverture entre 89 et 230 mm ;
  - aretes : tout arrondi, rien de vif a hauteur de genou.
Voir audit_marchepied.py.
"""
import sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
from fab_kit import Piece

NOM = "Marchepied deux marches"
VERSION = "V0.1 — etude de faisabilite, 29-07-2026"

# --- panneau ---------------------------------------------------------------
EPAISSEUR = 18.0
FEUILLE = "4x8"
SAIGNEE = 6.0
ECROU_DIA = 10.2
RAINURE_PROF = 6.0

# --- encombrement ----------------------------------------------------------
LARG_HORS = 380.0                       # tient entre deux jambes d'adulte
# La marche entre DANS la rainure des deux cotes : sa longueur n'est pas la
# distance entre flancs, c'est cette distance plus deux fois la profondeur de
# rainure. Oublier ce detail laisse les rainures vides et la marche en appui
# sur rien.
LARG_INT = LARG_HORS - 2 * EPAISSEUR + 2 * RAINURE_PROF     # 356
PROF = 420.0
MARCHE_BASSE = 150.0                    # dessus de la marche basse
MARCHE_HAUTE = 300.0                    # dessus de la marche haute
PROF_BASSE = 200.0                      # x de 0 a 200
# Le flanc DEPASSE la marche haute de DEBORD_ARR. Sans ce debord, l'enfant
# debout au bord arriere du palier haut a son centre de gravite a 85 mm du
# pivot : 34 N suffisent a faire basculer le marchepied. Avec 40 mm de
# debord on passe a 47 N, pour zero matiere en plus — le flanc est deja
# decoupe dans un rectangle de 420.
DEBORD_ARR = 40.0
MARCHE_HAUTE_FIN = PROF - DEBORD_ARR    # 380
PROF_HAUTE = MARCHE_HAUTE_FIN - PROF_BASSE   # 180

# Le flanc depasse de REBORD au-dessus de chaque marche. Ce n'est pas
# decoratif : c'est ce qui empeche le pied de riper sur le cote, et c'est dans
# ce rebord qu'on decoupe la poignee.
REBORD = 80.0
H_BAS = MARCHE_BASSE + REBORD           # 230
HAUTEUR = MARCHE_HAUTE + REBORD         # 380 hors tout

# --- poignees : une par palier, on souleve le marchepied par n'importe quel
# cote. 100 x 30 : la main passe, le gabarit de 89 mm ne passe pas.
POIGNEE_L, POIGNEE_H = 100.0, 30.0
POIGNEES = [(PROF_BASSE / 2.0, (MARCHE_BASSE + H_BAS) / 2.0),
            ((PROF_BASSE + PROF) / 2.0, (MARCHE_HAUTE + HAUTEUR) / 2.0)]

# --- arche de pied : deux appuis par flanc plutot qu'un chant continu. Sur un
# sol de salle de bain qui n'est jamais plan, un chant continu bascule sur son
# point haut ; deux appuis se posent toujours.
ARCHE_L, ARCHE_H = 190.0, 26.0

# --- charge de calcul ------------------------------------------------------
CHARGE_ENFANT = 25.0        # kg, un enfant de 5-6 ans
CHARGE_MAXI = 75.0          # kg annonces : un adulte monte dessus, toujours

# --- pieces a plat ---------------------------------------------------------
# Le flanc est un escalier : deux flancs retournes tete-beche s'imbriquent, la
# marche haute de l'un se logeant sous le rebord bas de l'autre. Le biais vaut
# la profondeur du palier bas.
PIECES = [
    Piece("flanc", PROF, HAUTEUR, qte=2, biais=PROF_BASSE, groupe='grande'),
    Piece("marche basse", PROF_BASSE, LARG_INT, qte=1),
    Piece("marche haute", PROF_HAUTE, LARG_INT, qte=1),
    Piece("traverse arriere", 90.0, LARG_INT, qte=1),
]

# --- contour du flanc et ouvertures ----------------------------------------
# profil en escalier, sens antihoraire depuis le coin avant bas
CONTOUR = [(0.0, 0.0), (PROF, 0.0), (PROF, HAUTEUR),
           (PROF_BASSE, HAUTEUR), (PROF_BASSE, H_BAS), (0.0, H_BAS)]
OUVERTURES = [(x - POIGNEE_L / 2.0, x + POIGNEE_L / 2.0,
               z - POIGNEE_H / 2.0, z + POIGNEE_H / 2.0, POIGNEE_H / 2.0)
              for x, z in POIGNEES]
OUVERTURES.append(((PROF - ARCHE_L) / 2.0, (PROF + ARCHE_L) / 2.0,
                   0.0, ARCHE_H, ARCHE_H))

PERCAGES = [("marche basse avant", 45.0, MARCHE_BASSE - 9.0),
            ("marche basse arriere", PROF_BASSE - 45.0, MARCHE_BASSE - 9.0),
            ("marche haute avant", PROF_BASSE + 45.0, MARCHE_HAUTE - 9.0),
            ("marche haute arriere", PROF - 45.0, MARCHE_HAUTE - 9.0),
            ("traverse basse", PROF - 9.0, 60.0),
            ("traverse haute", PROF - 9.0, 140.0)]
LAMURE_RAYON = 6.0

# --- couts -----------------------------------------------------------------
MINUTES_MACHINE = 11.0      # deux profils, quatre poignees, douze percages
QUINCAILLERIE = 12 * 1.10 + 12 * 0.60
SURFACE_FINITION = 1.4

AUTRES_PIECES = [
    "12 boulons M6x35 + 12 ecrous barillets O10x12",
    "4 patins antiderapants sous les pieds — sur un carrelage mouille, c'est",
    "  eux qui tiennent le marchepied, pas la masse",
    "bandes antiderapantes sur les deux marches",
]
