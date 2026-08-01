# -*- coding: utf-8 -*-
"""
Module produit : lit d'enfant a barreaux, contreplaque de bouleau.

ATTENTION — produit REGLEMENTE au Canada, contrairement a la tour :
Reglement sur les lits d'enfant, berceaux et moises (DORS/2016-152), qui
renvoie a ASTM F1169. Les cotes ci-dessous ne sont pas des preferences,
ce sont des contraintes legales. Voir audit_lit.py.

Cotes de depart ESTIMEES d'apres la photo de reference et les dimensions
normalisees nord-americaines. A confirmer avant toute fabrication.
"""
import sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
from fab_kit import Piece

NOM = "Lit d'enfant a barreaux"
VERSION = "V0.3 — 3 hauteurs de sommier, 880 mm, 29-07-2026"

# --- panneau ---------------------------------------------------------------
EPAISSEUR = 18.0
FEUILLE = "4x8"
SAIGNEE = 6.0
ECROU_DIA = 10.2
RAINURE_PROF = 6.0

# --- cotes imposees par la norme et le matelas -----------------------------
# ASTM F1169 : matelas pleine grandeur 711 x 1321 mm (28 x 52 po).
MATELAS_L, MATELAS_P = 1321.0, 711.0
JEU_MATELAS = 25.0          # ecart matelas/cote : le gabarit 60x100x100 du
                            # reglement ne doit passer nulle part -> < 30 mm
INT_L = MATELAS_L + 2 * (JEU_MATELAS / 2.0)     # interieur du lit
INT_P = MATELAS_P + 2 * (JEU_MATELAS / 2.0)
HORS_L = INT_L + 2 * EPAISSEUR
HORS_P = INT_P + 2 * EPAISSEUR

# 880 mm. J'avais d'abord monte a 1000 en croyant que les 660 mm de l'article
# 25 se mesuraient depuis le dessus du MATELAS ; ils se mesurent depuis la face
# superieure du SUPPORT. 12 cm de hauteur, 0,5 m2 de panneau et 5 kg avaient
# ete ajoutes pour rien. Voir l'en-tete d'audit_lit.py.
HAUTEUR = 880.0             # hors tout, pieds compris
# TROIS hauteurs de sommier. Le besoin vient du terrain : on ne veut pas se
# pencher au fond du lit pour prendre un nouveau-ne, et il faut au contraire
# descendre le sommier des que l'enfant se met debout.
#   haute   : nouveau-ne, on le souleve plusieurs fois par nuit
#   moyenne : il s'assoit seul
#   basse   : il se met debout et se hisse
# La position haute est a 550 et non 480 : c'est celle du meilleur du marche
# (Coco Village, 559 mm), et c'est exactement le confort demande. Marge de
# 330 mm sur les 230 exiges — on aurait pu monter encore, on garde du bois.
# Ecart de 175 mm entre positions, soit 105 mm de bois entre deux appuis.
SUPPORTS = {"HAUT": 550.0, "MOYEN": 375.0, "BAS": 200.0}
SUPPORT_BAS = SUPPORTS["BAS"]
SUPPORT_HAUT = SUPPORTS["HAUT"]
EP_MATELAS = 130.0

# Le sommier est un CADRE independant : deux longerons sur chant qui portent
# les lattes. Sur chant, le longeron a 70 mm de hauteur utile — 1,5 mm de
# fleche sous 150 N sur 1346 mm de portee, contre 8 mm s'il etait pose a plat.
LONGERON_H = 70.0           # hauteur du longeron, sur chant
LONGERON_H_Y = 18.0         # son epaisseur, vue en largeur de lit
EP_LATTE = 18.0             # les lattes reposent SUR le longeron, d'ou +18

# Le cadre est BOULONNE contre la face interieure des tetes, il ne repose pas
# dans une feuillure : une feuillure de 12 mm dans un panneau de 18 ne laisse
# que 6 mm de bois sous la charge de l'enfant. Deux boulons M6 par coin, dans
# des ecrous barillets loges dans le bout du longeron — la meme quincaillerie
# que la tour. Le bois travaille en compression locale sur l'ecrou metallique,
# jamais en arrachement de filetage.
#   6,5 x 18 mm de surface portante x 30 MPa = 3500 N par boulon,
#   contre 375 N reellement demandes (enfant + matelas, 4 coins).
CADRE_BOULON_DY = 9.0       # boulon au milieu de l'epaisseur du longeron
CADRE_BOULON_DZ = 20.0      # les deux boulons, a 20 mm de chaque bord du 70

# barreaux : le gabarit du reglement fait 60 mm -> espacement libre < 60.
# Le jeu ne se CHOISIT pas, il se REPARTIT : n barreaux laissent n+1 espaces,
# et fixer le pas a l'avance laissait 80 mm en bout de rangee — non conforme.
# On calcule le nombre de barreaux, puis le jeu exact qui en decoule.
BARREAU_LARG = 32.0
BARREAU_JEU_MAXI = 55.0     # marge sous les 60 reglementaires

# --- conversion en lit bambin ----------------------------------------------
# Le cote long est fait de DEUX panneaux superposes, pas d'un seul.
#   - le BAS ne se demonte jamais : c'est lui la barriere du lit bambin ;
#   - le HAUT se retire, et se reboulonne A PLAT contre le bas, a l'exterieur,
#     sur quatre inserts prevus d'avance.
# Aucune piece ne quitte le lit, rien a ranger ailleurs, rien a racheter.
#
# On n'a PAS retenu le cote d'acces (partie haute mobile), pourtant permis par
# l'article 7 : l'article 27 impose alors un verrou automatique a deux
# operations simultanees. C'est exactement le mecanisme qui a fait rappeler
# les lits a cote abaissable. Nos deux panneaux sont fixes et boulonnes.
JOINT_Z = 520.0             # hauteur du joint entre les deux panneaux
CEINTURE = (490.0, 550.0)   # bande PLEINE ou tombe le joint : 30 mm de bois de
                            # chaque cote, et aucun barreau n'est coupe en deux
GOUJON_D, GOUJON_L = 8.0, 30.0
GOUJON_N = 3                # ils alignent et lient les deux panneaux entre eux
RANGEMENT_INSERT = 4        # inserts M6 qui recoivent le panneau haut range
# Barriere du lit bambin : ASTM F1821 / 16 CFR 1217 exigent 127 mm au-dessus
# de la surface de couchage. Chez nous JOINT_Z - (BAS + matelas), verifie par
# audit_lit.py.
BARRIERE_MINI = 127.0


def repartir_barreaux(largeur_libre, larg=BARREAU_LARG, jeu_maxi=BARREAU_JEU_MAXI):
    """Nombre de barreaux et jeu reel, reparti uniformement."""
    import math
    n = int(math.ceil((largeur_libre - jeu_maxi) / (larg + jeu_maxi)))
    return n, (largeur_libre - n * larg) / (n + 1)

# --- pieces a plat ---------------------------------------------------------
# Les barreaux sont des FENTES usinees dans les panneaux, pas des tourillons
# rapportes : la surface payee reste celle du rectangle englobant.
# Les cotes longs et les fentes de barreaux sont usines UNE FOIS : leurs cotes
# ne peuvent pas dependre de la hauteur choisie. On les cale sur la position
# BASSE, la plus exigeante, et elles restent valables aux trois hauteurs.
# Le cote descend jusqu'au dessous du longeron en position basse : ainsi rien
# ne depasse sous le bord du cote, a aucune des trois hauteurs.
COTE_Z0 = SUPPORT_BAS - EP_LATTE - LONGERON_H       # 112 mm de garde au sol
COTE_H = HAUTEUR - COTE_Z0
BARRIERE_H = JOINT_Z - COTE_Z0                      # panneau bas, jamais retire
PANNEAU_HAUT_H = HAUTEUR - JOINT_Z                  # panneau haut, escamotable
N_BARREAUX_TETE, BARREAU_JEU = repartir_barreaux(INT_P)
N_BARREAUX_COTE, BARREAU_JEU_COTE = repartir_barreaux(INT_L)
PIECES = [
    Piece("tete", HORS_P, HAUTEUR, qte=2, groupe='grande'),
    # le cote long est en deux morceaux : voir la conversion en lit bambin
    Piece("barriere de cote", INT_L, BARRIERE_H, qte=2, groupe='grande'),
    Piece("panneau haut de cote", INT_L, PANNEAU_HAUT_H, qte=2, groupe='grande'),
    # sommier a LATTES, pas un panneau plein : l'analyse a montre qu'un
    # support plein de 1346 x 736 monopolise une feuille entiere a lui seul,
    # soit 150 $ de matiere pour une piece qu'on ne voit jamais.
    Piece("latte de sommier", 70.0, INT_P, qte=12),
    Piece("longeron de cadre", LONGERON_H, INT_L, qte=2),
]

# --- les DEUX rangees de barreaux ------------------------------------------
# Une seule rangee continue serait coupee en deux par le joint des panneaux.
# On menage une ceinture pleine a l'endroit du joint et on repartit les fentes
# de part et d'autre. Les tetes portent la meme ceinture, sinon elle ne se lit
# pas comme un parti pris mais comme un accident.
FENTE_Z0 = SUPPORT_BAS + 90.0       # sous le matelas aux trois hauteurs
FENTE_Z1 = HAUTEUR - 85.0           # 85 mm de bois plein sous le bord haut
RANGEES = [(FENTE_Z0, CEINTURE[0]), (CEINTURE[1], FENTE_Z1)]

# --- contour et ouvertures d'un panneau de tete ----------------------------
CONTOUR = [(0.0, 0.0), (HORS_P, 0.0), (HORS_P, HAUTEUR), (0.0, HAUTEUR)]
# arche des pieds + barreaux : declares comme ouvertures pour le controle
OUVERTURES = [(90.0, HORS_P - 90.0, 0.0, 120.0, 60.0)]      # arche entre pieds
for i in range(N_BARREAUX_TETE):
    x = EPAISSEUR + BARREAU_JEU + i * (BARREAU_LARG + BARREAU_JEU)
    for _z0, _z1 in RANGEES:
        OUVERTURES.append((x, x + BARREAU_LARG, _z0, _z1, 16.0))

# Quatre hauteurs de boulons, deux par panneau de cote : chacun des deux
# panneaux est tenu independamment par les tetes. Le joint ne porte rien.
BOULON_Z = (COTE_Z0 + 90.0, JOINT_Z - 60.0,         # barriere
            JOINT_Z + 60.0, HAUTEUR - 60.0)         # panneau haut
PERCAGES = [("assemblage tete-cote", x, z)
            for x in (35.0, HORS_P - 35.0) for z in BOULON_Z]
# --- les 4 inserts qui recoivent le panneau haut range ---------------------
# On ne perce PAS a une cote ronde : entre deux barreaux il n'y a que 54 mm de
# bois, et 220 mm tombait a 3 mm d'une fente. On vise le MILIEU d'un plein.
_PAS_COTE = BARREAU_LARG + BARREAU_JEU_COTE
_PREMIER_PLEIN = (EPAISSEUR + BARREAU_JEU_COTE + BARREAU_LARG
                  + BARREAU_JEU_COTE / 2.0)


def milieu_plein(k):
    """Centre du k-ieme plein entre deux fentes d'un cote long."""
    return _PREMIER_PLEIN + k * _PAS_COTE


RANGEMENT_X = (milieu_plein(1), milieu_plein(12))   # ~217 et ~1164, symetrique
RANGEMENT_Z = (COTE_Z0 + 70.0, JOINT_Z - 90.0)      # 182 et 430
# Trou BORGNE, jamais traversant : un O8 debouchant dans la face interieure
# tombe dans la zone ou l'enfant passe la main, au-dessus du matelas.
INSERT_D, INSERT_PROF = 8.0, 12.0       # laisse 6 mm de bois au fond
# les 12 percages du cadre : 2 par cote de lit x 2 boulons x 3 hauteurs
for _cle, _z in SUPPORTS.items():
    for _y in (EPAISSEUR + CADRE_BOULON_DY,
               HORS_P - EPAISSEUR - CADRE_BOULON_DY):
        for _dz in (CADRE_BOULON_DZ, LONGERON_H - CADRE_BOULON_DZ):
            PERCAGES.append(("cadre %s" % _cle, _y,
                             _z - EP_LATTE - LONGERON_H + _dz))
LAMURE_RAYON = 6.0

# --- couts -----------------------------------------------------------------
MINUTES_MACHINE = 52.0      # barreaux, 24 percages de cadre, 6 goujons
# 16 boulons d'assemblage (4 par jonction tete-cote, deux panneaux tenus
# separement) + 8 pour le cadre. Les 24 percages des tetes ne coutent que du
# temps machine : 8 servent a la fois.
QUINCAILLERIE = (24 * 1.10 + 24 * 0.60      # boulons M6 + ecrous barillets
                 + 16 * 0.15                # cache-trous, voir ci-dessous
                 + 6 * 0.10                 # goujons du joint
                 + 4 * 0.40)                # inserts de rangement du panneau
SURFACE_FINITION = 6.5

AUTRES_PIECES = [
    "16 boulons M6 + ecrous barillets (assemblage tete-cote) : les deux",
    "  panneaux de chaque cote sont tenus separement, 2 boulons chacun",
    "6 goujons O8 x 30 dans le joint des panneaux : ils alignent les deux",
    "  moitieres et empechent le cisaillement au joint sous poussee laterale",
    "4 inserts M6 a frapper dans la face exterieure des barrieres : c'est la",
    "  place du panneau haut une fois le lit converti en lit bambin. Il se",
    "  reboulonne dessus avec ses PROPRES boulons — rien a racheter, rien a",
    "  ranger ailleurs, rien qui se perde.",
    "GRAVURE obligatoire sur la face interieure des tetes, a cote des percages",
    "  MOYEN et HAUT : 'sommier en position basse avant de retirer le panneau'.",
    "  Rien n'empeche physiquement de convertir sommier haut — le matelas",
    "  deborderait alors la barriere. Grave, pas imprime : une notice se perd.",
    "8 boulons M6 + ecrous barillets pour le cadre de sommier : 2 par coin,",
    "  ils reprennent toute la charge et empechent le cadre de tourner.",
    "  Les tetes portent les 3 hauteurs de percage, le cadre se deplace.",
    "16 cache-trous O12 : a une hauteur donnee, 16 des 24 percages restent",
    "  ouverts. Un doigt d'enfant entre dans un trou de 6,5 mm — tous les lits",
    "  reglables du marche livrent ces bouchons, ce n'est pas une finition.",
    "matelas 1321 x 711 x 130 (achete, non fabrique)",
]
