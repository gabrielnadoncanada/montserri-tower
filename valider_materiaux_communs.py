# -*- coding: utf-8 -*-
"""Valide les etiquettes et l'habillage automatique des trois produits."""
import os
import sys

import bpy

SCRIPTS_PARTAGES = (
    r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, SCRIPTS_PARTAGES)

# reload() conserve l'origine d'un module deja charge. Le retirer du cache
# garantit que ce controle porte sur la bibliotheque partagee installee.
for nom_module in ("cnc_kit", "materials_kit"):
    sys.modules.pop(nom_module, None)

import cnc_kit as K
import materials_kit as MAT

for module_kit in (K, MAT):
    origine = os.path.abspath(module_kit.__file__)
    if not origine.startswith(os.path.abspath(SCRIPTS_PARTAGES) + os.sep):
        raise RuntimeError("Kit hors bibliotheque partagee : %s" % origine)


PRODUITS = (
    ("tour", r"D:\laragon\www\montsorri-tower\build_tower_V0-3.py", "V03_"),
    ("lit", r"D:\laragon\www\montsorri-tower\build_lit.py", "LIT_"),
    ("marchepied", r"D:\laragon\www\montsorri-tower\build_marchepied.py", "MP_"),
)


def materiau_source_bois(objet):
    noms = {m.name for m in objet.data.materials if m is not None}
    return bool(noms & {"Contreplaque_bouleau_BB", "Hetre_massif"})


for nom, chemin, prefixe in PRODUITS:
    exec(compile(open(chemin, encoding="utf-8").read(), chemin, "exec"),
         {"__name__": "__main__", "__file__": chemin})
    objets = [o for o in bpy.data.objects
              if o.type == 'MESH' and o.name.startswith(prefixe)]
    bois = [o for o in objets
            if materiau_source_bois(o) or "material_preset" in o]
    sans = [o.name for o in bois if "material_preset" not in o]
    if sans:
        raise RuntimeError("%s : pieces de bois sans etiquette : %s"
                           % (nom, ", ".join(sans)))
    rapport = MAT.appliquer_scene(objets)
    axes = sorted({
        (o.get("material_thickness_axis", "-"),
         o.get("material_grain_axis", "-"))
        for o in rapport["appliques"]
    })
    print("MATERIAUX_OK %-11s bois=%d habilles=%d axes=%s"
          % (nom, len(bois), len(rapport["appliques"]), axes))

print("BIBLIOTHEQUE_MATERIAUX_OK")
