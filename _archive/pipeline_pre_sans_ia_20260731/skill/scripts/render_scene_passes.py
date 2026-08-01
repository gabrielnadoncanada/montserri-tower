# -*- coding: utf-8 -*-
"""
Deux passes de rendu avec LA MEME camera :

  scene.png    decor 3D + produit, fond opaque  -> image de base envoyee au modele
  produit.png  produit seul, fond transparent   -> sert de MASQUE et de source
                                                   de recomposition finale

Comme les deux passes partagent la camera et la resolution, la recomposition
est alignee au pixel sans aucun calcul de position. C'est ce qui rend la
methode fiable : le modele peint l'enfant et l'ambiance, puis on repose le
produit exact par-dessus, au meme endroit, sans raccord a chercher.

  "D:\\Blender 5.1\\blender.exe" -b tour.blend -P render_scene_passes.py -- \
      --out D:\\...\\scene3d --size 1024 --samples 192
"""
import bpy, sys, os, time

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d=None):
    return argv[argv.index("--" + n) + 1] if "--" + n in argv else d

out_dir = arg("out", os.path.join(os.path.dirname(bpy.data.filepath), "scene3d"))
size = int(arg("size", 1024))
samples = int(arg("samples", 192))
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

MASQUER = ("Sol", "Marquage_A_L", "Marquage_B_L", "Marquage_C_L",
           "Marquage_A_R", "Marquage_B_R", "Marquage_C_R")
for n in MASQUER:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_render = True

DECOR = [o for o in bpy.data.objects if o.name.startswith("Set_")]

# --- passe 1 : la scene complete
scn.render.film_transparent = False
scn.render.filepath = os.path.join(out_dir, "scene.png")
t = time.time()
bpy.ops.render.render(write_still=True)
print("[passes] scene   %.1f s -> %s" % (time.time() - t, scn.render.filepath))

# --- passe 2 : le produit seul, meme camera
# is_holdout et non hide_render : le decor devient transparent dans l'image
# mais continue d'occulter et de renvoyer de la lumiere. Le produit garde donc
# EXACTEMENT l'eclairage qu'il a dans la scene complete — sinon, isole, il
# ressort plus sombre et le recollage se voit.
for o in DECOR:
    o.is_holdout = True
scn.render.film_transparent = True
scn.render.filepath = os.path.join(out_dir, "produit.png")
t = time.time()
bpy.ops.render.render(write_still=True)
print("[passes] produit %.1f s -> %s" % (time.time() - t, scn.render.filepath))

for o in DECOR:
    o.is_holdout = False
