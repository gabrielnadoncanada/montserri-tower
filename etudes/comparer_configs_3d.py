# -*- coding: utf-8 -*-
"""
Monte les TROIS configurations cote a cote dans la scene, dans la collection
"Comparaison_configs", puis en fait deux rendus :
  - une vue trois-quarts, les trois tours alignees
  - une coupe : flanc gauche masque, camera ortho de cote, pour comparer les
    hauteurs de niveau comme sur un plan cote

Le script relance le build une fois par configuration et deplace les pieces
produites, car build_tower_V0-3.py ne monte qu'une configuration a la fois.
"""
import sys, bpy, os
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

BUILD = r"D:\laragon\www\montsorri-tower\build_tower_V0-3.py"
OUT = r"D:\laragon\www\montsorri-tower\etude"
# Decalage en LARGEUR (Y). Decale en profondeur, les trois tours se masquent
# l'une l'autre des qu'on regarde depuis l'entree — or c'est le seul angle d'ou
# les marches se voient.
PAS_Y = 780.0                      # largeur d'une tour : 460
SOURCES = ("V0-3_01_Panneaux", "V0-3_02_Planches",
           "V0-3_03_Traverses", "V0-3_04_Quincaillerie")

for n in ("Comparaison_configs", "Cmp_A", "Cmp_B", "Cmp_C"):
    c = bpy.data.collections.get(n)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
racine = K.collection("Comparaison_configs")

for i, cfg in enumerate(("A", "B", "C")):
    src = open(BUILD, encoding="utf-8").read().replace(
        "CONFIG = 'A'", "CONFIG = '%s'" % cfg, 1)
    g = {"__name__": "__main__"}
    exec(compile(src, BUILD, "exec"), g)

    dest = K.collection("Cmp_" + cfg, racine)
    for nom in SOURCES:
        coll = bpy.data.collections[nom]
        for o in list(coll.objects):
            coll.objects.unlink(o)
            dest.objects.link(o)
            o.name = "%s|%s" % (cfg, o.name)
            o.location.y += i * PAS_Y

# PIEGE : matrix_world reste en cache tant que le depsgraph n'a pas tourne. Sans
# ce update, la derniere tour deplacee est encore lue a son ancienne position et
# le cadrage la laisse hors champ.
bpy.context.view_layer.update()

objs = [o for c in racine.children for o in c.objects]
print("montees : %d pieces sur %d configurations" % (len(objs), len(racine.children)))

# ------------------------------------------------------------------ rendus
scn = bpy.context.scene
for c in bpy.data.collections:
    c.hide_render = c.name not in {"Comparaison_configs", "Cmp_A", "Cmp_B", "Cmp_C"}
sol = bpy.data.objects.get("Set_sol")

mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for j in range(3):
            mn[j] = min(mn[j], w[j]); mx[j] = max(mx[j], w[j])
centre, rayon = (mn + mx) / 2.0, (mx - mn).length / 2.0
HEIGHT_TOT = mx.z - mn.z

cam_d = bpy.data.cameras.new("CAM_cmp")
cam_d.lens = 60.0
cam_d.clip_start, cam_d.clip_end = 10.0, 40000.0
cam = bpy.data.objects.new("CAM_cmp", cam_d)
scn.collection.objects.link(cam)

prev = (scn.camera, scn.render.engine, scn.render.resolution_x,
        scn.render.resolution_y, scn.render.filepath)
scn.camera = cam
scn.render.engine = 'CYCLES'
scn.cycles.samples = 140
K.world_hdri(strength=1.0, rotation_z=-35.0)
scn.view_settings.view_transform = 'Standard'
scn.view_settings.exposure = 0.0

# PIEGE : frame_distance cadre une SPHERE englobante ; sur trois tours alignees
# elle est enorme et le cadrage part n'importe ou. On impose le champ voulu.
cam_d.lens = 55.0
scn.render.resolution_x, scn.render.resolution_y = 2400, 1300
champ_h = (mx.y - mn.y) * 1.14
d = champ_h * cam_d.lens / 36.0
K.aim_camera(cam, centre + Vector((-0.93, -0.20, 0.26)).normalized() * d, centre)
scn.render.filepath = os.path.join(OUT, "configs_3d.png")
bpy.ops.render.render(write_still=True)
print("rendu 3/4 -> %s  (champ %.0f mm, distance %.0f mm)" % (scn.render.filepath, champ_h, d))

# vue de face pure, pour lire les hauteurs sans perspective
cam_d.type = 'ORTHO'
cam_d.ortho_scale = champ_h
K.aim_camera(cam, Vector((mn.x - 6000.0, centre.y, centre.z)),
             Vector((0.0, centre.y, centre.z)))
scn.render.resolution_y = int(2400 * (HEIGHT_TOT * 1.16) / champ_h)
scn.render.filepath = os.path.join(OUT, "configs_face.png")
bpy.ops.render.render(write_still=True)
print("rendu face -> %s  (%d x %d)"
      % (scn.render.filepath, scn.render.resolution_x, scn.render.resolution_y))

for o in objs:
    o.hide_render = False
for c in bpy.data.collections:
    c.hide_render = False
(scn.camera, scn.render.engine, scn.render.resolution_x,
 scn.render.resolution_y, scn.render.filepath) = prev
bpy.data.objects.remove(cam, do_unlink=True)
