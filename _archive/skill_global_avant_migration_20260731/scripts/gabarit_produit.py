# -*- coding: utf-8 -*-
"""
GABARIT — copier dans le dossier du projet et renommer.
Lancer depuis Blender :
    p = r"D:\\...\\mon_produit.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})

Repere : X = profondeur, Y = largeur, Z = hauteur. Unite = mm.
"""
import sys, importlib
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K
importlib.reload(K)
import bpy

PROJET = "MonProduit"
DOSSIER = r"D:\laragon\www\...\\"

# =====================================================================
# 1. PARAMETRES  — tout vient du plan, rien en dur plus bas
# =====================================================================
TH      = 18.0          # epaisseur panneau
W_IN    = 400.0         # largeur interieure libre
W_TOT   = W_IN + 2 * TH
DEPTH   = 500.0
HEIGHT  = 800.0
DADO_D  = 6.0           # profondeur de rainure
DADO_H  = TH + 0.4      # hauteur de rainure (jeu de 0,4)
HOLE_D, CBORE_D, CBORE_DP = 6.5, 12.0, 2.0

# Contour du panneau : [((x, z), rayon_de_coin), ...] en sens antihoraire
PROFIL = [((0.0, 0.0), 20.0), ((DEPTH, 0.0), 20.0),
          ((DEPTH, HEIGHT), 20.0), ((0.0, HEIGHT), 20.0)]

# Pieces horizontales : code -> emprise X, hauteur de surface, fixations
PIECES = {
    "P03": dict(nom="P03_Tablette", x0=100.0, x1=450.0, top=400.0, bolts=[150.0, 400.0]),
}

COTES = {'L': dict(ext=0.0, inn=TH, sgn=1.0),
         'R': dict(ext=W_TOT, inn=W_TOT - TH, sgn=-1.0)}

# =====================================================================
# 2. SCENE
# =====================================================================
K.setup_scene_mm()
root  = K.collection(PROJET)
c_pan = K.collection("01_Panneaux", root)
c_pie = K.collection("02_Pieces", root)
c_hw  = K.collection("03_Quincaillerie", root)
PLY, STEEL = K.mat(*K.MAT_PLY), K.mat(*K.MAT_STEEL)

# --- audit du plan AVANT de modeliser (voir references/checklist-plan.md)
K.check_dado_conflicts([dict(nom=c, z0=p['top'] - DADO_H, z1=p['top'],
                             x0=-20.0, x1=p['x1']) for c, p in PIECES.items()])

# =====================================================================
# 3. PANNEAUX LATERAUX
# =====================================================================
profil = K.fillet_polygon(PROFIL)
for cote, code in (('L', "P01_Panneau_gauche"), ('R', "P02_Panneau_droit")):
    s = COTES[cote]
    ob = K.make_prism(code, profil, min(s['ext'], s['inn']), max(s['ext'], s['inn']),
                      c_pan, PLY)
    cut = K.Cutter()
    for p in PIECES.values():
        # rainure debouchante vers l'avant (x0 tres negatif = ouverte)
        cut.dado(s['inn'], DADO_D * s['sgn'], -20.0, p['x1'],
                 p['top'] - DADO_H, p['top'], normal='Y')
        for bx in p['bolts']:
            cut.hole((bx, s['ext'] + s['sgn'] * TH / 2.0, p['top'] - TH / 2.0), 'Y',
                     HOLE_D, cbore=s['sgn'], cbore_dia=CBORE_D,
                     cbore_depth=CBORE_DP, from_face=s['ext'])
    cut.apply(ob, "CUT_" + code)
    K.add_bevel(ob)

# =====================================================================
# 4. PIECES HORIZONTALES
# =====================================================================
py0, py1 = TH - DADO_D, W_TOT - TH + DADO_D
for code, p in PIECES.items():
    ob = K.make_box(p['nom'], p['x0'], p['x1'], py0, py1,
                    p['top'] - TH, p['top'], c_pie, PLY)
    cut = K.Cutter()
    # cut.grip_grooves(p['x0'], p['x1'], py0, py1, p['top'])   # antiderapant
    for bx in p['bolts']:
        for y_edge, sgn in ((py0, 1.0), (py1, -1.0)):
            cut.pocket((bx, y_edge + sgn * 15.0, 0.0), 'Z', 10.2, 13.0,
                       from_face=p['top'] - TH, direction=1)
            cut.cyl((bx, y_edge + sgn * 9.0, p['top'] - TH / 2.0), 'Y', HOLE_D / 2.0, 22.0)
    cut.apply(ob, "CUT_" + code)
    K.add_bevel(ob, 0.5)

# =====================================================================
# 5. QUINCAILLERIE
# =====================================================================
bolt = K.bolt_mesh(material=STEEL)
for p in PIECES.values():
    for bx in p['bolts']:
        for cote in ('L', 'R'):
            s = COTES[cote]
            K.place(bolt, "Boulon_%s_%d" % (cote, bx),
                    (bx, s['ext'] + s['sgn'] * CBORE_DP, p['top'] - TH / 2.0), c_hw,
                    K.ROT_PLUS_Y if cote == 'L' else K.ROT_MINUS_Y)

# =====================================================================
# 6. CONTROLE  — obligatoire, un booleen rate est silencieux
# =====================================================================
att = {"P01_Panneau_gauche": [None, (0.0, TH), (0.0, HEIGHT)],
       "P02_Panneau_droit":  [None, (W_TOT - TH, W_TOT), (0.0, HEIGHT)]}
for p in PIECES.values():
    att[p['nom']] = [(p['x0'], p['x1']), (py0, py1), (p['top'] - TH, p['top'])]
K.check(att)

# =====================================================================
# 7. PRESENTATION
# =====================================================================
K.studio(root, target=(DEPTH / 2.0, W_TOT / 2.0, HEIGHT / 2.0),
         floor=(-900.0, 1600.0, -900.0, 1400.0, 0.0))
# K.render_views({"vue_01": ((-1450.0, -1350.0, 1150.0), (DEPTH/2, W_TOT/2, HEIGHT/2))},
#                DOSSIER + r"rendus")
# K.save_blend(DOSSIER + PROJET + ".blend")
