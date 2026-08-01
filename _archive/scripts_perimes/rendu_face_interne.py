# -*- coding: utf-8 -*-
"""
Vue ortho de la FACE INTERIEURE du flanc gauche : c'est la seule ou les
rainures se voient. On regarde depuis +Y vers -Y.
"""
import bpy, os, sys
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

ob = bpy.data.objects["V03_P01_Panneau_gauche"]
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for c in ob.bound_box:
    w = ob.matrix_world @ Vector(c)
    for i in range(3):
        mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])

cam_d = bpy.data.cameras.new("CAM_int")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = (mx.z - mn.z) * 1.10
cam_d.clip_start, cam_d.clip_end = 1.0, 20000.0
cam = bpy.data.objects.new("CAM_int", cam_d)
bpy.context.scene.collection.objects.link(cam)
# PIEGE : poser rotation_euler a la main donne une chance sur deux de regarder
# du mauvais cote. aim_camera gere le sens et le roulis.
centre = Vector(((mn.x + mx.x) / 2.0, 0.0, (mn.z + mx.z) / 2.0))
K.aim_camera(cam, centre + Vector((0.0, 4000.0, 0.0)), centre)

scn = bpy.context.scene
prev = (scn.camera, scn.render.engine, scn.render.resolution_x,
        scn.render.resolution_y, scn.render.filepath)
scn.camera = cam
scn.render.engine = 'BLENDER_WORKBENCH'
sh = scn.display.shading
sh.light, sh.color_type, sh.single_color = 'STUDIO', 'SINGLE', (0.80, 0.68, 0.49)
sh.show_cavity, sh.cavity_type, sh.show_shadows = True, 'BOTH', False
scn.render.resolution_y = 2000
scn.render.resolution_x = int(2000 * (mx.x - mn.x) * 1.10 / ((mx.z - mn.z) * 1.10))

# PIEGE : hide_render sur une collection masque aussi ses enfants. Il faut donc
# laisser visible la collection parente "V0-3", sinon le panneau disparait.
VISIBLES = {"V0-3", "V0-3_01_Panneaux"}
caches = {}
for c in bpy.data.collections:
    caches[c.name] = c.hide_render
    c.hide_render = c.name not in VISIBLES
for o in bpy.data.collections["V0-3_01_Panneaux"].objects:
    o.hide_render = (o.name != "V03_P01_Panneau_gauche")

out = r"D:\laragon\www\montsorri-tower\etude\flanc_face_interne.png"
scn.render.filepath = out
bpy.ops.render.render(write_still=True)

for n, v in caches.items():
    bpy.data.collections[n].hide_render = v
for o in bpy.data.collections["V0-3_01_Panneaux"].objects:
    o.hide_render = False
(scn.camera, scn.render.engine, scn.render.resolution_x,
 scn.render.resolution_y, scn.render.filepath) = prev
bpy.data.objects.remove(cam, do_unlink=True)
print("rendu ->", out, os.path.getsize(out) // 1024, "Ko")
