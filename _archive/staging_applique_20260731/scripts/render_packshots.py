# -*- coding: utf-8 -*-
"""Rend une serie catalogue avec les materiaux et le studio communs.

Le fichier .blend doit contenir un produit construit et des pieces de bois
etiquetees par materials_kit. Aucun materiau, fond ou eclairage n'est defini
ici.

Exemple :
  blender -b produit.blend -P render_packshots.py -- \
      --out D:\\projet\\packshots --size 1400 --samples 320
"""
import os
import sys
import time

import bpy

KITS = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, KITS)
for nom_module in ("cnc_kit", "materials_kit", "studio_kit"):
    sys.modules.pop(nom_module, None)

import materials_kit as MAT
import studio_kit as S


def argument(nom, defaut=None):
    """Lit un argument place apres -- dans la commande Blender."""
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    cle = "--" + nom
    return argv[argv.index(cle) + 1] if cle in argv else defaut


SORTIE = argument(
    "out", os.path.join(os.path.dirname(bpy.data.filepath), "packshots"))
TAILLE = int(argument("size", 1400))
SAMPLES = int(argument("samples", 320))
PASSES = int(argument("passes", 4))
PRESET = argument("preset", "packshot")
SEULE = argument("shot")
COLLECTION = argument("collection")

VUES = {
    "front-view": (-1.00, 0.00, 0.08),
    "rear-view": (1.00, 0.00, 0.08),
    "left-view": (0.00, -1.00, 0.08),
    "right-view": (0.00, 1.00, 0.08),
    "top-view": (0.15, -0.25, 1.00),
    "front-three-quarter": (-0.75, -0.75, 0.45),
    "rear-three-quarter": (0.75, 0.75, 0.45),
    "master-product": (-0.72, 0.72, 0.38),
}

if SEULE:
    if SEULE not in VUES:
        raise KeyError("Vue inconnue : %s" % SEULE)
    VUES = {SEULE: VUES[SEULE]}

if COLLECTION:
    S.isoler_collection_produit(COLLECTION)

objets = [
    o for o in bpy.data.objects
    if o.type == 'MESH' and not o.hide_render
    and not getattr(o, "is_shadow_catcher", False)
    and not o.name.startswith(("STUDIO_", "SOL_"))
]
if not objets:
    raise RuntimeError("Aucun objet de produit visible")

bois = [o for o in objets if "material_preset" in o]
if not bois:
    raise RuntimeError(
        "Aucune piece etiquetee par materials_kit dans la scene")
rapport_mat = MAT.appliquer_scene(objets)
if rapport_mat["erreurs"]:
    raise RuntimeError("Materiaux invalides : %s" % rapport_mat["erreurs"])

os.makedirs(SORTIE, exist_ok=True)
debut = time.time()
for nom, direction in VUES.items():
    sc = S.studio(
        objets=objets, direction=direction,
        preset=PRESET, samples=SAMPLES)
    chemin = os.path.join(SORTIE, nom + ".png")
    S.prise_de_vue(
        sc, chemin, res=(TAILLE, TAILLE),
        auto_expo=True, passes=PASSES)
    print("PACKSHOT_OK %-24s %s" % (nom, chemin))

print("SERIE_CYCLES_OK %d vue(s) en %.1f s" %
      (len(VUES), time.time() - debut))
