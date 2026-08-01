# -*- coding: utf-8 -*-
"""
Les quatre modes du lit, cote a cote dans une meme scene.

Construit le lit quatre fois — une par configuration — et decale chaque
exemplaire en X. Sert a voir d'un coup d'oeil ce que le reglage apporte, et
a quoi ressemble le lit une fois converti.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\comparatif_lit.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, bpy, importlib
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import module_lit
importlib.reload(module_lit)
M = module_lit

BUILD = r"D:\laragon\www\montsorri-tower\build_lit.py"
SRC = open(BUILD, encoding="utf-8").read()

# (config du sommier, converti en lit bambin, etiquette)
MODES = [
    ("HAUT",  False, "1_sommier_haut_550_nouveau_ne"),
    ("MOYEN", False, "2_sommier_moyen_375_il_s_assoit"),
    ("BAS",   False, "3_sommier_bas_200_il_se_met_debout"),
    ("BAS",   True,  "4_converti_en_lit_bambin"),
]
PAS = M.HORS_L + 420.0          # un lit + une allee, dans la longueur

# --- on repart d'une scene propre ------------------------------------------
for c in list(bpy.data.collections):
    if c.name.startswith(("COMPARO", "LIT")):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)


def racine_comparo():
    """build_lit.py nettoie toutes les collections dont le nom commence par
    COMPARO — c'est voulu, ca evite qu'un comparatif pollue un rendu de
    production. Mais du coup la racine meurt entre deux constructions et la
    reference Python devient un StructRNA invalide. On la reprend a chaque
    tour plutot que de la garder dans une variable."""
    c = bpy.data.collections.get("COMPARO")
    if c is None:
        return K.collection("COMPARO")
    if c.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(c)
    return c


racine = racine_comparo()
MAT_MATELAS = (bpy.data.materials.get("Matelas_comparatif") or
               K.mat("Matelas_comparatif", (0.30, 0.55, 0.72), rough=0.85))
# Le Workbench lit diffuse_color, PAS la couleur du BSDF que pose K.mat :
# sans cette ligne le matelas sort gris comme le bois.
MAT_MATELAS.diffuse_color = (0.24, 0.52, 0.72, 1.0)

# En rendu OpenGL avec view_context=False, Blender n'utilise PAS le shading du
# viewport mais celui de la scene. Sans cette ligne tout sort en gris uniforme
# et le matelas se confond avec le bois — j'ai cru un moment qu'il manquait.
bpy.context.scene.display.shading.type = 'SOLID'
bpy.context.scene.display.shading.color_type = 'MATERIAL'
bpy.context.scene.display.shading.light = 'STUDIO'

for i, (cfg, bambin, label) in enumerate(MODES):
    src = SRC.replace("CONFIG = 'BAS'", "CONFIG = '%s'" % cfg, 1)
    src = src.replace("BAMBIN = False", "BAMBIN = %s" % bambin, 1)
    exec(compile(src, BUILD, "exec"), {"__name__": "__main__",
                                       "__file__": BUILD})
    # On sort les objets des collections LIT_* : la construction suivante les
    # vide et les supprime, ceux qu'on a delies y echappent.
    dest = K.collection("COMPARO_" + label, racine_comparo())
    for o in [ob for ob in bpy.data.objects if ob.name.startswith("LIT_")]:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        dest.objects.link(o)
        o.name = "M%d_%s" % (i + 1, o.name)
        o.location.x += i * PAS
    # Le matelas, sans lequel le reglage ne se voit pas : c'est sa face
    # superieure qui monte et descend, pas le sommier qu'on ne voit jamais.
    z = M.SUPPORTS[cfg]
    mx = (M.HORS_L - M.MATELAS_L) / 2.0 + i * PAS
    my = (M.HORS_P - M.MATELAS_P) / 2.0
    K.make_box("M%d_Matelas" % (i + 1), mx, mx + M.MATELAS_L,
               my, my + M.MATELAS_P, z, z + M.EP_MATELAS, dest, MAT_MATELAS)

# --- camera : les quatre de face, la ou le reglage se lit -------------------
LARGE = 3 * PAS + M.HORS_L
cx = LARGE / 2.0
cam = bpy.data.objects.get("CAM_comparatif")
if cam is None:
    cam = bpy.data.objects.new("CAM_comparatif",
                               bpy.data.cameras.new("CAM_comparatif"))
    bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
# le clipping par defaut (0,1-100) laisse un cadre VIDE a cette distance
cam.data.clip_start, cam.data.clip_end = 1.0, 100000.0
cam.data.lens = 45.0
recul = (LARGE + 900.0) * cam.data.lens / 36.0


def cadrer(hauteur, cible_z, recul_f=1.0):
    """Replace la camera : de face pour comparer les barrieres, en plongee
    pour comparer les hauteurs de couchage. Plus on plonge, plus il faut
    reculer, sinon la rangee sort du cadre par les bords."""
    K.aim_camera(cam, (cx, M.HORS_P / 2.0 - recul * recul_f, hauteur),
                 (cx, M.HORS_P / 2.0, cible_z))


cadrer(1900.0, 380.0)

# La rangee fait pres de 7 m de large : c'est la scene la plus exposee au
# clipping de tout le projet. On regle les DIX espaces de travail, pas le seul
# onglet affiche — sinon le modele disparait des qu'on change d'onglet ou
# qu'on dezoome pour voir les quatre d'un coup.
print("clipping regle sur %d vues 3D" % K.regler_vues_mm())
for a in getattr(bpy.context.screen, "areas", []):
    if a.type == 'VIEW_3D':
        for sp in a.spaces:
            if sp.type == 'VIEW_3D':
                sp.shading.type = 'SOLID'
                sp.shading.color_type = 'MATERIAL'
                sp.region_3d.view_perspective = 'CAMERA'

print("\n=== les quatre modes, de gauche a droite ===")
for i, (cfg, bambin, label) in enumerate(MODES):
    z = M.SUPPORTS[cfg]
    if bambin:
        print("  %d. converti : barriere a %.0f, soit %.0f mm au-dessus du "
              "couchage" % (i + 1, M.JOINT_Z, M.JOINT_Z - z - M.EP_MATELAS))
    else:
        print("  %d. sommier %-5s a %3.0f : cote de %3.0f au-dessus du "
              "support, %3.0f au-dessus du matelas"
              % (i + 1, cfg, z, M.HAUTEUR - z, M.HAUTEUR - z - M.EP_MATELAS))
print("emprise totale : %.0f x %.0f mm" % (LARGE, M.HORS_P))
