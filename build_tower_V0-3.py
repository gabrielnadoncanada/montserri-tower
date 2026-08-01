# -*- coding: utf-8 -*-
"""
Tour d'apprentissage "Petit Eveil" — V0.3

Reprend le plan V0.1 avec les corrections decidees :
  profondeur 560 -> 475 (plateau ramene de 345 a 260 mm)
  9 rainures -> 5, une par planche et par position, chacune s'arretant au fond
    de SA planche : aucune planche ne se retrouve au milieu d'une rainure
  3 configurations en conflit -> 2 configurations propres
  26 percages -> 13, un boulon par planche et par cote
  3 ouvertures, toutes hors de la plage de piegeage 89-230 mm

Repere : X = profondeur (0 = cote entree), Y = largeur, Z = hauteur. 1 u = 1 mm.
La V0.1 n'est pas detruite : ses collections sont seulement masquees.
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
# chaque fois. La marche haute a 300 sert aux configs A et B.
# (None reste gere : une piece peut etre retiree dans une configuration.)
# La marche monte AVEC le plateau : c'est le meme geste de reconfiguration, et
# c'est ce qui leve le plafond. Avec une marche fixe a 160 le plateau ne
# depassait pas 360 (montee de 200 maxi) ; en la faisant monter, il atteint 440.
CONFIGS = {'A': {'P05': 260.0, 'P03': 440.0},
           'B': {'P05': 210.0, 'P03': 380.0},
           'C': {'P05': 160.0, 'P03': 320.0}}

# PIEGE : la V0.1 reste dans le fichier. Sans prefixe, Blender renomme en .001
# et le controle metrologique mesure les pieces de la V0.1 sans rien signaler.
PFX = "V03_"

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
PIECES = {'P05': dict(x0=55.0,  x1=165.0, bolt=110.0, tops=[160.0, 210.0, 260.0],
                      sens='avant',   label="P05_Marche"),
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
         # en tourillon, pas en panneau : c'est cette piece-la qui liberait la
         # bande necessaire a la 3e tour. Cote entree, elle sert en plus de
         # cale-pied avant la premiere marche. P09 reste en panneau : il faut
         # garder une liaison rigide en bas.
         # ergot aussi sur le cale-pied : on marche dessus, une
         # rotation sous le pied est une glissade.
         'P08': dict(forme='rond', dia=TOUR_D, cz=90.0, ergot=True,
                     x0=79.0 - TOUR_D / 2.0, x1=79.0 + TOUR_D / 2.0,
                     z0=90.0 - TOUR_D / 2.0, z1=90.0 + TOUR_D / 2.0,
                     bx=79.0, bz=[90.0], face='max',
                     label="P08_Tourillon_cale_pied"),
         'P09': dict(x0=DEPTH - 40.0, x1=DEPTH - 22.0, z0=30.0, z1=140.0,
                     bx=DEPTH - 31.0, bz=[52.0, 118.0], face='min',
                     label="P09_Traverse_inf_comptoir")}

# ouvertures du flanc : (x0, x1, z0, z1, rayon)
# resserrees avec la profondeur : le flanc est passe de 475 a 425 de large.
# fentes avancees de 15 mm : a 310-370 le bord de la fente arrivait a 9 mm du
# boulon bas de P07, soit 3 mm de bois apres la lamure O12. Il aurait eclate
# au serrage. Voir etude_distances_bord.py.
OUVERTURES = [(130.0, 400.0,  52.0, 108.0, 28.0),   # poignee basse, 270 mm
              (240.0, 300.0, 500.0, 820.0, 30.0),   # fente, 60 mm
              (335.0, 395.0, 500.0, 820.0, 30.0)]   # fente, 60 mm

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
print("--- niveaux %s, ecart mini %.0f mm ---"
      % (" ".join("%.0f" % t for t in niv),
         min(niv[i + 1] - niv[i] for i in range(len(niv) - 1))))


# =====================================================================
# 3. COLLECTIONS ET MATIERES
# =====================================================================
for nom in ("V0-3", "V0-3_01_Panneaux", "V0-3_02_Planches",
            "V0-3_03_Traverses", "V0-3_04_Quincaillerie"):
    c = bpy.data.collections.get(nom)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)

racine = K.collection("V0-3")
c_pan = K.collection("V0-3_01_Panneaux", racine)
c_pla = K.collection("V0-3_02_Planches", racine)
c_tra = K.collection("V0-3_03_Traverses", racine)
c_hw = K.collection("V0-3_04_Quincaillerie", racine)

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
    K.add_bevel(ob, 0.5)


# semelle de lest : acier plat 8 mm visse sous la marche (4 vis a bois).
# 2,26 kg a x = 110 portent le pire cas de basculement de 26 a 34 N — le
# seul terme de l'equation encore ouvert (patin et recul de P07 refuses).
# Elle suit la marche dans les trois configurations, invisible sous le giron.
if CONFIGS[CONFIG].get('P05') is not None:
    _zt = CONFIGS[CONFIG]['P05'] - TH
    _lest = K.make_box(PFX + "P11_Lest_acier_config_%s" % CONFIG,
                       60.0, 160.0, 20.0, 380.0, _zt - 8.0, _zt,
                       c_hw, MAT_STEEL)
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
    K.add_bevel(ob, 0.4 if rond else 0.5)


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
if CONFIGS[CONFIG].get('P05') is not None:
    _zt = CONFIGS[CONFIG]['P05'] - TH
    attendu[PFX + "P11_Lest_acier_config_%s" % CONFIG] = [
        (60.0, 160.0), (20.0, 380.0), (_zt - 8.0, _zt)]

print("\n--- controle metrologique V0.3 (config %s) ---" % CONFIG)
ok = K.check(attendu, tol=0.35)     # tolerance = casse-arete 0.5/2 + marge

# masquer la V0.1, decaler le decor de 85 mm cote comptoir
for nom in ("01_Panneaux", "02_Pieces_ajustables", "03_Traverses",
            "04_Quincaillerie", "Tour_Petit_Eveil", "Etude_flancs"):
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

# masse
tot = 0.0
for c in (c_pan, c_pla, c_tra):
    for o in c.objects:
        bm = bmesh.new(); bm.from_mesh(o.data)
        tot += abs(bm.calc_volume(signed=True)); bm.free()
print("\nbois : %.1f kg   (V0.1 : 15.2 kg)" % (tot * 680e-9))
print("quincaillerie : %d boulons M6, %d ecrous barillets, "
      "%d goupilles O4, 1 lest acier 2,26 kg" % (n_bolt, n_dowel, n_pin))
print("controle :", "OK" if ok else "ECHEC")
