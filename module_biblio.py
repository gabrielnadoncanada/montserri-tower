# -*- coding: utf-8 -*-
"""
Module produit : bibliotheque a presentation frontale, trois niveaux.

D'apres la photo de reference fournie par Gabriel. Cotes ESTIMEES : rien n'est
mesure sur l'objet reel.

POURQUOI LA PRESENTATION FRONTALE — c'est tout le produit. Un enfant qui ne
lit pas encore ne choisit pas un livre par sa tranche : il le choisit par sa
couverture. Une etagere ordinaire range les livres de champ et les rend
invisibles ; ici chaque livre est presente de face, incline contre son
dosseret, et se remet en place tout seul.

Consequence de conception : la profondeur utile d'un casier n'est pas celle
d'un livre pose a plat, c'est celle qu'il faut pour qu'un livre INCLINE tienne
sans glisser. C'est l'angle qui commande, pas la taille des livres.

SECURITE — le basculement est le seul vrai danger. Un meuble haut et peu
profond, contre lequel un enfant tire pour se lever, bascule vers l'avant. La
profondeur des pieds et le recul du dossier sont dimensionnes pour ca ; voir
audit_biblio.py. Ce produit n'est PAS ancre au mur : s'il devait l'etre, ce
serait un aveu que sa base est trop courte.
"""
import sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
from fab_kit import Piece

NOM = "Bibliotheque a presentation frontale"
VERSION = "V0.1 — etude de faisabilite, 31-07-2026"

# --- panneau ---------------------------------------------------------------
EPAISSEUR = 18.0
FEUILLE = "4x8"
SAIGNEE = 6.0
ECROU_DIA = 10.2
RAINURE_PROF = 6.0

# --- encombrement ----------------------------------------------------------
LARG_HORS = 600.0        # deux livres de front, largeur d'album jeunesse
# 380 et non 300 : a 300 mm de base pour 700 mm de hauteur, 27 N de traction
# horizontale suffisaient a renverser le meuble — un enfant de 2 ans tire plus
# fort que ca pour se mettre debout. La profondeur est ce qui tient un meuble
# haut, pas une equerre murale : une equerre se devisse, se pose sur du gypse
# creux, ou ne suit pas au demenagement.
PROF_HORS = 380.0
HAUTEUR = 700.0          # niveau haut atteignable par un enfant de 3 ans

LARG_INT = LARG_HORS - 2 * EPAISSEUR + 2 * RAINURE_PROF      # 576

# --- les trois niveaux -----------------------------------------------------
# Z du DESSUS de chaque tablette, mesure au bord avant. Le pas de 190 mm
# laisse passer un album de 25 cm de haut presente incline.
NIVEAUX = [180.0, 370.0, 560.0]
PAS = NIVEAUX[1] - NIVEAUX[0]

# Inclinaison de la tablette : le livre s'appuie en arriere et ne glisse pas.
# 12 degres suffisent ; au-dela le livre glisse vers le fond et l'enfant ne
# voit plus que la tranche superieure.
ANGLE_DEG = 12.0

# La tablette va jusqu'au DOS du meuble. Une tablette courte laisserait un
# vide derriere chaque casier — et surtout, le livre n'aurait rien contre quoi
# s'appuyer : incline vers l'arriere, il glisse jusqu'a rencontrer quelque
# chose. Ce quelque chose doit etre le dos, pas le vide.
TABLETTE_P = PROF_HORS - EPAISSEUR                            # 362

# Dos plein : il ferme les casiers, recoit l'appui des livres, et triangule
# les deux flancs. Il remplace les trois dosserets separes de la V0.1a, qui
# laissaient 212 mm de vide inutilisable derriere chaque niveau.
DOS_H = HAUTEUR

# Rebord avant : empeche le livre de tomber quand un enfant tire dessus.
REBORD_H = 55.0

# --- pieds : arche decoupee dans le flanc, deux appuis par flanc ------------
ARCHE_L, ARCHE_H = 160.0, 30.0

# --- rayon des coins visibles ---------------------------------------------
R_COIN = 26.0

# --- charge de calcul ------------------------------------------------------
CHARGE_LIVRES = 12.0     # kg, les trois niveaux pleins d'albums
CHARGE_TRACTION = 15.0   # kg, l'enfant qui tire sur le bord haut pour se lever

# --- pieces a plat ---------------------------------------------------------
PIECES = [
    Piece("flanc", PROF_HORS, HAUTEUR, qte=2, groupe='grande'),
    Piece("tablette", TABLETTE_P, LARG_INT, qte=3, groupe='moyenne'),
    Piece("dos", DOS_H, LARG_INT, qte=1, groupe='grande'),
    Piece("rebord", REBORD_H, LARG_INT, qte=3),
    Piece("traverse arriere", 120.0, LARG_INT, qte=1),
]

# --- contour du flanc ------------------------------------------------------
CONTOUR = [(0.0, 0.0), (PROF_HORS, 0.0),
           (PROF_HORS, HAUTEUR), (0.0, HAUTEUR)]

OUVERTURES = [
    ((PROF_HORS - ARCHE_L) / 2.0, (PROF_HORS + ARCHE_L) / 2.0,
     0.0, ARCHE_H, ARCHE_H),
]

# --- boulonnerie -----------------------------------------------------------
BOULON_DIA = 6.0
# deux boulons par tablette et par flanc, un par dosseret, plus la traverse
NB_BOULONS = 2 * (3 * 2 + 3 + 1)      # tablettes, dos, traverse
