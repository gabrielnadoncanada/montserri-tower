# -*- coding: utf-8 -*-
"""Rendu produit de la tour avec le studio et les materiaux communs.

La tour ne definit ici que son cadrage. La colorimetrie, l'eclairage,
l'exposition, le fond et les finitions vivent dans les kits partages.
"""
import json
import os
import sys

import bpy
from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
KITS = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, KITS)
sys.path.insert(0, ROOT)

# reload() conserve l'origine du module deja charge. Une session Blender peut
# avoir teste le staging auparavant : retirer le cache evite un faux rendu de
# production avec les mauvais fichiers.
for nom_module in ("cnc_kit", "materials_kit", "studio_kit", "module"):
    sys.modules.pop(nom_module, None)

import cnc_kit as K
import materials_kit as MAT
import studio_kit as S
import module as M

for module_kit in (K, MAT, S):
    origine = os.path.abspath(module_kit.__file__)
    if not origine.startswith(os.path.abspath(KITS) + os.sep):
        raise RuntimeError("Kit hors bibliotheque partagee : %s" % origine)

OUT = os.path.join(ROOT, "photo_tour")
BUILD = os.path.join(ROOT, "build_tower_V0-3.py")
REGLAGES = os.path.join(ROOT, "reglages_photo_tour.json")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
os.makedirs(OUT, exist_ok=True)

DEFAUT = {
    "samples": 600,
    "resolution": 1024,
    "champ": 1200.0,
    "lens": 85.0,
    "view_x": -1.4,
    "view_y": -2.0,
    "view_z": 0.75,
}
PERMIS = set(DEFAUT)
P = dict(DEFAUT)
if os.path.exists(REGLAGES):
    with open(REGLAGES, encoding="utf-8") as fichier:
        P.update({k: v for k, v in json.load(fichier).items() if k in PERMIS})


def reconstruire(config="A"):
    """Regenere la geometrie nominale et isole la collection de la tour."""
    src = open(BUILD, encoding="utf-8").read()
    src = src.replace("CONFIG = 'A'", "CONFIG = '%s'" % config, 1)
    exec(compile(src, BUILD, "exec"),
         {"__name__": "__main__", "__file__": BUILD})
    return S.isoler_collection_produit("V0-3")


def objets_produit():
    """Retourne uniquement les pieces rendables de la tour."""
    return [o for o in bpy.data.objects
            if o.type == 'MESH' and o.name.startswith("V03_")]


def charger_hdri():
    """Charge la source de studio si la scene n'en contient pas deja une."""
    if not any(i.name.lower().endswith((".hdr", ".exr"))
               for i in bpy.data.images):
        bpy.data.images.load(HDRI)


def monter_studio(direction=None, samples=None):
    """Construit la chaine commune autour de la geometrie deja regeneree."""
    produit = objets_produit()
    MAT.appliquer_scene(produit)
    charger_hdri()
    vue = Vector(direction or (
        P["view_x"], P["view_y"], P["view_z"])).normalized()
    sc = S.studio(
        objets=produit,
        direction=vue,
        preset="packshot",
        samples=int(samples or P["samples"]))
    return sc


def cadrer(sc, centre=None, champ=None, lens=None):
    """Applique seulement les decisions photographiques propres a la tour."""
    cam = sc["cam"]
    cam.data.lens = float(lens or P["lens"])
    cible = Vector(centre or (
        M.DEPTH / 2.0, M.W_TOT / 2.0, M.HEIGHT / 2.0))
    distance = float(champ or P["champ"]) * cam.data.lens / 36.0
    K.aim_camera(cam, cible + sc["direction"] * distance, cible)
    # Le point de nettete suit le sujet cadre : sur une macro, il doit se
    # poser sur le detail, pas sur le centre du produit reste en arriere.
    focus = bpy.data.objects.get("FOCUS_studio")
    if focus is not None:
        focus.location = cible
    return cam


def rendre_master(fichier="tour_master.png", config="A"):
    reconstruire(config)
    sc = monter_studio()
    cadrer(sc)
    chemin = os.path.join(OUT, fichier)
    rapport = S.prise_de_vue(
        sc, chemin,
        res=(int(P["resolution"]), int(P["resolution"])),
        auto_expo=True,
        passes=5)
    print("RENDU_TOUR_OK", rapport)
    return chemin


if __name__ == "__main__":
    rendre_master()
