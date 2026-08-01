# -*- coding: utf-8 -*-
"""
Rend N angles du produit DANS le decor 3D, en deux passes chacun :

  <angle>_scene.png     decor + produit, fond opaque      -> base pour le modele
  <angle>_produit.png   produit seul, fond transparent    -> masque, meme camera

Toutes les vues partagent la meme scene, donc le meme comptoir, le meme sol et
le meme eclairage : c'est ce qui rend la serie coherente. Si on demandait 5
mises en situation a un modele d'image sans decor 3D, on obtiendrait 5 cuisines
differentes.

  "D:\\Blender 5.1\\blender.exe" -b tour.blend -P render_set_angles.py -- \
      --out D:\\...\\situation --size 1024 --samples 192
"""
import bpy, sys, os, time

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d=None):
    return argv[argv.index("--" + n) + 1] if "--" + n in argv else d

sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

out_dir = arg("out", os.path.join(os.path.dirname(bpy.data.filepath), "situation"))
size = int(arg("size", 1024))
samples = int(arg("samples", 192))
only = arg("shot")
os.makedirs(out_dir, exist_ok=True)

scn = bpy.context.scene
scn.render.engine = 'CYCLES'
scn.cycles.samples = samples
scn.cycles.use_denoising = True
cp = bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type = 'OPTIX'
for d in cp.get_devices_for_type('OPTIX'):
    d.use = 'CPU' not in d.name.upper()
scn.cycles.device = 'GPU'
scn.render.resolution_x = scn.render.resolution_y = size
scn.render.use_compositing = False

for n in ("Sol", "Marquage_A_L", "Marquage_B_L", "Marquage_C_L",
          "Marquage_A_R", "Marquage_B_R", "Marquage_C_R"):
    o = bpy.data.objects.get(n)
    if o:
        o.hide_render = True

DECOR = [o for o in bpy.data.objects if o.name.startswith("Set_")]
cam = scn.camera
shots = K.SHOTS_SET if not only else {only: K.SHOTS_SET[only]}

start = time.time()
for name, (loc, target, lens) in shots.items():
    K.aim_camera(cam, loc, target, lens)

    for o in DECOR:
        o.is_holdout = False
    scn.render.film_transparent = False
    scn.render.filepath = os.path.join(out_dir, name + "_scene.png")
    bpy.ops.render.render(write_still=True)

    # is_holdout : le decor disparait de l'image mais continue d'occulter et de
    # renvoyer la lumiere -> le produit garde l'eclairage exact de la scene.
    for o in DECOR:
        o.is_holdout = True
    scn.render.film_transparent = True
    scn.render.filepath = os.path.join(out_dir, name + "_produit.png")
    bpy.ops.render.render(write_still=True)

    print("[angles] %s" % name)

for o in DECOR:
    o.is_holdout = False
print("[angles] %d vue(s) en %.1f s -> %s" % (len(shots), time.time() - start, out_dir))
