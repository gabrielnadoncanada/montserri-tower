# -*- coding: utf-8 -*-
"""
Module produit : coffre a jouets ouvert.

D'apres la photo de reference fournie par Gabriel. Cotes ESTIMEES : rien n'est
mesure sur l'objet reel.

SECURITE — le point qui decide de tout : ce coffre n'a PAS de couvercle.

Le couvercle est le seul vrai danger d'un coffre a jouets, et il a fait
reglementer le produit ailleurs qu'ici : un couvercle rabattant peut assommer
un enfant penche dans le coffre, lui ecraser les doigts, ou l'enfermer. La
reglementation federale americaine (16 CFR 1500.86) impose pour cette raison
un support de couvercle qui tient dans toute position, et la norme ASTM F963
exige en plus une ventilation permanente au cas ou un enfant se glisserait
dedans.

Un coffre ouvert supprime les trois risques d'un coup, sans piece mecanique
qui puisse se rompre. C'est un choix de conception, pas une economie : ne
jamais ajouter de couvercle a ce produit sans reprendre entierement l'audit.

Restent a verifier (audit_coffre.py) :
  - coincement : aucune ouverture entre 89 et 230 mm ;
  - basculement : un enfant s'appuie sur le bord, ou grimpe dedans ;
  - aretes : tout arrondi, un coffre se prend a pleines mains.
"""
import sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
from fab_kit import Piece

NOM = "Coffre a jouets"
VERSION = "V0.1 — etude de faisabilite, 31-07-2026"

# --- panneau ---------------------------------------------------------------
EPAISSEUR = 18.0
FEUILLE = "4x8"
SAIGNEE = 6.0
ECROU_DIA = 10.2
RAINURE_PROF = 6.0

# --- encombrement ----------------------------------------------------------
LONG_HORS = 720.0        # un enfant de 3 ans atteint le fond depuis un bord
PROF_HORS = 400.0
HAUTEUR = 380.0          # bord a hauteur de hanche d'un enfant de 3 ans

# Les longs et le fond entrent DANS la rainure des flancs : leur longueur est
# la distance entre flancs PLUS deux fois la profondeur de rainure. Oublier ce
# terme laisse les rainures vides et le panneau en appui sur rien.
LONG_INT = LONG_HORS - 2 * EPAISSEUR + 2 * RAINURE_PROF      # 696
PROF_INT = PROF_HORS - 2 * EPAISSEUR + 2 * RAINURE_PROF      # 376

# --- fond surleve ----------------------------------------------------------
# Le fond ne touche pas le sol : les flancs descendent plus bas et forment les
# pieds. Un fond pose au sol prend l'humidite d'un plancher lave et gonfle par
# le chant, la ou aucune finition ne tient.
FOND_Z = 60.0                                                # dessus du fond
# Le panneau long descend jusqu'au DESSOUS du fond, sinon le fond n'a plus de
# joue sur ses grands cotes et se voit par-dessous.
HAUT_LONG = HAUTEUR - (FOND_Z - EPAISSEUR)                   # 338

# --- arche de pied : deux appuis par flanc plutot qu'un chant continu. Un
# chant continu bascule sur son point haut des qu'un plancher n'est pas plan.
ARCHE_L, ARCHE_H = 240.0, 28.0

# --- poignee de flanc : on souleve le coffre plein a deux mains.
# 110 x 35 : la main passe largement, la petite cote reste tres en dessous des
# 89 mm du gabarit de tete.
POIGNEE_L, POIGNEE_H = 110.0, 35.0
POIGNEE_Z = HAUTEUR - 62.0

# --- encoche du panneau avant : prise de main pour tirer le coffre vers soi.
# Ouverte vers le haut, donc jamais un piege a doigts.
ENCOCHE_L, ENCOCHE_H = 180.0, 45.0

# --- rayon des coins visibles ---------------------------------------------
R_COIN = 22.0

# --- charge de calcul ------------------------------------------------------
CHARGE_JOUETS = 20.0     # kg de jouets, coffre plein
CHARGE_ENFANT = 25.0     # kg, l'enfant qui s'assoit sur le bord

# --- pieces a plat ---------------------------------------------------------
# Les deux flancs sont identiques, les deux longs aussi : quatre pieces pour
# deux references, plus le fond.
PIECES = [
    Piece("flanc", PROF_HORS, HAUTEUR, qte=2, groupe='moyenne'),
    Piece("panneau long", LONG_INT, HAUT_LONG, qte=2, groupe='grande'),
    Piece("fond", LONG_INT, PROF_INT, qte=1, groupe='grande'),
]

# --- contour du flanc et ouvertures ----------------------------------------
# rectangle simple, sens antihoraire depuis le coin avant bas
CONTOUR = [(0.0, 0.0), (PROF_HORS, 0.0),
           (PROF_HORS, HAUTEUR), (0.0, HAUTEUR)]

OUVERTURES = [
    # poignee
    ((PROF_HORS - POIGNEE_L) / 2.0, (PROF_HORS + POIGNEE_L) / 2.0,
     POIGNEE_Z - POIGNEE_H / 2.0, POIGNEE_Z + POIGNEE_H / 2.0,
     POIGNEE_H / 2.0),
    # arche de pied
    ((PROF_HORS - ARCHE_L) / 2.0, (PROF_HORS + ARCHE_L) / 2.0,
     0.0, ARCHE_H, ARCHE_H),
]

# --- boulonnerie -----------------------------------------------------------
# Deux boulons par jonction long/flanc, un par jonction fond/flanc. La rainure
# reprend la charge ; le boulon retient le panneau dans son logement.
BOULON_DIA = 6.0
PERCAGES_LONG = [FOND_Z + 60.0, HAUTEUR - 60.0]      # z des boulons de long
PERCAGE_FOND = FOND_Z + EPAISSEUR / 2.0

NB_BOULONS = 2 * (2 * len(PERCAGES_LONG) + 1)        # 2 flancs x 5
