# -*- coding: utf-8 -*-
"""
Deux vues du tourillon de prehension : l'ensemble depuis l'entree, puis un
gros plan sur la liaison au flanc.
"""
import sys, bpy, os
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

OUT = r"D:\laragon\www\montsorri-tower\etude"
os.makedirs(OUT, exist_ok=True)
scn = bpy.context.scene

VISIBLES = {"V0-3", "V0-3_01_Panneaux", "V0-3_02_Planches",
            "V0-3_03_Traverses", "V0-3_04_Quincaillerie"}
for c in bpy.data.collections:
    c.hide_render = c.name not in VISIBLES

objs = [o for n in VISIBLES if n != "V0-3"
        for o in bpy.data.collections[n].objects]

cam_d = bpy.data.cameras.new("CAM_tour")
# PIEGE connu : en scene millimetrique la camera arrive avec clip_end = 100.
cam_d.clip_start, cam_d.clip_end = 10.0, 30000.0
cam = bpy.data.objects.new("CAM_tour", cam_d)
scn.collection.objects.link(cam)
prev = (scn.camera, scn.render.engine, scn.render.resolution_x,
        scn.render.resolution_y, scn.render.filepath)
scn.camera = cam
scn.render.engine = 'CYCLES'
scn.cycles.samples = 150
scn.view_settings.view_transform = 'Standard'
scn.view_settings.exposure = 0.0
K.world_hdri(strength=1.0, rotation_z=-35.0)

# PIEGE : dans un fichier reconstruit de zero il n'y a aucun HDRI en banque et
# world_hdri sort en disant "rien a faire". Le rendu part alors presque noir.
# On monte un eclairage de secours des que le monde n'a pas de texture.
w = scn.world or bpy.data.worlds.new("World")
scn.world = w
w.use_nodes = True
if not any(n.type == 'TEX_ENVIRONMENT' for n in w.node_tree.nodes):
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.62, 0.64, 0.68, 1.0)
    bg.inputs[1].default_value = 1.6
    for nom, loc, rot, taille, force in (
            ("KEY", (-1600.0, -1500.0, 2100.0), (0.72, 0.0, -0.85), 2400.0, 9e6),
            ("FILL", (1900.0, -1200.0, 1300.0), (1.15, 0.0, 1.05), 2600.0, 2.4e6)):
        if bpy.data.objects.get(nom):
            continue
        ld = bpy.data.lights.new(nom, 'AREA')
        ld.shape, ld.size, ld.energy = 'SQUARE', taille, force
        lo = bpy.data.objects.new(nom, ld)
        lo.location, lo.rotation_euler = loc, rot
        scn.collection.objects.link(lo)


def profil(centre, champ, fichier, res=(1300, 1500)):
    """Vue orthographique de cote : en perspective l'arriere est ecrase et
    les hauteurs ne se comparent pas."""
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = champ
    scn.render.resolution_x, scn.render.resolution_y = res
    K.aim_camera(cam, Vector((centre[0], centre[1] - 6000.0, centre[2])),
                 Vector(centre))
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    cam_d.type = 'PERSP'
    print("%-22s -> %s" % (fichier, scn.render.filepath))


def prise(centre, direction, champ, fichier, lens=55.0, res=(1500, 1500)):
    cam_d.type = 'PERSP'
    cam_d.lens = lens
    scn.render.resolution_x, scn.render.resolution_y = res
    d = champ * lens / 36.0
    K.aim_camera(cam, Vector(centre) + Vector(direction).normalized() * d,
                 Vector(centre))
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    print("%-22s -> %s" % (fichier, scn.render.filepath))


mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
for o in objs:
    for b in o.bound_box:
        w = o.matrix_world @ Vector(b)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
centre = (mn + mx) / 2.0

# vue d'ensemble depuis l'entree (X negatif), legerement en contre-plongee
prise(centre, (-0.80, -0.55, 0.24), (mx.z - mn.z) * 1.12, "tourillon_ensemble.png")

# gros plan sur le bout gauche du tourillon
prise((210.0, 55.0, 854.0), (-0.62, -0.72, 0.31), 240.0,
      "tourillon_detail.png", lens=85.0, res=(1400, 1100))

# le chant de P07, vu depuis le comptoir : demi-rond au lieu de l'arete
prise((379.0, 130.0, 800.0), (0.70, -0.62, 0.35), 300.0,
      "chant_p07.png", lens=85.0, res=(1400, 1100))

# profil : le tourillon et P07 partagent la cote 888
profil((centre.x, centre.y, centre.z), (mx.z - mn.z) * 1.10,
       "profil_haut.png", res=(1100, 1500))

for c in bpy.data.collections:
    c.hide_render = False
(scn.camera, scn.render.engine, scn.render.resolution_x,
 scn.render.resolution_y, scn.render.filepath) = prev
bpy.data.objects.remove(cam, do_unlink=True)
