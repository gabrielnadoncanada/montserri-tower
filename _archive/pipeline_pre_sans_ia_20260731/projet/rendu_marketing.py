# -*- coding: utf-8 -*-
"""
Pack images marketing V0.3, en deux familles :

  1. REFERENCES pour la generation IA (recette validee du 26-07) : beige miel
     UNI sur toutes les pieces, HDRI brown_photostudio_02 a 1.0 / -35, aucune
     ombre portee, 8 angles ecartes, fond aplati sur #F7F4EE.
  2. RENDUS DIRECTS (macros de features + trio de configurations) : la, et la
     seulement, le contreplaque procedural avec chants lamelles — ces images
     ne passent pas par le modele d'image, le moirage n'est pas un risque.
"""
import sys, bpy, os
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

ROOT = r"D:\laragon\www\montsorri-tower"
REFS = os.path.join(ROOT, "references_3d_v03")
OUT = os.path.join(ROOT, "marketing")
os.makedirs(OUT, exist_ok=True)
scn = bpy.context.scene

# --------------------------------------------------------------- eclairage
for nom in ("KEY", "FILL"):
    ob = bpy.data.objects.get(nom)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)
if not any(i.name.lower().endswith('.hdr') for i in bpy.data.images):
    bpy.data.images.load(os.path.join(ROOT, "brown_photostudio_02_4k.hdr"))
# le monde a ete construit sans HDRI : repartir d'un node tree vierge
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

cam_d = bpy.data.cameras.new("CAM_mkt")
cam_d.clip_start, cam_d.clip_end = 10.0, 40000.0
cam = bpy.data.objects.new("CAM_mkt", cam_d)
scn.collection.objects.link(cam)
scn.camera = cam

BUILD = os.path.join(ROOT, "build_tower_V0-3.py")


def rebuild(cfg):
    src = open(BUILD, encoding="utf-8").read().replace(
        "CONFIG = 'A'", "CONFIG = '%s'" % cfg, 1)
    exec(compile(src, BUILD, "exec"), {"__name__": "__main__"})


def pieces_bois():
    return [o for o in bpy.data.objects if o.type == 'MESH'
            and o.name.startswith("V03_") and "Lest" not in o.name]


def set_mat(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


# ================================================================ 1. REFS
NEUTRE = (bpy.data.materials.get("Contreplaque_reference") or
          K.mat("Contreplaque_reference", (0.85, 0.73, 0.53), rough=0.48))
for o in pieces_bois():
    set_mat(o, NEUTRE)

paths = K.render_references(REFS, size=1024, samples=140, fill=0.92)
for p in paths.values():
    K.flatten_on_color(p, color=(0.968, 0.957, 0.933))
print("references : %d vues aplaties sur #F7F4EE" % len(paths))


# ====================================================== 2. RENDUS DIRECTS
def mats_marketing():
    """Contreplaque procedural par axe d'epaisseur, hetre chaud, acier noir."""
    ply = {}
    for axis in "XYZ":
        ply[axis] = K.plywood_material("Ply_mkt_" + axis, thickness_axis=axis)
    hetre = K.mat("Hetre_mkt", (0.87, 0.72, 0.52), rough=0.40)
    for o in pieces_bois():
        n = o.name
        if "Tourillon" in n:
            set_mat(o, hetre)
        elif "Panneau" in n:
            set_mat(o, ply['Y'])
        elif "Traverse" in n:
            set_mat(o, ply['X'])
        else:                                   # plateau, marche
            set_mat(o, ply['Z'])


def prise(centre, direction, champ, fichier, lens=60.0, res=(1400, 1400),
          transparent=True, samples=140):
    scn.cycles.samples = samples
    scn.render.film_transparent = transparent
    cam_d.type = 'PERSP'
    cam_d.lens = lens
    scn.render.resolution_x, scn.render.resolution_y = res
    d = champ * lens / 36.0
    K.aim_camera(cam, Vector(centre) + Vector(direction).normalized() * d,
                 Vector(centre))
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    K.flatten_on_color(scn.render.filepath, color=(0.968, 0.957, 0.933))
    print("  %-28s ok" % fichier)


# --- trio de configurations : meme camera, trois hauteurs
for cfg in ("C", "B", "A"):
    rebuild(cfg)
    mats_marketing()
    objs = pieces_bois()
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for b in o.bound_box:
            wv = o.matrix_world @ Vector(b)
            for i in range(3):
                mn[i] = min(mn[i], wv[i]); mx[i] = max(mx[i], wv[i])
    centre = (mn + mx) / 2.0
    prise(centre, (-0.80, -0.55, 0.26), (mx.z - mn.z) * 1.30,
          "config_%s.png" % cfg, lens=55.0, res=(1300, 1300))

# la scene reste en config A pour les macros
prise((210.0, 90.0, 850.0), (-0.55, -0.80, 0.28), 230.0,
      "macro_poignee_ronde.png", lens=85.0, res=(1400, 1100))
prise((439.0, 110.0, 845.0), (0.72, -0.58, 0.32), 240.0,
      "macro_dossier_chant.png", lens=85.0, res=(1400, 1100))
prise((200.0, 30.0, 425.0), (-0.60, -0.75, 0.22), 260.0,
      "macro_rainure_plateau.png", lens=85.0, res=(1400, 1100))
prise((79.0, 70.0, 95.0), (-0.70, -0.65, 0.25), 240.0,
      "macro_cale_pied.png", lens=85.0, res=(1400, 1100))
prise((300.0, 200.0, 448.0), (-0.50, -0.72, 0.40), 430.0,
      "macro_plateau_lisse.png", lens=70.0, res=(1400, 1100))
prise((110.0, 130.0, 225.0), (-0.72, -0.62, -0.20), 270.0,
      "macro_lest_cache.png", lens=85.0, res=(1400, 1100))

bpy.ops.wm.save_as_mainfile(
    filepath=os.path.join(ROOT, "petit_eveil_tour_V0-3_marketing.blend"))
print("TERMINE — refs + %d rendus directs, blend marketing sauvegarde" % 9)
