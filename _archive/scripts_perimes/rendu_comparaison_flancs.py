# -*- coding: utf-8 -*-
"""
Rendu ortho des trois flancs de l'etude, sans interface, avec cotes.
Workbench : rapide et lisible, on veut un plan pas une photo.
"""
import bpy, os, sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")

etude = bpy.data.collections["Etude_flancs"]
objs = list(etude.objects)

xs = [v for o in objs for v in
      (o.matrix_world.translation.x + o.bound_box[0][0],)]
mn_x = min((o.matrix_world @ __import__("mathutils").Vector(c)).x
           for o in objs for c in o.bound_box)
mx_x = max((o.matrix_world @ __import__("mathutils").Vector(c)).x
           for o in objs for c in o.bound_box)
larg = (mx_x - mn_x) * 1.08

cam_d = bpy.data.cameras.new("CAM_etude")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = larg
# PIEGE : en scene millimetrique la camera arrive avec clip_end = 100, soit
# 10 cm. Placee a 4 m elle ne voit rien et le rendu sort uniformement vide.
cam_d.clip_start, cam_d.clip_end = 1.0, 20000.0
cam = bpy.data.objects.new("CAM_etude", cam_d)
etude.objects.link(cam)
cam.location = ((mn_x + mx_x) / 2.0, -4000.0, 450.0)
cam.rotation_euler = (1.5707963, 0.0, 0.0)

# Le masquage viewport ne vaut pas pour le rendu : la tour se superposerait
# aux flancs de l'etude en projection ortho. On l'exclut vraiment.
caches = {}
for c in bpy.data.collections:
    if c.name != "Etude_flancs":
        caches[c.name] = c.hide_render
        c.hide_render = True

scn = bpy.context.scene
prev = dict(cam=scn.camera, eng=scn.render.engine,
            rx=scn.render.resolution_x, ry=scn.render.resolution_y,
            path=scn.render.filepath, film=scn.render.film_transparent)
scn.camera = cam
scn.render.engine = 'BLENDER_WORKBENCH'
sh = scn.display.shading
sh.light, sh.color_type, sh.single_color = 'STUDIO', 'SINGLE', (0.80, 0.68, 0.49)
sh.show_cavity, sh.cavity_type = True, 'BOTH'
sh.show_shadows = False
scn.render.film_transparent = False
scn.world.color = (0.965, 0.953, 0.929) if scn.world else None
scn.render.resolution_x = 2400
scn.render.resolution_y = int(2400 * (900 * 1.30) / larg)
out = r"D:\laragon\www\montsorri-tower\etude\comparaison_flancs.png"
os.makedirs(os.path.dirname(out), exist_ok=True)
scn.render.filepath = out
bpy.ops.render.render(write_still=True)

for nom, v in caches.items():
    bpy.data.collections[nom].hide_render = v
scn.camera, scn.render.engine = prev['cam'], prev['eng']
scn.render.resolution_x, scn.render.resolution_y = prev['rx'], prev['ry']
scn.render.filepath, scn.render.film_transparent = prev['path'], prev['film']
print("rendu ->", out, os.path.getsize(out) // 1024, "Ko")
