# -*- coding: utf-8 -*-
"""
Rendu batch des vues produit, a lancer en PROCESSUS SEPARE :

    "D:\\Blender 5.1\\blender.exe" -b produit.blend ^
        -P render_batch.py -- --out D:\\...\\photos --size 1024 --samples 128

Pourquoi hors MCP : `bpy.ops.render.render()` pilote depuis l'addon MCP peut
cesser de rendre en cours de session (Render Result reste en 0x0, l'appel
retourne FINISHED en 0,01 s). En arriere-plan, chaque rendu part d'un process
neuf : c'est reproductible, et ca libere Blender pendant le calcul.
"""
import bpy, sys, os, time

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default=None):
    return argv[argv.index("--" + name) + 1] if "--" + name in argv else default


SKILL = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, SKILL)
import cnc_kit as K

out_dir = arg("out", os.path.join(os.path.dirname(bpy.data.filepath), "photos_blender"))
size = int(arg("size", 1024))
samples = int(arg("samples", 128))
fill = float(arg("fill", 0.9))
only = arg("shot")
hide = [h for h in (arg("hide", "") or "").split(",") if h]

scn = bpy.context.scene
scn.render.engine = 'CYCLES'
scn.cycles.samples = samples
scn.cycles.use_denoising = True
prefs = bpy.context.preferences.addons.get("cycles")
if prefs:
    cp = prefs.preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
        try:
            devices = cp.get_devices_for_type(kind)
        except Exception:
            continue
        if devices:
            cp.compute_device_type = kind
            for d in devices:
                d.use = 'CPU' not in d.name.upper()
            scn.cycles.device = 'GPU'
            print("[render_batch] GPU %s : %s" % (kind, [d.name for d in devices if d.use]))
            break

shots = K.SHOTS_REFERENCE if not only else {only: K.SHOTS_REFERENCE[only]}
print("[render_batch] %d vue(s), %d samples, %dpx -> %s" % (len(shots), samples, size, out_dir))
start = time.time()
K.render_references(out_dir, size=size, transparent=True, hide=hide,
                    fill=fill, shots=shots, engine='CYCLES')
print("[render_batch] termine en %.1f s" % (time.time() - start))
