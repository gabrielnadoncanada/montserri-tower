# -*- coding: utf-8 -*-
"""
Rendu des deux configurations de la V0.3, cote a cote, avec le decor minimal.
Reconstruit la tour dans chaque configuration entre les deux prises.
"""
import sys, bpy, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

BUILD = r"D:\laragon\www\montsorri-tower\build_tower_V0-3.py"
OUT = r"D:\laragon\www\montsorri-tower\etude"
os.makedirs(OUT, exist_ok=True)

scn = bpy.context.scene
scn.render.engine = 'CYCLES'
scn.cycles.samples = 160
scn.cycles.use_denoising = True
cp = bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type = 'OPTIX'
for d in cp.get_devices_for_type('OPTIX'):
    d.use = 'CPU' not in d.name.upper()
scn.cycles.device = 'GPU'
scn.render.use_compositing = False
scn.render.film_transparent = False
scn.view_settings.view_transform = 'Standard'
scn.view_settings.look = 'None'
scn.view_settings.exposure = 0.0
K.world_hdri(strength=1.0, rotation_z=-35.0)
scn.render.resolution_x = scn.render.resolution_y = 1400

cam_d = bpy.data.cameras.new("CAM_V03")
cam_d.lens = 50.0
cam_d.clip_start, cam_d.clip_end = 10.0, 30000.0     # scene en mm
cam = bpy.data.objects.new("CAM_V03", cam_d)
scn.collection.objects.link(cam)
scn.camera = cam


def cadrer(objs, direction, fill=0.86):
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])
    centre = (mn + mx) / 2.0
    rayon = (mx - mn).length / 2.0
    d = K.frame_distance(rayon, cam_d.lens, fill=fill)
    v = Vector(direction).normalized()
    K.aim_camera(cam, centre + v * d, centre)


for cfg in ("A", "B", "C"):
    src = open(BUILD, encoding="utf-8").read().replace(
        "CONFIG = 'A'", "CONFIG = '%s'" % cfg, 1)
    g = {"__name__": "__main__"}
    exec(compile(src, BUILD, "exec"), g)

    objs = [o for n in ("V0-3_01_Panneaux", "V0-3_02_Planches",
                        "V0-3_03_Traverses", "V0-3_04_Quincaillerie")
            for o in bpy.data.collections[n].objects]
    cadrer(objs, (-0.72, -0.72, 0.34))
    scn.render.filepath = os.path.join(OUT, "V0-3_%s.png" % cfg.lower())
    bpy.ops.render.render(write_still=True)
    print("rendu %s -> %s" % (cfg, scn.render.filepath))

bpy.data.objects.remove(cam, do_unlink=True)
print("termine")
