# -*- coding: utf-8 -*-
"""
Packshots : produit seul sur fond uni, avec ombre de contact reelle.

Le decor 3D est masque, SAUF le sol qui passe en capteur d'ombres : on garde
donc le contact au sol sans faire entrer le comptoir dans le cadre. Le fond uni
est pose apres coup par flatten_on_color (pas de compositeur : en Blender 5.x
un node group de compositing renvoie un aplat, cf. references/pieges-blender).

  "D:\\Blender 5.1\\blender.exe" -b tour.blend -P render_packshots.py -- \
      --out D:\\...\\packshots --size 1600 --samples 200
"""
import bpy, sys, os, time

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d=None):
    return argv[argv.index("--" + n) + 1] if "--" + n in argv else d

sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

out_dir = arg("out", os.path.join(os.path.dirname(bpy.data.filepath), "packshots"))
size = int(arg("size", 1600))
samples = int(arg("samples", 200))
only = arg("shot")
hdri = float(arg("hdri", 1.0))
expo = float(arg("expo", -0.2))
bg = (0.968, 0.957, 0.933)

scn = bpy.context.scene
scn.render.engine = 'CYCLES'
scn.cycles.samples = samples
scn.cycles.use_denoising = True
cp = bpy.context.preferences.addons["cycles"].preferences
cp.compute_device_type = 'OPTIX'
for d in cp.get_devices_for_type('OPTIX'):
    d.use = 'CPU' not in d.name.upper()
scn.cycles.device = 'GPU'
scn.render.use_compositing = False
scn.view_settings.view_transform = 'Standard'
scn.view_settings.look = 'None'
scn.view_settings.exposure = expo
K.world_hdri(strength=hdri, rotation_z=-35.0)

# Decor hors champ. Par defaut AUCUNE OMBRE dans la reference : un capteur
# d'ombres produit une bande dure que le modele d'image doit ensuite gerer, et
# il s'en sort mal. Sans ombre, il compose la sienne, coherente avec
# l'eclairage qu'il invente. Meme logique que le materiau neutre.
#   --shadow 1 pour retrouver l'ombre de contact (packshot Blender pur).
ombre = arg("shadow", "0") == "1"
for name in ("Set_meuble", "Set_plan_travail", "Set_mur", "Sol",
             "Marquage_A_L", "Marquage_B_L", "Marquage_C_L",
             "Marquage_A_R", "Marquage_B_R", "Marquage_C_R"):
    o = bpy.data.objects.get(name)
    if o:
        o.hide_render = True
sol = bpy.data.objects.get("Set_sol")
if sol:
    sol.is_shadow_catcher = ombre
    sol.hide_render = not ombre

shots = K.SHOTS_REFERENCE if not only else {only: K.SHOTS_REFERENCE[only]}
start = time.time()
paths = K.render_references(out_dir, size=size, transparent=True, fill=0.9,
                            shots=shots, engine='CYCLES',
                            hide=("Set_meuble", "Set_plan_travail", "Set_mur"))
for p in paths.values():
    K.flatten_on_color(p, color=bg)
print("[packshots] %d vue(s) en %.1f s -> %s" % (len(paths), time.time() - start, out_dir))

if sol:
    sol.is_shadow_catcher = False
