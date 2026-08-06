# -*- coding: utf-8 -*-
"""
Tour d'apprentissage "Petit Eveil" — V0.4

V0.3 + une seule decision, prise le 05-08-2026 : le tourillon bas avant (P08,
hetre O28 a z=90) devient une MARCHE FIXE. C'etait un cale-pied rond de 28 mm
sur lequel on marche — au point qu'il avait fallu lui poser une goupille
anti-rotation pour qu'il ne roule pas sous le pied. Une planche a sa place.

Consequences chiffrees dans etudes/etude_marche_fixe.py :
  . la marche mobile remonte de 160/210/260 a 180/230/280, sinon la montee de
    la config C tomberait a 70 mm (mini 85). La montee MAXIMALE passe du coup
    de 260 a 190 mm : c'est le vrai gain de la V0.4.
  . la marche fixe est LA MEME REFERENCE que la mobile (105 x 376, boulon au
    centre). Sa rainure est reculee de 35 mm, c'est elle qui fait le giron.
  . la poignee basse recule de 130..400 a 150..400 : la rainure de la marche
    fixe debouchait dedans.
  . le lest passe sous la marche FIXE : il ne bouge plus jamais et la marche
    mobile perd 2,26 kg a manipuler a chaque reconfiguration.
  . nesting : les accessoires de 3 tours ne tiennent plus dans la bande d'une
    feuille (735 mm demandes, 668 disponibles). En melangeant les feuilles :
    2,92 tour/feuille au lieu de 3,00, soit +2,7 % de matiere.

Repere : X = profondeur (0 = cote entree), Y = largeur, Z = hauteur. 1 u = 1 mm.
Ni la V0.1 ni la V0.3 ne sont detruites : leurs collections sont masquees.
"""
import sys, bpy, bmesh, math
from mathutils import Vector, Matrix
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K
import materials_kit as MAT

# =====================================================================
# 1. PARAMETRES
# =====================================================================
# 364 et non 424 : 460 hors tout etait 15 % de plus que le concurrent
# (400). Les epaules d'un enfant de 2 a 4 ans font 280 mm, 364 reste
# confortable. Cette largeur multiplie TOUTES les pieces transversales.
TH, W_IN = 18.0, 364.0
W_TOT = W_IN + 2 * TH                       # 460
# 460 : le seuil de 406 mm etait faux. Il supposait le flanc rectangulaire,
# alors que c'est un TRAPEZE — le montant avant est incline de (0,0) a
# (TOP_X, HEIGHT). Un flanc retourne a 180 degres presente un bord de MEME
# PENTE et s'emboite : une paire tete-beche occupe 2*DEPTH - TOP_X au lieu de
# 2*DEPTH, soit 185 mm de gagnes par paire. On tient donc 3 flancs par rangee
# jusqu'a 460 de profondeur. Voir etude_imbrication_tete_beche.py.
#
# 880 et non 900 : a 900 les accessoires de 3 tours debordaient de la bande
# libre de 7 mm. 20 mm de moins sur le flanc rendent 20 mm de bande par
# rangee, soit 47 mm de marge. Le plateau plafonne a 440, donc la hauteur du
# flanc ne sert qu'au garde-corps.
DEPTH, HEIGHT, TOP_X = 460.0, 880.0, 185.0
DADO_D, DADO_H = 6.0, TH + 0.4
PIECE_W = W_IN + 2 * DADO_D                 # 436
HOLE_D, CBORE_D, CBORE_DP = 6.5, 12.0, 2.0
DOWEL_D, DOWEL_DP, DOWEL_OFF, DOWEL_LEN = 10.2, 13.0, 15.0, 12.0
# goupille anti-rotation des tourillons : sans elle la barre tourne des que
# le serrage flue (couple retenu 1,2 N.m contre 1,26 applique par l'enfant).
ERGOT_D, ERGOT_OFF = 4.0, 8.0

CONFIG = 'A'
# Pas serre (60 mm entre positions de plateau) plutot qu'ecartement maximal :
# c'est ce qui permet TROIS configurations avec les trois planches montees a
# chaque fois.
# (None reste gere : une piece peut etre retiree dans une configuration.)
# La marche mobile monte AVEC le plateau : c'est le meme geste de
# reconfiguration, et c'est ce qui leve le plafond du plateau a 440.
# 180/230/280 et non 160/210/260 : la marche FIXE occupe maintenant le 90, et
# 160 - 90 = 70 mm de montee, sous le minimum de 85. Le pas de 50 mm entre
# positions est impose par les rainures. Resultat : 90+190+160 en A,
# 90+140+150 en B, 90+90+140 en C — plus aucune montee au-dessus de 190.
# La marche fixe garde la meme cote dans les trois configurations : c'est ce
# qui la rend fixe, une seule rainure existe pour elle dans le flanc.
CONFIGS = {'A': {'P05F': 90.0, 'P05M': 280.0, 'P03': 440.0},
           'B': {'P05F': 90.0, 'P05M': 230.0, 'P03': 380.0},
           'C': {'P05F': 90.0, 'P05M': 180.0, 'P03': 320.0}}

# PIEGE : la V0.1 et la V0.3 restent dans le fichier. Sans prefixe, Blender
# renomme en .001 et le controle metrologique mesure les pieces de l'ancienne
# version sans rien signaler.
PFX = "V04_"

# planche : emprise X, X du boulon unique, niveaux, cote d'engagement.
#   'avant'   : la rainure debouche sur le chant d'entree, la planche bute au fond
#   'arriere' : elle debouche sur le chant comptoir, la planche bute a l'avant
# Le plateau est engage par l'arriere : il ne laisse que 15 mm de rainure ouverte
# derriere lui, contre le comptoir, au lieu de 105 mm ouverts devant.
# Plus de marche intermediaire : une marche et un plateau. Le plateau
# surplombe la marche de 45 mm (145 contre 190), ce qui laisse 105 mm de giron
# libre — la part de marche sur laquelle le pied se pose reellement.
# 55-165 et non 40-190 : le montant avant est incline, donc plus la marche
# monte, plus elle sortait du profil — jusqu'a 14,7 mm en porte-a-faux sans
# appui de rainure a 260. A 55 elle affleure dans les trois positions. Le
# giron utile ne bouge pas (90 mm) : il etait limite par le bord du flanc,
# pas par la longueur de la planche.
# 60 et non 55 : la marche mobile monte maintenant a 280, et le bord avant du
# flanc y passe a x = 58,9. A 55 elle aurait deborde du profil de 3,9 mm.
# 105 de profondeur et non 110 : c'est ce que laisse le nez a 60 pour un fond
# de rainure inchange a 165.
#
# P05F : la marche FIXE. Meme piece que la mobile — 105 x 376, boulon au
# centre — mais sa rainure est 35 mm plus en arriere... non : 35 mm plus en
# AVANT (25..130 contre 60..165). C'est ce decalage qui donne le giron de
# 35 mm entre les deux marches ; sans lui elles seraient exactement l'une
# au-dessus de l'autre. Le nez a 25 : le bord avant du flanc est a x = 18,9
# a la cote 90, la marche est donc en retrait de 6,1 mm, elle ne deborde pas.
# Le fond de rainure a 130 est ce qui oblige la poignee basse a reculer.
PIECES = {'P05F': dict(x0=25.0,  x1=130.0, bolt=77.5, tops=[90.0],
                       sens='avant',   label="P05_Marche_fixe"),
          'P05M': dict(x0=60.0,  x1=165.0, bolt=112.5,
                       tops=[180.0, 230.0, 280.0],
                       sens='avant',   label="P05_Marche_mobile"),
          # plateau ramene de 260 a 240 de profondeur : a 260 il ne restait
          # que 85 mm de giron sur la marche, trop peu pour un pied.
          # x1 = DEPTH : le plateau va jusqu'au bord arriere. Les 15 mm de
          # rainure laissee ouverte venaient de la V0.3 a trois planches, ou
          # le flanc etait plus profond que la cascade ; ici ils ne faisaient
          # que creuser un vide contre le comptoir.
          # x0 = 185 : vu de haut il restait 40 mm de vide entre la marche
          # (finit a 165) et le plateau. Conforme (< 89, > 25, < 100) mais
          # inutilement large : a 275 de profondeur la bande d'accessoires
          # fait encore 1191/1220, le nesting 3 tours/feuille tient. Fermer
          # completement (165) le casserait.
          'P03': dict(x0=185.0, x1=460.0, bolt=320.0, tops=[320.0, 380.0, 440.0],
                      sens='arriere', label="P03_Plateau")}


def rainure_x(p):
    """Emprise X de la rainure : elle deborde du cote par lequel on engage."""
    return ((-20.0, p['x1']) if p['sens'] == 'avant'
            else (p['x0'], DEPTH + 20.0))

# P06 etait une planche 18 x 70 a z 710-780 : l'enfant s'y accrochait en
# montant et son chant a 0,5 mm de casse-arete faisait une arete vive a
# hauteur de choc. Devenue un tourillon de hetre, remontee a 850. Le montant
# avant etant incline (0,0)->(185,900), monter oblige a reculer : voir
# etude_placement_tourillon.py.
# O28 et non O32 : la fourchette de prehension d'une main de 2 a 4 ans est
# 25-30 mm. On perd 41 % d'inertie (30 172 contre 51 472 mm4), ce qui laisse
# 0,61 mm de fleche sous 150 N sur 424 mm de portee : sans consequence.
# monte au maximum : a 874 il reste tout juste les 12 mm de bois exiges
# jusqu'au bord superieur du flanc. Reculer davantage n'y changerait rien,
# au-dela de cx = 210 c'est le sommet qui bloque, plus le montant incline.
# Sommet du rond : 888, aligne sur celui de P07.
TOUR_D, TOUR_CX, TOUR_CZ = 28.0, 210.0, 854.0
RAILS = {'P06': dict(forme='rond', dia=TOUR_D, cz=TOUR_CZ, ergot=True,
                     x0=TOUR_CX - TOUR_D / 2.0, x1=TOUR_CX + TOUR_D / 2.0,
                     z0=TOUR_CZ - TOUR_D / 2.0, z1=TOUR_CZ + TOUR_D / 2.0,
                     bx=TOUR_CX, bz=[TOUR_CZ], face='max',
                     label="P06_Tourillon_prehension"),
         # pas de tourillon a l'arriere : personne ne s'y agrippe, l'enfant lui
         # tourne le dos. Une bielle de plus n'aurait apporte que de la masse
         # en haut et cote comptoir, la ou elle degrade le renversement.
         #
         # P07 descendue de 795-885 a 700-837 puis elargie a 137 : les trois
         # configurations gardent un vide > 230 mm sous la planche (la tete
         # passe, pas de coincement). L'entraxe des boulons passe de 40 a
         # 93 mm, ce qui la rend nettement plus contreventante — et elle est
         # desormais la seule liaison rigide du haut.
         # remontee de 58 mm : elle couvre maintenant la hanche de l'enfant
         # (865-881 selon la configuration), le seul repere du corps qui soit
         # atteignable sous 900. On la monte SANS l'elargir : + 60 mm de bois
         # cote comptoir annulerait le recul du centre de gravite gagne en
         # supprimant le tourillon arriere.
         # z1 = 888 : sommet commun avec le tourillon. Le conge R20 du coin
         # arriere-haut limitait de toute facon a 898,3 en x = 463.
         # P07 et P09 sont desormais LA MEME PIECE : 110 x 364, memes
         # percages a 22 et 88 du bas. Une seule reference fabriquee en
         # double, le client ne peut plus les confondre. 110 et non 130 :
         # ca couvre toujours la hanche (bas a 758, hanche 840-856), ca
         # sort le vide P09->plateau de la config B de la zone 89-230
         # (242 mm), et la bande de nesting garde 54 mm de marge.
         'P07': dict(x0=DEPTH - 30.0, x1=DEPTH - 12.0, z0=758.0, z1=868.0,
                     bx=DEPTH - 21.0, bz=[780.0, 846.0], face='min',
                     label="P07_Traverse_comptoir"),
         # P08 SUPPRIME en V0.4. C'etait un tourillon hetre O28 a (79, 90),
         # vendu comme cale-pied mais utilise comme premiere marche : 28 mm de
         # giron, rond, et il avait fallu lui poser une goupille anti-rotation
         # justement parce qu'on marchait dessus. Le remplacer par un panneau
         # (P05F) donne 105 mm de giron plat, une liaison rigide de plus en bas
         # au lieu d'une bielle monoboulon, et permet de descendre le lest.
         # Ce qu'on paie : le nesting a 3 tours par feuille (voir l'entete).
         'P09': dict(x0=DEPTH - 40.0, x1=DEPTH - 22.0, z0=30.0, z1=140.0,
                     bx=DEPTH - 31.0, bz=[52.0, 118.0], face='min',
                     label="P09_Traverse_inf_comptoir")}

# ouvertures du flanc : (x0, x1, z0, z1, rayon)
# resserrees avec la profondeur : le flanc est passe de 475 a 425 de large.
# fentes avancees de 15 mm : a 310-370 le bord de la fente arrivait a 9 mm du
# boulon bas de P07, soit 3 mm de bois apres la lamure O12. Il aurait eclate
# au serrage. Voir etude_distances_bord.py.
# DESSIN DU FLANC — refait le 05-08-2026. Deux dangers, deux regles.
# Etudes : etudes/etude_flanc_ouvertures.py et etudes/etude_passage_membre.py
#
# REGLE 1 — la jambe qui sort. Photo d'un concurrent : l'enfant est debout sur
# le plateau et passe la jambe a travers la grande ouverture laterale. C'est le
# danger le plus grave, il vient de l'INTERIEUR, et seule la DIMENSION le
# corrige : plus petite cote <= 45 mm. Un pied de tout-petit fait 55 de large
# et 45 d'epaisseur ; s'il n'entre pas, la jambe ne suit pas.
#   -> les deux fentes de 60 x 320 de la V0.3 laissaient passer le pied.
#      Ce n'etait pas la fente qui etait fautive, c'etait sa LARGEUR.
#   -> la poignee basse de 250 x 56 aussi : 56 > 48, la jambe passait.
#
# REGLE 2 — l'echelle exterieure. Le panneau ne fait que 18 mm : toute
# ouverture a bord bas est un barreau. Ce qui protege n'est pas la forme mais
# l'absence de PREMIERE prise : sans rien sous 400 mm, la montee ne demarre
# pas. D'ou l'arche, ouverte sur le sol — on ne se tient pas dans quelque
# chose qui n'a pas de bord.
#
# CE QU'IL NE FAUT JAMAIS "EMBELLIR" : les bouts des fentes sont des
# DEMI-RONDS. Une pointe (goutte, feuille, losange) balaierait toutes les
# largeurs de 32 a 0 et traverserait la bande de coincement de doigt
# 9,5-25,4 mm. Un doigt s'arrete au contact d'un arc et ressort ; il se coince
# dans un coin.
ARCHE = (150.0, 390.0, -60.0, 85.0, 40.0)
# z0 = -60 : les conges du bas tombent hors du panneau, il ne reste que
# l'arche — 240 de large, 85 de haut, conges R40 en haut. 85 et non 110 :
# au-dela, le vide sol/arche entrerait dans la zone de piegeage 89-230.
# x 150..390 : le fond de rainure de la marche fixe est a 130 (20 mm de bois),
# et la lamure O12 du boulon bas de P09 va de 423 a 435.
POIGNEE_HAUTE = (195.0, 415.0, 780.0, 820.0, 20.0)
# 220 x 40. 40 de haut et non 56 : quatre doigts passent dans 35, un pied ne
# se cale pas dans 40.
FENTES = [(222.0, 254.0, 490.0, 720.0, 16.0),
          (289.0, 321.0, 490.0, 720.0, 16.0),
          (356.0, 388.0, 490.0, 720.0, 16.0)]
# 32 x 230, bouts demi-ronds R16. 32 : ni le pied (55 de large) ni la jambe
# (cheville 48) ne passent ; le bras s'arrete au poignet. z0 = 490 : rien en
# dessous une fois la poignee basse remplacee par l'arche, donc la sequence
# exterieure ne peut pas demarrer. 35 mm de bois entre fentes.
#
# ERREUR CORRIGEE LE 05-08, ET ELLE VALAIT LES DEUX DEFAUTS DE COMPOSITION :
# une premiere version traitait les lamures de boulon comme des zones
# d'exclusion sur TOUTE LA HAUTEUR du flanc. Une lamure O12 profondeur 2 est
# un POINT : celle de P06 est a (210, 854), celles de P07 a (439, 780) et
# (439, 846). Entre z 490 et 780, x = 210 est libre — la lamure de P06 est
# 70 mm plus haut. Le dessin etait donc comprime dans un terrain qui n'etait
# pas occupe : fentes poussees a l'arriere (centre 325 au lieu de 305) et
# poignee coincee a 28 mm du chant superieur.
#
# La composition tient maintenant sur trois egalites, et c'est ce qui la rend
# lisible plutot que subie :
#   . fentes et poignee partagent le meme axe   x = 305
#   . fentes et poignee ont la meme emprise      ~ 166 et 220, centrees
#   . ecart fentes->poignee = marge poignee->chant superieur = 60 mm
# Verifications : poignee a 18 mm de la lamure du boulon bas de P07 en x, a
# 22 mm du montant avant incline a z = 820, 60 mm du chant superieur. Fentes a
# 70 mm du montant avant a leur sommet, 72 mm du chant arriere.
OUVERTURES = [ARCHE, POIGNEE_HAUTE] + FENTES

# R4 au coin arriere-bas, PAS R20 : ce coin est le pivot du basculement
# arriere. Un conge de rayon r touche le sol en D - r ; le R20 d'origine
# reculait le pivot a 440 et coutait 4,4 N sur le pire cas (audit du 28-07,
# defaut trouve par Gabriel). R4 = juste casser l'arete.
PROFIL = [((0.0,   0.0),    25.0),
          ((DEPTH, 0.0),     4.0),
          ((DEPTH, HEIGHT), 20.0),
          ((TOP_X, HEIGHT), 30.0)]

SIDES = {'L': dict(out=0.0,   inn=TH,          sgn=1.0),
         'R': dict(out=W_TOT, inn=W_TOT - TH,  sgn=-1.0)}

PY0, PY1 = TH - DADO_D, W_TOT - TH + DADO_D          # 12 .. 448
RY0, RY1 = TH, W_TOT - TH                            # 18 .. 442

# Un script appelant peut injecter d'autres niveaux :
#   exec(source, {"OVERRIDE": {"tops": {...}, "configs": {...}, "config": "A"}})
# tops = {} vide pour une planche -> elle n'a plus de rainure ni de percage.
_ov = globals().get("OVERRIDE") or {}
for _code, _tops in _ov.get("tops", {}).items():
    PIECES[_code]['tops'] = list(_tops)
CONFIGS = _ov.get("configs", CONFIGS)
CONFIG = _ov.get("config", CONFIG)
# Le dessin du flanc est la seule chose qu'on veut pouvoir balayer sans
# toucher au plan : etudes/etude_flanc_ouvertures.py injecte ses variantes ici.
OUVERTURES = _ov.get("ouvertures", OUVERTURES)

# --- variante a l'etude : dos ferme au-dessus du plateau -------------------
# Le vide entre le plateau et le bas de P07 fait 318 a 438 mm. Il est declare
# conforme parce qu'il DEPASSE 230 (la tete passe, donc pas de coincement) —
# c'est la meme cote qui le rend traversable a reculons. Aujourd'hui seul le
# comptoir le ferme, c'est-a-dire une hypothese d'usage.
# Voir etudes/etude_dos_ferme.py. Non retenu tant que Gabriel n'a pas tranche.
if _ov.get("dos_ferme"):
    # P07 est absorbee : le panneau va du plateau LE PLUS BAS (320) au meme
    # sommet 868. Meme emprise en x que P07 (430..448) — a 442..460 la lamure
    # O12 du boulon n'aurait laisse que 5 mm de bois jusqu'au chant arriere.
    RAILS.pop('P07')
    # z0 = 375 et NON 320 (= le plateau le plus bas), qui etait le reflexe.
    # A 320 le panneau creait un vide de 180 mm entre lui et le haut de P09
    # (140) : une ouverture entierement bornee, en pleine zone 89-230. On
    # aurait ferme un danger en en ouvrant un autre.
    # A 375 : P09 -> panneau = 235 mm (> 230, la tete passe librement) et
    # plateau -> panneau = 55 mm en config C (< 89), zero en B et A ou le
    # plateau est plus haut que 375. Le panneau est en prime 55 mm plus court.
    RAILS['P10'] = dict(x0=DEPTH - 30.0, x1=DEPTH - 12.0, z0=375.0, z1=868.0,
                        bx=DEPTH - 21.0, bz=[430.0, 820.0], face='min',
                        label="P10_Dos_amovible")
    # le plateau doit s'arreter devant le panneau, sinon ils se traversent.
    # 245 de profondeur au lieu de 275 : c'est le prix, et la decision 13 de
    # la V0.3 s'etait battue pour ces 30 mm.
    PIECES['P03']['x1'] = DEPTH - 30.0
    # Il reste BOULONNE, pas en rainure : c'est ce qui le rend amovible, et
    # c'est ce qui permet d'engager le plateau par l'arriere avant de le
    # poser. Un panneau en rainure bloquerait le plateau pour de bon.


# =====================================================================
# 2. CONTROLES AVANT USINAGE
# =====================================================================
dados = [{"nom": "%s@%.0f" % (c, t), "z0": t - DADO_H, "z1": t,
          "x0": rainure_x(p)[0], "x1": rainure_x(p)[1]}
         for c, p in PIECES.items() for t in p['tops']]
print("--- collisions de rainures ---")
assert not K.check_dado_conflicts(dados), "rainures en conflit"

niv = sorted(t for p in PIECES.values() for t in p['tops'])
assert len(set(niv)) == len(niv), "deux planches partagent un niveau"
# L'ecart mini se mesure PAR COLONNE : les rainures de la colonne avant
# (marches, x -20..165) et celles de la colonne arriere (plateau, x 185..480)
# ne partagent aucun x, elles peuvent se croiser en hauteur sans se toucher.
# Mesurer l'ecart sur les 7 niveaux melanges donnait 40 mm (280 -> 320) et
# faisait croire a une regle violee.
for _sens in ('avant', 'arriere'):
    _c = sorted(t for p in PIECES.values() if p['sens'] == _sens
                for t in p['tops'])
    _e = [_c[i + 1] - _c[i] for i in range(len(_c) - 1)]
    print("--- colonne %-8s : %s   ecart mini %.0f mm ---"
          % (_sens, "/".join("%.0f" % t for t in _c), min(_e)))
    assert min(_e) >= 50.0, "rainures trop rapprochees dans la colonne " + _sens


# =====================================================================
# 3. COLLECTIONS ET MATIERES
# =====================================================================
for nom in ("V0-4", "V0-4_01_Panneaux", "V0-4_02_Planches",
            "V0-4_03_Traverses", "V0-4_04_Quincaillerie"):
    c = bpy.data.collections.get(nom)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)

racine = K.collection("V0-4")
c_pan = K.collection("V0-4_01_Panneaux", racine)
c_pla = K.collection("V0-4_02_Planches", racine)
c_tra = K.collection("V0-4_03_Traverses", racine)
c_hw = K.collection("V0-4_04_Quincaillerie", racine)

# PIEGE : emprunter le materiau a un objet de la V0.1 rendait le script
# dependant de la presence de l'ancienne tour dans la scene. Dans un fichier
# vierge il mourait sur une KeyError avant d'avoir pose la premiere piece.
MAT_PLY = (bpy.data.materials.get("Contreplaque_bouleau_BB") or
           K.mat("Contreplaque_bouleau_BB", (0.780, 0.640, 0.440), rough=0.55))
MAT_STEEL = (bpy.data.materials.get("Acier_noir") or
             K.mat("Acier_noir", (0.05, 0.05, 0.055), rough=0.35, metal=0.9))
# le tourillon est du massif tourne, pas du panneau : teinte plus claire
MAT_HETRE = (bpy.data.materials.get("Hetre_massif") or
             K.mat("Hetre_massif", (0.830, 0.705, 0.545), rough=0.42))


# =====================================================================
# 4. FLANCS
# =====================================================================
def profil_traverse(x0, x1, z0, z1, rayon):
    """Section de traverse a chant integralement arrondi.

    PIEGE : tente d'abord avec bmesh.ops.bevel sur les aretes longitudinales.
    Le bevel termine ses aretes en poussant les sommets de bout, et les
    traverses sortaient allongees de 10 mm en Y — le controle l'a vu. On
    construit donc la section arrondie et on l'extrude, comme les flancs.
    """
    return K.fillet_polygon([((x0, z0), rayon), ((x1, z0), rayon),
                             ((x1, z1), rayon), ((x0, z1), rayon)])


def ouverture(cut, x0, x1, z0, z1, r, y0, y1):
    r = min(r, (x1 - x0) / 2.0, (z1 - z0) / 2.0)
    cut.box(x0 + r, x1 - r, y0, y1, z0, z1)
    cut.box(x0, x1, y0, y1, z0 + r, z1 - r)
    for cx in (x0 + r, x1 - r):
        for cz in (z0 + r, z1 - r):
            cut.cyl((cx, (y0 + y1) / 2.0, cz), 'Y', r, y1 - y0, 24)


pts = K.fillet_polygon(PROFIL)
for cote, s in SIDES.items():
    nom = PFX + "P0%s_Panneau_%s" % (1 if cote == 'L' else 2,
                              "gauche" if cote == 'L' else "droit")
    y0, y1 = (s['out'], s['inn']) if cote == 'L' else (s['inn'], s['out'])
    ob = K.make_prism(nom, pts, y0, y1, c_pan, MAT_PLY, axis='Y')
    MAT.etiqueter_contreplaque(ob, 'Y', 'Z', epaisseur=TH)

    cut = K.Cutter()
    for code, p in PIECES.items():
        for top in p['tops']:
            # rainure debouchante du cote d'engagement, fond au bout de SA planche
            rx0, rx1 = rainure_x(p)
            cut.dado(s['inn'], DADO_D * s['sgn'], rx0, rx1,
                     top - DADO_H, top, normal='Y')
            cut.hole((p['bolt'], s['out'] + s['sgn'] * 9.0, top - 9.0), 'Y',
                     HOLE_D, 60.0, cbore=s['sgn'], cbore_dia=CBORE_D,
                     cbore_depth=CBORE_DP, from_face=s['out'])
    for r in RAILS.values():
        for bz in r['bz']:
            cut.hole((r['bx'], s['out'] + s['sgn'] * 9.0, bz), 'Y',
                     HOLE_D, 60.0, cbore=s['sgn'], cbore_dia=CBORE_D,
                     cbore_depth=CBORE_DP, from_face=s['out'])
        if r.get('ergot'):
            # trou borgne de goupille, 8 mm dans la face interne
            cut.cyl((r['bx'], s['inn'] - s['sgn'] * 4.0,
                     r['cz'] - ERGOT_OFF), 'Y', ERGOT_D / 2.0 + 0.1, 8.4)
    for o in OUVERTURES:
        ouverture(cut, *o, y0 - 5.0, y1 + 5.0)
    cut.apply(ob, "CUT_" + nom)
    K.add_bevel(ob)


# =====================================================================
# 5. PLANCHES REGLABLES (configuration montee)
# =====================================================================
for code in PIECES:
    p = PIECES[code]
    top = CONFIGS[CONFIG][code]
    if top is None:                      # piece retiree dans cette configuration
        continue
    z0, z1 = top - TH, top
    ob = K.make_box(PFX + "%s_config_%s" % (p['label'], CONFIG),
                    p['x0'], p['x1'], PY0, PY1, z0, z1, c_pla, MAT_PLY)
    MAT.etiqueter_contreplaque(ob, 'Z', 'Y', epaisseur=TH)

    cut = K.Cutter()
    # pas de rainures antiderapantes : au-dessus d'un comptoir de cuisine ce
    # sont des ramasse-miettes impossibles a nettoyer (retire le 28-07 a la
    # demande de Gabriel). L'adherence vient de la finition mate ; le marche
    # vend des plateaux lisses. Gain : 1,9 min machine par tour.
    for y_edge, sgn in ((PY0, 1.0), (PY1, -1.0)):
        yc = y_edge + sgn * DOWEL_OFF
        cut.cyl((p['bolt'], yc, z0 - 1.0 + DOWEL_DP / 2.0 + 0.5), 'Z',
                DOWEL_D / 2.0, DOWEL_DP + 1.0)
        cut.cyl((p['bolt'], y_edge - sgn * 2.0 + sgn * 11.0, top - 9.0), 'Y',
                HOLE_D / 2.0, 22.0)
    cut.apply(ob, "CUT_" + code)
    K.add_bevel(ob)


# semelle de lest : acier plat 8 mm visse sous la marche FIXE (4 vis a bois).
# 2,26 kg — le seul terme de l'equation de basculement encore ouvert (patin et
# recul de P07 refuses).
# En V0.3 elle etait vissee sous la marche mobile et la suivait dans les trois
# configurations. Sous la marche fixe elle gagne deux choses : son centre passe
# de x = 110 a x = 77,5, donc plus loin du pivot arriere (458), et surtout
# l'utilisateur ne la manipule plus jamais — la marche a deplacer perd 2,26 kg.
# 28..128 : la plaque garde ses 100 x 360 x 8 (2,26 kg) sous une planche qui
# va de 25 a 130 — 3 mm de retrait au nez, 2 mm au fond.
_LEST = dict(x0=28.0, x1=128.0, y0=20.0, y1=380.0, ep=8.0)
if CONFIGS[CONFIG].get('P05F') is not None:
    _zt = CONFIGS[CONFIG]['P05F'] - TH
    _lest = K.make_box(PFX + "P11_Lest_acier",
                       _LEST['x0'], _LEST['x1'], _LEST['y0'], _LEST['y1'],
                       _zt - _LEST['ep'], _zt, c_hw, MAT_STEEL)
    # Le lest est de l'acier plat, pas un panneau : il garde sa propre casse
    # d'arete. R2 est une cote de menuiserie, elle ne s'applique pas ici.
    K.add_bevel(_lest, 0.5)


# =====================================================================
# 6. TRAVERSES FIXES
# =====================================================================
for code, r in RAILS.items():
    rond = r.get('forme') == 'rond'
    if rond:
        # tourillon plein, d'un flanc a l'autre, en butee sur les faces internes
        bm = bmesh.new()
        K.bm_cyl(bm, (r['bx'], (RY0 + RY1) / 2.0, r['cz']), 'Y',
                 r['dia'] / 2.0, RY1 - RY0, 64)
        ob = K.bm_to_object(bm, PFX + r['label'], c_tra, MAT_HETRE)
        MAT.etiqueter_hetre(ob, 'Y')
    else:
        ob = K.make_prism(PFX + r['label'],
                          profil_traverse(r['x0'], r['x1'], r['z0'], r['z1'],
                                          TH / 2.0 - 0.2),
                          RY0, RY1, c_tra, MAT_PLY, axis='Y')
        MAT.etiqueter_contreplaque(ob, 'X', 'Y', epaisseur=TH)

    cut = K.Cutter()
    x_face = r['x1'] if r['face'] == 'max' else r['x0']
    sgn_x = -1.0 if r['face'] == 'max' else 1.0
    for bz in r['bz']:
        for y_edge, sgn in ((RY0, 1.0), (RY1, -1.0)):
            yc = y_edge + sgn * DOWEL_OFF
            if rond:
                # sur un rond l'ecrou barillet se pose par le dessus, dans
                # l'axe : perce ailleurs il sortirait de la matiere.
                cut.cyl((r['bx'], yc, r['z1'] - 12.0), 'Z',
                        DOWEL_D / 2.0, 24.0)
                if r.get('ergot'):
                    cut.cyl((r['bx'], y_edge + sgn * 4.0,
                             r['cz'] - ERGOT_OFF), 'Y',
                            ERGOT_D / 2.0 + 0.1, 8.4)
            else:
                cut.cyl((x_face + sgn_x * (DOWEL_DP / 2.0 - 0.5), yc, bz), 'X',
                        DOWEL_D / 2.0, DOWEL_DP + 1.0)
            cut.cyl((r['bx'], y_edge - sgn * 2.0 + sgn * 11.0, bz), 'Y',
                    HOLE_D / 2.0, 22.0)
    cut.apply(ob, "CUT_" + code)
    # Un tourillon tourne n'a que ses deux bouts a casser; une traverse est un
    # panneau et suit le R2 commun.
    K.add_bevel(ob, 0.4) if rond else K.add_bevel(ob)


# =====================================================================
# 7. QUINCAILLERIE
# =====================================================================
bolt_me = K.bolt_mesh("MESH_Boulon_M6x35_V03", 6.0, 35.0, 10.5, 5.4, MAT_STEEL)
dowel_me = K.dowel_mesh("MESH_Ecrou_barillet_V03", 10.0, DOWEL_LEN, 3.4, MAT_STEEL)

n_bolt = n_dowel = n_pin = 0
for code in PIECES:
    p = PIECES[code]
    top = CONFIGS[CONFIG][code]
    if top is None:
        continue
    for cote, s in SIDES.items():
        K.place(bolt_me, "Boulon_%s_%s" % (code, cote),
                (p['bolt'], s['out'] + s['sgn'] * CBORE_DP, top - 9.0), c_hw,
                K.ROT_PLUS_Y if cote == 'L' else K.ROT_MINUS_Y)
        n_bolt += 1
    for y_edge, sgn in ((PY0, 1.0), (PY1, -1.0)):
        K.place(dowel_me, "Ecrou_%s_%.0f" % (code, y_edge),
                (p['bolt'], y_edge + sgn * DOWEL_OFF,
                 top - TH - 1.0 + DOWEL_DP / 2.0 + 0.5), c_hw)
        n_dowel += 1

for code, r in RAILS.items():
    x_face = r['x1'] if r['face'] == 'max' else r['x0']
    sgn_x = -1.0 if r['face'] == 'max' else 1.0
    for bz in r['bz']:
        for cote, s in SIDES.items():
            K.place(bolt_me, "Boulon_%s_%s_%.0f" % (code, cote, bz),
                    (r['bx'], s['out'] + s['sgn'] * CBORE_DP, bz), c_hw,
                    K.ROT_PLUS_Y if cote == 'L' else K.ROT_MINUS_Y)
            n_bolt += 1
        for y_edge, sgn in ((RY0, 1.0), (RY1, -1.0)):
            if r.get('forme') == 'rond':      # ecrou vertical, sur l'axe
                K.place(dowel_me, "Ecrou_%s_%.0f" % (code, y_edge),
                        (r['bx'], y_edge + sgn * DOWEL_OFF, bz), c_hw)
            else:
                K.place(dowel_me, "Ecrou_%s_%.0f_%.0f" % (code, bz, y_edge),
                        (x_face + sgn_x * (DOWEL_DP / 2.0 - 0.5),
                         y_edge + sgn * DOWEL_OFF, bz), c_hw, K.ROT_PLUS_X)
            n_dowel += 1
    if r.get('ergot'):
        for y_edge in (RY0, RY1):
            bm = bmesh.new()
            K.bm_cyl(bm, (r['bx'], y_edge, r['cz'] - ERGOT_OFF), 'Y',
                     ERGOT_D / 2.0, 16.0)
            K.bm_to_object(bm, PFX + "Goupille_%s_%.0f" % (code, y_edge),
                           c_hw, MAT_STEEL)
            n_pin += 1


# =====================================================================
# 8. CONTROLE METROLOGIQUE
# =====================================================================
tops = CONFIGS[CONFIG]
PX = (round(min(q[0] for q in pts), 2), round(max(q[0] for q in pts), 2))
attendu = {
    # le conge de 25 mm sur le coin aigu d'entree rentre le bord : l'emprise X
    # du flanc n'est pas (0, DEPTH) mais celle du profil reellement calcule
    PFX + "P01_Panneau_gauche": [PX, (0.0, TH), (0.0, HEIGHT)],
    PFX + "P02_Panneau_droit":  [PX, (W_TOT - TH, W_TOT), (0.0, HEIGHT)],
}
for code in PIECES:
    p = PIECES[code]
    if tops[code] is None:
        continue
    attendu[PFX + "%s_config_%s" % (p['label'], CONFIG)] = [
        (p['x0'], p['x1']), (PY0, PY1),
        (tops[code] - TH, tops[code])]
for code, r in RAILS.items():
    attendu[PFX + r['label']] = [(r['x0'], r['x1']), (RY0, RY1), (r['z0'], r['z1'])]
if CONFIGS[CONFIG].get('P05F') is not None:
    _zt = CONFIGS[CONFIG]['P05F'] - TH
    attendu[PFX + "P11_Lest_acier"] = [
        (_LEST['x0'], _LEST['x1']), (_LEST['y0'], _LEST['y1']),
        (_zt - _LEST['ep'], _zt)]

print("\n--- controle metrologique V0.4 (config %s) ---" % CONFIG)
ok = K.check(attendu, tol=0.35)     # tolerance = casse-arete 0.5/2 + marge

# les deux marches doivent etre RIGOUREUSEMENT la meme piece : c'est la
# promesse de la nomenclature (une reference, deux exemplaires). On le
# controle au lieu de l'affirmer.
_a, _b = PIECES['P05F'], PIECES['P05M']
_ecarts = [abs((_a['x1'] - _a['x0']) - (_b['x1'] - _b['x0'])),
           abs((_a['bolt'] - _a['x0']) - (_b['bolt'] - _b['x0']))]
print("--- marche fixe et marche mobile : profondeur %.1f / %.1f, "
      "boulon a %.1f / %.1f du nez  ->  %s ---"
      % (_a['x1'] - _a['x0'], _b['x1'] - _b['x0'],
         _a['bolt'] - _a['x0'], _b['bolt'] - _b['x0'],
         "MEME PIECE" if max(_ecarts) < 0.01 else "<<< DEUX REFERENCES"))
ok = ok and max(_ecarts) < 0.01

# masquer la V0.1 et la V0.3, decaler le decor de 85 mm cote comptoir
for nom in ("01_Panneaux", "02_Pieces_ajustables", "03_Traverses",
            "04_Quincaillerie", "Tour_Petit_Eveil", "Etude_flancs",
            "V0-3", "V0-3_01_Panneaux", "V0-3_02_Planches",
            "V0-3_03_Traverses", "V0-3_04_Quincaillerie"):
    c = bpy.data.collections.get(nom)
    if c:
        c.hide_render = True
        lc = bpy.context.view_layer.layer_collection.children.get(nom)
        if lc:
            lc.hide_viewport = True

dec = bpy.data.collections.get("Decor")
if dec and abs(dec.objects[0].location.x + 85.0) > 1.0:
    for o in dec.objects:
        o.location.x -= 85.0

# masse — par matiere : la V0.3 comptait tout a 680, ce qui surestimait le
# tourillon de hetre. Avec un seul tourillon restant l'ecart est mince, mais
# autant mesurer ce qu'on annonce.
RHO = {"Contreplaque_bouleau_BB": 680e-9, "Hetre_massif": 710e-9,
       "Acier_noir": 7850e-9}
par_mat = {}
for c in (c_pan, c_pla, c_tra):
    for o in c.objects:
        m = o.data.materials[0].name if o.data.materials else "?"
        bm = bmesh.new(); bm.from_mesh(o.data)
        par_mat[m] = par_mat.get(m, 0.0) + abs(bm.calc_volume(signed=True))
        bm.free()
bois = sum(v * RHO.get(m, 680e-9) for m, v in par_mat.items())
print("\nbois : %.1f kg   (V0.3 : 9,2 kg — V0.1 : 15,2 kg)" % bois)
print("       %s" % "  ".join("%s %.2f kg" % (m.split("_")[0], v * RHO.get(m, 680e-9))
                              for m, v in sorted(par_mat.items())))
print("total avec lest : %.1f kg   (V0.3 : 11,8 kg)" % (bois + 2.26))
print("quincaillerie : %d boulons M6, %d ecrous barillets, "
      "%d goupilles O4, 1 lest acier 2,26 kg" % (n_bolt, n_dowel, n_pin))
print("controle :", "OK" if ok else "ECHEC")
