# -*- coding: utf-8 -*-
"""
EXEMPLE DE REFERENCE — Tour d'apprentissage "Petit Eveil" V0.1
Montre le squelette complet : parametres -> pieces -> usinage -> quincaillerie
-> controle metrologique -> rendu. Ecrit avec cnc_kit.

Repere : X = profondeur, Y = largeur (0 = face ext. panneau gauche), Z = hauteur.
"""
import sys, importlib, math
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K
importlib.reload(K)
import bpy
from mathutils import Matrix

# =====================================================================
# 1. PARAMETRES
# =====================================================================
TH, W_IN = 18.0, 424.0
W_TOT    = W_IN + 2 * TH            # 460
DEPTH, HEIGHT, TOP_X = 560.0, 900.0, 185.0
DADO_D, DADO_H = 6.0, TH + 0.4      # profondeur 6, hauteur 18.4
HOLE_D, CBORE_D, CBORE_DP = 6.5, 12.0, 2.0
DOWEL_D, DOWEL_DP, DOWEL_OFF, DOWEL_LEN = 10.2, 13.0, 15.0, 12.0
CONFIG = 'A'

CONFIGS = {'A': {'P05': 165.0, 'P04': 315.0, 'P03': 465.0},
           'B': {'P05': 130.0, 'P04': 255.0, 'P03': 385.0},
           'C': {'P05':  95.0, 'P04': 200.0, 'P03': 305.0}}

PIECES = {'P05': dict(x0= 40.0, x1=190.0, bolts=[ 75.0, 155.0], nom="P05_Marche_inferieure"),
          'P04': dict(x0=130.0, x1=305.0, bolts=[170.0, 265.0], nom="P04_Marche_superieure"),
          'P03': dict(x0=200.0, x1=545.0, bolts=[250.0, 495.0], nom="P03_Plateforme_debout")}

RAILS = {'P06': dict(x0=165.0, x1=183.0, z0=710.0, z1=780.0, bx=174.0, bz=[730.0, 760.0],
                     face='max', nom="P06_Barre_securite"),
         'P07': dict(x0=530.0, x1=548.0, z0=795.0, z1=885.0, bx=539.0, bz=[820.0, 860.0],
                     face='min', nom="P07_Traverse_sup_comptoir"),
         'P08': dict(x0= 70.0, x1= 88.0, z0= 30.0, z1=120.0, bx= 79.0, bz=[ 55.0,  95.0],
                     face='max', nom="P08_Traverse_inf_entree"),
         'P09': dict(x0=520.0, x1=538.0, z0= 30.0, z1=120.0, bx=529.0, bz=[ 55.0,  95.0],
                     face='min', nom="P09_Traverse_inf_comptoir")}

PROFIL = [((0.0, 0.0), 25.0), ((DEPTH, 0.0), 20.0),
          ((DEPTH, HEIGHT), 20.0), ((TOP_X, HEIGHT), 30.0)]

# gauche : ext. y=0, int. y=18 | droit : ext. y=460, int. y=442
COTES = {'L': dict(ext=0.0, inn=TH, sgn=1.0),
         'R': dict(ext=W_TOT, inn=W_TOT - TH, sgn=-1.0)}

# =====================================================================
# 2. SCENE
# =====================================================================
K.setup_scene_mm()
root   = K.collection("Tour_Petit_Eveil")
c_pan  = K.collection("01_Panneaux", root)
c_adj  = K.collection("02_Pieces_ajustables", root)
c_rail = K.collection("03_Traverses", root)
c_hw   = K.collection("04_Quincaillerie", root)
PLY, STEEL, TPE = K.mat(*K.MAT_PLY), K.mat(*K.MAT_STEEL), K.mat(*K.MAT_TPE)

# --- controle de conception AVANT de modeliser
print("Collisions de rainures :")
K.check_dado_conflicts([
    dict(nom="%s-%s" % (p, c), z0=t - DADO_H, z1=t, x0=-20.0, x1=PIECES[p]['x1'])
    for c, tops in CONFIGS.items() for p, t in tops.items()])

# =====================================================================
# 3. PANNEAUX
# =====================================================================
profil = K.fillet_polygon(PROFIL)
for cote, code in (('L', "P01_Panneau_gauche"), ('R', "P02_Panneau_droit")):
    s = COTES[cote]
    ob = K.make_prism(code, profil, min(s['ext'], s['inn']), max(s['ext'], s['inn']),
                      c_pan, PLY)
    cut = K.Cutter()
    for tops in CONFIGS.values():                        # 9 rainures debouchantes
        for p, top in tops.items():
            cut.dado(s['inn'], DADO_D * s['sgn'], -20.0, PIECES[p]['x1'],
                     top - DADO_H, top, normal='Y')
    for tops in CONFIGS.values():                        # percages + lamures
        for p, top in tops.items():
            for bx in PIECES[p]['bolts']:
                cut.hole((bx, s['ext'] + s['sgn'] * 9.0, top - 9.0), 'Y', HOLE_D,
                         cbore=s['sgn'], cbore_dia=CBORE_D, cbore_depth=CBORE_DP,
                         from_face=s['ext'])
    for r in RAILS.values():
        for bz in r['bz']:
            cut.hole((r['bx'], s['ext'] + s['sgn'] * 9.0, bz), 'Y', HOLE_D,
                     cbore=s['sgn'], cbore_dia=CBORE_D, cbore_depth=CBORE_DP,
                     from_face=s['ext'])
    cut.apply(ob, "CUT_" + code)
    K.add_bevel(ob)

# =====================================================================
# 4. PIECES AJUSTABLES
# =====================================================================
py0, py1 = TH - DADO_D, W_TOT - TH + DADO_D              # 12 .. 448
for code in ('P03', 'P04', 'P05'):
    p, top = PIECES[code], CONFIGS[CONFIG][code]
    z0 = top - TH
    ob = K.make_box("%s_config_%s" % (p['nom'], CONFIG), p['x0'], p['x1'],
                    py0, py1, z0, top, c_adj, PLY)
    cut = K.Cutter()
    cut.grip_grooves(p['x0'], p['x1'], py0, py1, top)
    for bx in p['bolts']:
        for y_edge, sgn in ((py0, 1.0), (py1, -1.0)):
            cut.pocket((bx, y_edge + sgn * DOWEL_OFF, 0.0), 'Z', DOWEL_D, DOWEL_DP,
                       from_face=z0, direction=1)
            cut.cyl((bx, y_edge + sgn * 9.0, top - 9.0), 'Y', HOLE_D / 2.0, 22.0)
    cut.apply(ob, "CUT_" + code)
    K.add_bevel(ob, 0.5)

# =====================================================================
# 5. TRAVERSES
# =====================================================================
ry0, ry1 = TH, W_TOT - TH
for code in ('P06', 'P07', 'P08', 'P09'):
    r = RAILS[code]
    ob = K.make_box(r['nom'], r['x0'], r['x1'], ry0, ry1, r['z0'], r['z1'], c_rail, PLY)
    xf = r['x1'] if r['face'] == 'max' else r['x0']
    dirx = -1 if r['face'] == 'max' else 1
    cut = K.Cutter()
    for bz in r['bz']:
        for y_edge, sgn in ((ry0, 1.0), (ry1, -1.0)):
            cut.pocket((0.0, y_edge + sgn * DOWEL_OFF, bz), 'X', DOWEL_D, DOWEL_DP,
                       from_face=xf, direction=dirx)
            cut.cyl((r['bx'], y_edge + sgn * 9.0, bz), 'Y', HOLE_D / 2.0, 22.0)
    cut.apply(ob, "CUT_" + code)
    K.add_bevel(ob, 0.5)

# =====================================================================
# 6. QUINCAILLERIE
# =====================================================================
bolt  = K.bolt_mesh("MESH_Boulon_M6x35", 6.0, 35.0, material=STEEL)
dowel = K.dowel_mesh("MESH_Ecrou_M6", DOWEL_D - 0.2, DOWEL_LEN, material=STEEL)
n = 0
for code in ('P03', 'P04', 'P05'):
    p, top = PIECES[code], CONFIGS[CONFIG][code]
    for bx in p['bolts']:
        for cote in ('L', 'R'):
            s = COTES[cote]
            K.place(bolt, "Boulon_%s_%s_%d" % (code, cote, bx),
                    (bx, s['ext'] + s['sgn'] * CBORE_DP, top - 9.0), c_hw,
                    K.ROT_PLUS_Y if cote == 'L' else K.ROT_MINUS_Y); n += 1
        for y_edge, sgn in ((py0, 1.0), (py1, -1.0)):
            K.place(dowel, "Ecrou_%s_%d" % (code, bx),
                    (bx, y_edge + sgn * DOWEL_OFF, top - TH + DOWEL_LEN / 2.0), c_hw)
for code in ('P06', 'P07', 'P08', 'P09'):
    r = RAILS[code]
    xf = r['x1'] if r['face'] == 'max' else r['x0']
    dirx = -1 if r['face'] == 'max' else 1
    for bz in r['bz']:
        for cote in ('L', 'R'):
            s = COTES[cote]
            K.place(bolt, "Boulon_%s_%s_%d" % (code, cote, bz),
                    (r['bx'], s['ext'] + s['sgn'] * CBORE_DP, bz), c_hw,
                    K.ROT_PLUS_Y if cote == 'L' else K.ROT_MINUS_Y); n += 1
        for y_edge, sgn in ((ry0, 1.0), (ry1, -1.0)):
            K.place(dowel, "Ecrou_%s_%d" % (code, bz),
                    (xf + dirx * DOWEL_LEN / 2.0, y_edge + sgn * DOWEL_OFF, bz),
                    c_hw, K.ROT_PLUS_X)

pads = K.Cutter()
for x in (70.0, 500.0):
    for y in (TH / 2.0, W_TOT - TH / 2.0):
        pads.box(x - 30.0, x + 30.0, y - 8.0, y + 8.0, -4.0, 0.0)
K.bm_to_object(pads.bm, "Patins_TPE", c_hw, TPE)

# =====================================================================
# 7. CONTROLE METROLOGIQUE
# =====================================================================
att = {"P01_Panneau_gauche": [None, (0.0, 18.0), (0.0, 900.0)],
       "P02_Panneau_droit":  [None, (442.0, 460.0), (0.0, 900.0)]}
for code in ('P03', 'P04', 'P05'):
    p, top = PIECES[code], CONFIGS[CONFIG][code]
    att["%s_config_%s" % (p['nom'], CONFIG)] = [(p['x0'], p['x1']), (12.0, 448.0),
                                                (top - TH, top)]
for code in ('P06', 'P07', 'P08', 'P09'):
    r = RAILS[code]
    att[r['nom']] = [(r['x0'], r['x1']), (18.0, 442.0), (r['z0'], r['z1'])]
K.check(att)
print("boulons poses :", n)

# =====================================================================
# 8. PRESENTATION
# =====================================================================
K.studio(root, target=(280.0, 230.0, 430.0), floor=(-900.0, 1600.0, -900.0, 1400.0, -4.0))
