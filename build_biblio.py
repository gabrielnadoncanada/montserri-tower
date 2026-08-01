# -*- coding: utf-8 -*-
"""
Bibliotheque a presentation frontale — generateur parametrique.

Toutes les cotes viennent de module_biblio.py. Le script se controle lui-meme
a la fin : conflits de rainure, puis controle metrologique.

Repere : X = profondeur, Y = largeur, Z = hauteur. 1 unite = 1 mm.

Une tablette INCLINEE ne se controle pas comme une tablette droite : sa boite
englobante est plus haute que son epaisseur, et c'est normal. Le controle
metrologique porte donc sur l'emprise attendue de la piece inclinee, calculee
ici, et non sur une epaisseur de 18 mm qu'aucune tablette penchee ne respecte.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\build_biblio.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import math
import sys, bpy
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import materials_kit as MAT
import module_biblio as M

PFX = "BB_"
TH = M.EPAISSEUR
PROF, LARG, H = M.PROF_HORS, M.LARG_HORS, M.HAUTEUR
RP = M.RAINURE_PROF
ANG = math.radians(M.ANGLE_DEG)

for c in list(bpy.data.collections):
    if c.name.startswith("BB"):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and not o.users_collection:
        bpy.data.objects.remove(o, do_unlink=True)

racine = K.collection("BB")
c_flanc = K.collection("BB_01_Flancs", racine)
c_niv = K.collection("BB_02_Niveaux", racine)
c_hw = K.collection("BB_03_Quincaillerie", racine)

MAT_PLY = (bpy.data.materials.get("Contreplaque_bouleau_BB") or
           K.mat("Contreplaque_bouleau_BB", (0.780, 0.640, 0.440), rough=0.55))
MAT_STEEL = (bpy.data.materials.get("Acier_noir") or
             K.mat("Acier_noir", (0.05, 0.05, 0.055), rough=0.35, metal=0.9))

# =====================================================================
# 1. FLANCS — l'arche de pied fait partie du profil
# =====================================================================
_a0 = (PROF - M.ARCHE_L) / 2.0
_a1 = _a0 + M.ARCHE_L
PROFIL = [
    ((0.0, 0.0), 10.0),
    ((_a0, 0.0), 20.0),
    ((_a0, M.ARCHE_H), 22.0),
    ((_a1, M.ARCHE_H), 22.0),
    ((_a1, 0.0), 20.0),
    ((PROF, 0.0), 10.0),
    ((PROF, H), M.R_COIN),
    ((0.0, H), M.R_COIN),
]
pts = K.fillet_polygon(PROFIL)

for i, y0 in enumerate((0.0, LARG - TH)):
    nom = PFX + "P0%d_Flanc_%s" % (i + 1, "gauche" if i == 0 else "droit")
    ob = K.make_prism(nom, pts, y0, y0 + TH, c_flanc, MAT_PLY, axis='Y')
    MAT.etiqueter_contreplaque(ob, 'Y', 'Z', epaisseur=TH)
    cut = K.Cutter()
    face = y0 + TH if i == 0 else y0
    prof = RP if i == 0 else -RP
    # PAS de rainure sous les tablettes, et c'est une decision de FABRICATION.
    # Une rainure inclinee a 12 degres ne s'usine pas sur une defonceuse 3
    # axes : il faudrait un montage incline par niveau, soit trois montages
    # pour gagner un appui dont la charge ne justifie pas le cout. Douze kilos
    # de livres repartis sur six boulons M6, c'est 20 N par boulon — deux
    # ordres de grandeur sous leur limite. La tablette est donc BOULONNEE, et
    # le dosseret vertical, lui, est loge dans sa rainure droite.
    # rainure du dos, sur toute la hauteur : c'est lui qui triangule le meuble
    cut.dado(face, prof, PROF - TH - 0.2, PROF + 1.0, 40.0, H + 1.0)
    cut.apply(ob, "CUT_flanc_%d" % i)
    K.add_bevel(ob, 0.8)

# =====================================================================
# 2. NIVEAUX — tablette inclinee, dosseret, rebord
# =====================================================================
Y0 = TH - RP
Y1 = LARG - TH + RP
emprises = {}

for n, z in enumerate(M.NIVEAUX):
    # Tablette : dessinee a plat dans le plan XZ puis inclinee autour de son
    # bord AVANT. Incliner autour du centre ferait plonger le bord avant sous
    # le rebord et le livre se coincerait dessous.
    dz = M.TABLETTE_P * math.tan(ANG)
    PROFIL_TAB = [
        ((0.0, z), 0.0),
        ((M.TABLETTE_P, z - dz), 0.0),
        ((M.TABLETTE_P, z - dz - TH), 0.0),
        ((0.0, z - TH), 0.0),
    ]
    ob = K.make_prism(PFX + "P%02d_Tablette_%d" % (10 + n, n + 1),
                      [p[0] for p in PROFIL_TAB], Y0, Y1,
                      c_niv, MAT_PLY, axis='Y')
    MAT.etiqueter_contreplaque(ob, 'Z', 'Y', epaisseur=TH)
    K.add_bevel(ob, 0.8)
    emprises[ob.name] = [(0.0, M.TABLETTE_P), (Y0, Y1),
                         (z - dz - TH, z)]

    # Rebord avant : retient le livre quand un enfant tire dessus.
    ob = K.make_box(PFX + "P%02d_Rebord_%d" % (30 + n, n + 1),
                    0.0, TH, Y0, Y1, z - TH, z - TH + M.REBORD_H,
                    c_niv, MAT_PLY)
    MAT.etiqueter_contreplaque(ob, 'X', 'Y', epaisseur=TH)
    K.add_bevel(ob, 0.8)

# Dos plein : ferme les casiers, recoit l'appui des livres, et triangule les
# deux flancs — il remplace a lui seul les trois dosserets et la traverse.
ob = K.make_box(PFX + "P40_Dos", PROF - TH, PROF, Y0, Y1,
                40.0, H, c_niv, MAT_PLY)
MAT.etiqueter_contreplaque(ob, 'X', 'Y', epaisseur=TH)
K.add_bevel(ob, 0.8)

# =====================================================================
# 3. QUINCAILLERIE
# =====================================================================
bolt = K.bolt_mesh("MESH_Boulon_bb", M.BOULON_DIA, 35.0, 10.5, 5.4, MAT_STEEL)
n_bolt = 0
for y in (TH / 2.0, LARG - TH / 2.0):
    rot = K.ROT_PLUS_Y if y < LARG / 2 else K.ROT_MINUS_Y
    cibles = []
    for z in M.NIVEAUX:
        dz = M.TABLETTE_P * math.tan(ANG)
        cibles.append((35.0, z - TH / 2.0 - 35.0 * math.tan(ANG)))
        cibles.append((M.TABLETTE_P - 35.0,
                       z - TH / 2.0 - (M.TABLETTE_P - 35.0) * math.tan(ANG)))
        cibles.append((PROF - TH / 2.0, z - dz + 40.0))
    cibles.append((PROF - TH / 2.0, 90.0))
    for x, z in cibles:
        K.place(bolt, "Boulon_%02d" % n_bolt, (x, y, z), c_hw, rot)
        n_bolt += 1

for _a in getattr(bpy.context.screen, "areas", []):
    if _a.type == 'VIEW_3D':
        for _sp in _a.spaces:
            if _sp.type == 'VIEW_3D':
                _sp.clip_start, _sp.clip_end = 1.0, 100000.0
                _sp.shading.type = 'SOLID'
for _cam in bpy.data.cameras:
    _cam.clip_start, _cam.clip_end = 1.0, 100000.0

# =====================================================================
# 4. CONTROLES
# =====================================================================
print("\n--- bibliotheque frontale %s ---" % M.VERSION)
print("boulons places : %d (attendu %d)" % (n_bolt, M.NB_BOULONS))

attendu = {
    PFX + "P01_Flanc_gauche": [(0.0, PROF), (0.0, TH), (0.0, H)],
    PFX + "P02_Flanc_droit": [(0.0, PROF), (LARG - TH, LARG), (0.0, H)],
    PFX + "P40_Dos": [(PROF - TH, PROF), (Y0, Y1), (40.0, H)],
}
attendu.update(emprises)
rapport = K.check(attendu)

masse = sum(p.surface() for p in M.PIECES) * 0.018 * 680.0
print("bois : %.1f kg" % masse)
print("quincaillerie : %d boulons M6 + %d ecrous barillets"
      % (M.NB_BOULONS, M.NB_BOULONS))
