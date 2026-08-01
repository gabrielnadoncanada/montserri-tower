# -*- coding: utf-8 -*-
"""
Marchepied deux marches — generateur parametrique.

Toutes les cotes viennent de module_marchepied.py. Le script se controle
lui-meme a la fin : conflits de rainure, puis controle metrologique.

Repere : X = profondeur, Y = largeur, Z = hauteur. 1 unite = 1 mm.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\build_marchepied.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, bpy, bmesh
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import materials_kit as MAT
import module_marchepied as M

PFX = "MP_"
TH = M.EPAISSEUR
PROF, LARG, H = M.PROF, M.LARG_HORS, M.HAUTEUR
P_BAS, P_HAUT = M.PROF_BASSE, M.PROF_HAUTE
Z_BAS, Z_HAUT = M.MARCHE_BASSE, M.MARCHE_HAUTE
H_BAS = M.H_BAS

# --- nettoyage par PREFIXE, jamais par liste de noms figee -----------------
for c in list(bpy.data.collections):
    if c.name.startswith("MP"):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and not o.users_collection:
        bpy.data.objects.remove(o, do_unlink=True)

racine = K.collection("MP")
c_flanc = K.collection("MP_01_Flancs", racine)
c_marche = K.collection("MP_02_Marches", racine)
c_hw = K.collection("MP_03_Quincaillerie", racine)

MAT_PLY = (bpy.data.materials.get("Contreplaque_bouleau_BB") or
           K.mat("Contreplaque_bouleau_BB", (0.780, 0.640, 0.440), rough=0.55))
MAT_STEEL = (bpy.data.materials.get("Acier_noir") or
             K.mat("Acier_noir", (0.05, 0.05, 0.055), rough=0.35, metal=0.9))

# =====================================================================
# 1. FLANCS — profil en escalier, dans le plan XZ, extrude selon Y
# =====================================================================
# Les congés ne sont pas cosmetiques : un marchepied se prend a pleines mains
# et se cogne dans les tibias. R30 sur les angles sortants du haut, R8 en bas
# ou le pied frotte, R20 dans l'angle rentrant de la contremarche.
#
# L'ARCHE DE PIED FAIT PARTIE DU PROFIL. La decouper au booleen avec une boite
# et deux cylindres donne une forme batarde — deux disques poses sous le
# panneau au lieu d'une arche. C'est l'erreur deja payee sur les tetes du lit,
# et elle se reproduit a l'identique : un contour se dessine, il ne se
# soustrait pas.
_a0 = (PROF - M.ARCHE_L) / 2.0
_a1 = _a0 + M.ARCHE_L
PROFIL = [
    ((0.0, 0.0), 8.0),                  # pied avant
    ((_a0, 0.0), 20.0),                 # entree de l'arche
    ((_a0, M.ARCHE_H), 24.0),           # angle rentrant, congé large
    ((_a1, M.ARCHE_H), 24.0),
    ((_a1, 0.0), 20.0),
    ((PROF, 0.0), 8.0),                 # pied arriere
    ((PROF, H), 30.0),                  # arriere haut
    ((P_BAS, H), 30.0),                 # haut de la contremarche
    ((P_BAS, H_BAS), 20.0),             # angle rentrant de la contremarche
    ((0.0, H_BAS), 30.0),               # avant du rebord bas
]
pts = K.fillet_polygon(PROFIL)

for i, y0 in enumerate((0.0, LARG - TH)):
    nom = PFX + "P0%d_Flanc_%s" % (i + 1, "gauche" if i == 0 else "droit")
    ob = K.make_prism(nom, pts, y0, y0 + TH, c_flanc, MAT_PLY, axis='Y')
    MAT.etiqueter_contreplaque(ob, 'Y', 'Z', epaisseur=TH)
    cut = K.Cutter()

    # poignees : fentes a bouts arrondis, une par palier
    for px, pz in M.POIGNEES:
        r = M.POIGNEE_H / 2.0
        cut.box(px - M.POIGNEE_L / 2.0 + r, px + M.POIGNEE_L / 2.0 - r,
                y0 - 5.0, y0 + TH + 5.0, pz - r, pz + r)
        for cx in (px - M.POIGNEE_L / 2.0 + r, px + M.POIGNEE_L / 2.0 - r):
            cut.cyl((cx, y0 + TH / 2.0, pz), 'Y', r, TH + 10.0, 24)

    # Rainures des marches : la marche est LOGEE, elle ne pose pas sur un
    # tasseau. C'est la rainure qui reprend la charge en cisaillement, les
    # boulons ne font que retenir la marche dans son logement.
    # dado(face, depth, x0, x1, z0, z1) : `face` est la face usinee, et la
    # profondeur se creuse vers l'interieur de la piece.
    face = y0 + TH if i == 0 else y0
    prof = M.RAINURE_PROF if i == 0 else -M.RAINURE_PROF
    cut.dado(face, prof, -1.0, P_BAS + 1.0, Z_BAS - TH - 0.2, Z_BAS + 0.2)
    cut.dado(face, prof, P_BAS - 1.0, M.MARCHE_HAUTE_FIN + 1.0,
             Z_HAUT - TH - 0.2, Z_HAUT + 0.2)
    cut.apply(ob, "CUT_flanc_%d" % i)
    K.add_bevel(ob, 0.8)

# =====================================================================
# 2. MARCHES ET TRAVERSE
# =====================================================================
# les marches penetrent de RAINURE_PROF dans chaque flanc
Y0 = TH - M.RAINURE_PROF
Y1 = LARG - TH + M.RAINURE_PROF
ob = K.make_box(PFX + "P03_Marche_basse", 0.0, P_BAS, Y0, Y1,
                Z_BAS - TH, Z_BAS, c_marche, MAT_PLY)
MAT.etiqueter_contreplaque(ob, 'Z', 'Y', epaisseur=TH)
ob = K.make_box(PFX + "P04_Marche_haute", P_BAS, M.MARCHE_HAUTE_FIN, Y0, Y1,
                Z_HAUT - TH, Z_HAUT, c_marche, MAT_PLY)
MAT.etiqueter_contreplaque(ob, 'Z', 'Y', epaisseur=TH)
# traverse arriere : sans elle les deux flancs s'ecartent en bas et tout
# l'assemblage se met en parallelogramme sous une poussee laterale.
ob = K.make_box(PFX + "P05_Traverse_arriere", PROF - TH, PROF,
                TH, LARG - TH, 40.0, 130.0, c_marche, MAT_PLY)
MAT.etiqueter_contreplaque(ob, 'X', 'Y', epaisseur=TH)

# =====================================================================
# 3. QUINCAILLERIE
# =====================================================================
bolt = K.bolt_mesh("MESH_Boulon_mp", 6.0, 35.0, 11.0, 5.4, MAT_STEEL)
n_bolt = 0
for y in (TH / 2.0, LARG - TH / 2.0):
    rot = K.ROT_PLUS_Y if y < LARG / 2 else K.ROT_MINUS_Y
    for x, z in ((45.0, Z_BAS - 9.0), (P_BAS - 45.0, Z_BAS - 9.0),
                 (P_BAS + 45.0, Z_HAUT - 9.0), (PROF - 45.0, Z_HAUT - 9.0),
                 (PROF - 9.0, 60.0), (PROF - 9.0, 110.0)):
        K.place(bolt, "Boulon_%d" % n_bolt, (x, y, z), c_hw, rot)
        n_bolt += 1

# =====================================================================
# 4. VUE 3D — le piege de la scene millimetrique
# =====================================================================
for _a in getattr(bpy.context.screen, "areas", []):
    if _a.type == 'VIEW_3D':
        for _sp in _a.spaces:
            if _sp.type == 'VIEW_3D':
                _sp.clip_start, _sp.clip_end = 1.0, 100000.0
                _sp.shading.type = 'SOLID'
for _cam in bpy.data.cameras:
    _cam.clip_start, _cam.clip_end = 1.0, 100000.0

# =====================================================================
# 5. CONTROLES
# =====================================================================
print("\n--- marchepied deux marches ---")
print("  hors tout %.0f x %.0f x %.0f mm" % (PROF, LARG, H))
print("  marches a %.0f et %.0f, paliers de %.0f et %.0f de profondeur"
      % (Z_BAS, Z_HAUT, P_BAS, P_HAUT))
print("  rebord de %.0f au-dessus de chaque marche" % M.REBORD)

attendu = {
    PFX + "P01_Flanc_gauche": [(0.0, PROF), (0.0, TH), (0.0, H)],
    PFX + "P02_Flanc_droit": [(0.0, PROF), (LARG - TH, LARG), (0.0, H)],
    PFX + "P03_Marche_basse": [(0.0, P_BAS), (Y0, Y1), (Z_BAS - TH, Z_BAS)],
    PFX + "P04_Marche_haute": [(P_BAS, M.MARCHE_HAUTE_FIN), (Y0, Y1),
                               (Z_HAUT - TH, Z_HAUT)],
}
ok = K.check(attendu, tol=0.35)

masse = 0.0
for c in (c_flanc, c_marche):
    for o in c.objects:
        bm = bmesh.new(); bm.from_mesh(o.data)
        masse += abs(bm.calc_volume(signed=True)); bm.free()
print("\nbois : %.1f kg   pieces : %d   boulons : %d"
      % (masse * 680e-9, len(c_flanc.objects) + len(c_marche.objects), n_bolt))
print("controle :", "OK" if ok else "ECHEC")
