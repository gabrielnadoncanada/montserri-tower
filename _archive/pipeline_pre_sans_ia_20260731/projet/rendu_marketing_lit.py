# -*- coding: utf-8 -*-
"""
Pack images du lit d'enfant V0.4, meme recette que la tour (validee le 26-07) :

  1. REFERENCES pour la generation IA : beige miel UNI sur toutes les pieces,
     HDRI brown_photostudio_02 a 1.0 / -35, aucune ombre portee, angles
     ecartes, fond aplati sur #F7F4EE. Neutre en texture, juste en teinte —
     le modele d'image recopie tout ce qu'il voit.
  2. RENDUS DIRECTS : les trois hauteurs de sommier, le mode bambin, et les
     macros de features. Contreplaque procedural avec chants lamelles.
     Ces images passeront ensuite par le finisseur IA (material-pass), sinon
     les couleurs divergent d'une image a l'autre.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\rendu_marketing_lit.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, bpy, os
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import module_lit as M

ROOT = r"D:\laragon\www\montsorri-tower"
REFS = os.path.join(ROOT, "references_3d_lit")
OUT = os.path.join(ROOT, "marketing_lit")
for d in (REFS, OUT):
    os.makedirs(d, exist_ok=True)
scn = bpy.context.scene
BUILD = os.path.join(ROOT, "build_lit.py")

# --------------------------------------------------------------- eclairage
for nom in ("KEY", "FILL"):
    ob = bpy.data.objects.get(nom)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
if not any(i.name.lower().endswith('.hdr') for i in bpy.data.images):
    bpy.data.images.load(os.path.join(ROOT, "brown_photostudio_02_4k.hdr"))
# une scene repartie a vide n'a PAS de World : scn.world vaut None et tout
# l'eclairage tombe. Le script doit pouvoir tourner sur une scene neuve.
if scn.world is None:
    scn.world = bpy.data.worlds.new("World")
w = scn.world
w.use_nodes = True
for n in list(w.node_tree.nodes):
    w.node_tree.nodes.remove(n)
bg = w.node_tree.nodes.new('ShaderNodeBackground')
outn = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(bg.outputs['Background'], outn.inputs['Surface'])
K.world_hdri(strength=1.0, rotation_z=-35.0)

scn.render.engine = 'CYCLES'
scn.cycles.samples = 140
scn.cycles.use_denoising = True
try:
    cp = bpy.context.preferences.addons["cycles"].preferences
    cp.compute_device_type = 'OPTIX'
    for d in cp.get_devices_for_type('OPTIX'):
        d.use = 'CPU' not in d.name.upper()
    scn.cycles.device = 'GPU'
except Exception as e:
    print("GPU indisponible :", e)
scn.view_settings.view_transform = 'Standard'
scn.view_settings.look = 'None'
scn.view_settings.exposure = 0.0

cam_d = bpy.data.cameras.new("CAM_lit_mkt")
# un lit fait 1382 mm : le clipping par defaut vide le cadre sans rien dire
cam_d.clip_start, cam_d.clip_end = 10.0, 40000.0
cam = bpy.data.objects.new("CAM_lit_mkt", cam_d)
scn.collection.objects.link(cam)
scn.camera = cam


def rebuild(cfg="BAS", bambin=False):
    src = open(BUILD, encoding="utf-8").read()
    src = src.replace("CONFIG = 'BAS'", "CONFIG = '%s'" % cfg, 1)
    src = src.replace("BAMBIN = False", "BAMBIN = %s" % bambin, 1)
    exec(compile(src, BUILD, "exec"), {"__name__": "__main__",
                                       "__file__": BUILD})


def pieces_bois():
    return [o for o in bpy.data.objects if o.type == 'MESH'
            and o.name.startswith("LIT_P")]


def set_mat(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


CENTRE = (M.HORS_L / 2.0, M.HORS_P / 2.0, M.HAUTEUR / 2.0)
CHAMP = 1750.0          # le lit fait 1382 de long, on garde de l'air autour


def prise(direction, fichier, champ=CHAMP, centre=None, lens=70.0,
          res=(1400, 1400), samples=140):
    scn.cycles.samples = samples
    scn.render.film_transparent = True
    cam_d.type = 'PERSP'
    cam_d.lens = lens
    scn.render.resolution_x, scn.render.resolution_y = res
    c = Vector(centre or CENTRE)
    d = champ * lens / 36.0
    K.aim_camera(cam, c + Vector(direction).normalized() * d, c)
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    K.flatten_on_color(scn.render.filepath, color=(0.968, 0.957, 0.933))
    print("  %-34s ok" % fichier)


# ============================================================== 1. REFERENCES
rebuild("BAS", False)
NEUTRE = (bpy.data.materials.get("Contreplaque_reference") or
          K.mat("Contreplaque_reference", (0.85, 0.73, 0.53), rough=0.48))
for o in pieces_bois():
    set_mat(o, NEUTRE)

paths = K.render_references(REFS, size=1024, samples=140, fill=0.92)
for p in paths.values():
    K.flatten_on_color(p, color=(0.968, 0.957, 0.933))
print("references : %d vues aplaties sur #F7F4EE" % len(paths))


# ========================================================= 2. RENDUS DIRECTS
def mats_marketing():
    """Contreplaque procedural, oriente selon l'axe d'epaisseur de la piece."""
    ply = {a: K.plywood_material("Ply_lit_" + a, thickness_axis=a)
           for a in "XYZ"}
    for o in pieces_bois():
        n = o.name
        if "Tete" in n:
            set_mat(o, ply['X'])            # panneau dans le plan YZ
        elif "Barriere" in n or "Haut" in n:
            set_mat(o, ply['Y'])            # panneau dans le plan XZ
        else:                               # lattes, longerons
            set_mat(o, ply['Z'])


# --- les trois hauteurs, meme cadrage : c'est l'argument de vente
# PLONGEE FRANCHE, 42 degres. A 24 degres — l'angle produit habituel — le
# sommier est entierement masque par le cote long : les trois images sortaient
# rigoureusement identiques, et c'est justement la seule chose qu'elles
# doivent montrer. Le cote fait 880, le sommier haut 550 : il faut passer
# par-dessus le bord proche pour voir le fond.
for cfg, nom in (("HAUT", "config_haute"), ("MOYEN", "config_moyenne"),
                 ("BAS", "config_basse")):
    rebuild(cfg, False)
    mats_marketing()
    prise((1.2, -1.6, 1.8), "%s.png" % nom, champ=1850.0)

# --- le mode converti
rebuild("BAS", True)
mats_marketing()
prise((1.2, -2.0, 0.85), "mode_bambin.png")

# --- les vues produit, en configuration basse
rebuild("BAS", False)
mats_marketing()
prise((1.6, -2.0, 1.0), "produit_master.png")
prise((0.0, -2.0, 0.55), "produit_face.png")
prise((-1.6, -2.0, 1.0), "produit_trois-quarts-arriere.png")
prise((0.0, -0.35, 2.0), "produit_dessus.png")

# --- macros de features : de pres, la ou le detail se voit
MACROS = [
    ("macro_ceinture.png", (M.HORS_L / 2.0, 0.0, M.JOINT_Z),
     (0.55, -2.0, 0.30), 330.0),
    ("macro_percages_reglage.png", (0.0, M.HORS_P / 2.0, 400.0),
     (-2.0, -0.9, 0.45), 430.0),
    ("macro_barreaux.png", (M.HORS_L / 2.0, 0.0, 640.0),
     (0.5, -2.0, 0.22), 300.0),
    ("macro_cadre_sommier.png", (300.0, M.HORS_P / 2.0, 200.0),
     (0.9, -1.7, 0.55), 420.0),
    ("macro_arche_pied.png", (0.0, M.HORS_P / 2.0, 130.0),
     (-1.5, -1.6, 0.35), 460.0),
]
for fichier, centre, direction, champ in MACROS:
    prise(direction, fichier, champ=champ, centre=centre, lens=85.0)

print("\npack lit : %d fichiers dans %s" % (len(os.listdir(OUT)), OUT))
