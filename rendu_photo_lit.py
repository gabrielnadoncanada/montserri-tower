# -*- coding: utf-8 -*-
"""Rendu du lit avec les materiaux et le studio communs.

Le produit ne definit ici que ses configurations, directions et cadrages.
La couleur, les textures, les lumieres, le fond, l'exposition et l'ombre
vivent dans materials_kit.py et studio_kit.py.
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

for nom_module in ("cnc_kit", "materials_kit", "studio_kit", "module_lit"):
    sys.modules.pop(nom_module, None)

import cnc_kit as K
import materials_kit as MAT
import studio_kit as S
import module_lit as M

for module_kit in (K, MAT, S):
    origine = os.path.abspath(module_kit.__file__)
    if not origine.startswith(os.path.abspath(KITS) + os.sep):
        raise RuntimeError("Kit hors bibliotheque partagee : %s" % origine)

OUT = os.path.join(ROOT, "photo_lit")
BUILD = os.path.join(ROOT, "build_lit.py")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
REGLAGES = os.path.join(ROOT, "reglages_photo_lit.json")
os.makedirs(OUT, exist_ok=True)

P = {
    "samples": 400,
    "resolution": 1500,
    "champ": 1800.0,
    "lens": 80.0,
}
if os.path.exists(REGLAGES):
    with open(REGLAGES, encoding="utf-8") as fichier:
        source = json.load(fichier)
    P.update({k: source[k] for k in P if k in source})


def reconstruire(config="BAS", bambin=False):
    """Regenere une configuration et isole la collection du lit."""
    source = open(BUILD, encoding="utf-8").read()
    source = source.replace(
        "CONFIG = 'BAS'", "CONFIG = '%s'" % config, 1)
    source = source.replace(
        "BAMBIN = False", "BAMBIN = %s" % bambin, 1)
    exec(compile(source, BUILD, "exec"),
         {"__name__": "__main__", "__file__": BUILD})
    S.isoler_collection_produit("LIT")
    return objets_produit()


def objets_produit():
    """Retourne toutes les pieces rendables du lit."""
    return [o for o in bpy.data.objects
            if o.type == 'MESH' and o.name.startswith("LIT_")]


def charger_hdri():
    """Charge la source commune sans changer son intensite ici."""
    if not any(i.name.lower().endswith((".hdr", ".exr"))
               for i in bpy.data.images):
        bpy.data.images.load(HDRI)


def monter_studio(direction, samples=None, preset="packshot"):
    """Applique les finitions communes et monte le studio commun."""
    produit = objets_produit()
    rapport = MAT.appliquer_scene(produit)
    if rapport["erreurs"]:
        raise RuntimeError("Materiaux invalides : %s" % rapport["erreurs"])
    charger_hdri()
    return S.studio(
        objets=produit,
        direction=Vector(direction).normalized(),
        preset=preset,
        samples=int(samples or P["samples"]))


def cadrer(sc, centre=None, champ=None, lens=None):
    """Applique seulement les decisions photographiques du lit."""
    cam = sc["cam"]
    cam.data.lens = float(lens or P["lens"])
    cible = Vector(centre or (
        M.HORS_L / 2.0, M.HORS_P / 2.0, M.HAUTEUR / 2.0))
    distance = float(champ or P["champ"]) * cam.data.lens / 36.0
    K.aim_camera(cam, cible + sc["direction"] * distance, cible)
    # La mise au point suit le sujet cadre : sur une macro, elle doit se poser
    # sur le detail et non sur le centre du lit reste en arriere.
    focus = bpy.data.objects.get("FOCUS_studio")
    if focus is not None:
        focus.location = cible
    return cam


def rendre_vue(fichier, direction, config="BAS", bambin=False,
               centre=None, champ=None, lens=None, res=None,
               samples=None, preset="packshot"):
    """Reconstruit et rend une vue autonome."""
    reconstruire(config, bambin)
    sc = monter_studio(direction, samples=samples, preset=preset)
    cadrer(sc, centre=centre, champ=champ, lens=lens)
    taille = int(res or P["resolution"])
    chemin = os.path.join(OUT, fichier)
    rapport = S.prise_de_vue(
        sc, chemin, res=(taille, taille), auto_expo=True, passes=5)
    print("RENDU_LIT_OK", config, fichier, rapport)
    return chemin


def rendre_pack():
    """Rend les configurations, vues produit et controles de detail."""
    for config, nom in (("HAUT", "config_haute.png"),
                        ("MOYEN", "config_moyenne.png"),
                        ("BAS", "config_basse.png")):
        rendre_vue(
            nom, (1.2, -1.6, 1.8), config=config, champ=2200.0)

    rendre_vue(
        "mode_bambin.png", (1.2, -2.0, 0.85),
        config="BAS", bambin=True, champ=2150.0)
    rendre_vue(
        "produit_master.png", (1.6, -2.0, 1.05), config="BAS",
        champ=2150.0)
    rendre_vue(
        "produit_trois-quarts-arriere.png", (-1.6, -2.0, 1.0),
        config="BAS", champ=2150.0)

    macros = (
        ("macro_ceinture.png", (M.HORS_L / 2.0, 0.0, M.JOINT_Z),
         (0.55, -2.0, 0.30), 720.0),
        ("macro_percages_reglage.png", (0.0, M.HORS_P / 2.0, 400.0),
         (-2.0, -0.9, 0.45), 820.0),
        ("macro_cadre_sommier.png", (300.0, M.HORS_P / 2.0, 200.0),
         (0.9, -1.7, 0.55), 780.0),
    )
    for fichier, centre, direction, champ in macros:
        rendre_vue(
            fichier, direction, config="BAS", centre=centre,
            champ=champ, lens=95.0, res=1000, samples=240,
            preset="macro")

    print("PACK_LIT_CYCLES_OK")


if __name__ == "__main__":
    rendre_pack()
