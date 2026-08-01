# -*- coding: utf-8 -*-
"""Rendu du coffre a jouets avec les materiaux et le studio communs.

Le produit ne definit ici que ses directions et ses cadrages.
"""
import os
import sys

import bpy
from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
KITS = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, KITS)
sys.path.insert(0, ROOT)

for nom_module in ("cnc_kit", "materials_kit", "studio_kit", "module_coffre"):
    sys.modules.pop(nom_module, None)

import cnc_kit as K
import materials_kit as MAT
import studio_kit as S
import module_coffre as M

for module_kit in (K, MAT, S):
    origine = os.path.abspath(module_kit.__file__)
    if not origine.startswith(os.path.abspath(KITS) + os.sep):
        raise RuntimeError("Kit hors bibliotheque partagee : %s" % origine)

OUT = os.path.join(ROOT, "photo_coffre")
BUILD = os.path.join(ROOT, "build_coffre.py")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
os.makedirs(OUT, exist_ok=True)


def reconstruire():
    source = open(BUILD, encoding="utf-8").read()
    exec(compile(source, BUILD, "exec"),
         {"__name__": "__main__", "__file__": BUILD})
    S.isoler_collection_produit("CF")


def objets_produit():
    return [o for o in bpy.data.objects
            if o.type == 'MESH' and o.name.startswith("CF_")]


def rendre_vue(fichier, direction=(-1.5, -1.9, 0.95),
               centre=None, champ=1050.0, lens=85.0,
               res=1200, samples=320, preset="packshot"):
    """Rend une vue en ne definissant que son cadrage."""
    reconstruire()
    produit = objets_produit()
    rapport = MAT.appliquer_scene(produit)
    if rapport["erreurs"]:
        raise RuntimeError("Materiaux invalides : %s" % rapport["erreurs"])
    if not any(i.name.lower().endswith((".hdr", ".exr"))
               for i in bpy.data.images):
        bpy.data.images.load(HDRI)
    sc = S.studio(objets=produit, direction=Vector(direction).normalized(),
                  preset=preset, samples=samples)
    cible = Vector(centre or (
        M.PROF_HORS / 2.0, M.LONG_HORS / 2.0, M.HAUTEUR / 2.0))
    sc["cam"].data.lens = lens
    distance = champ * lens / 36.0
    K.aim_camera(sc["cam"], cible + sc["direction"] * distance, cible)
    focus = bpy.data.objects.get("FOCUS_studio")
    if focus is not None:
        focus.location = cible
    chemin = os.path.join(OUT, fichier)
    compte = S.prise_de_vue(sc, chemin, res=(res, res), auto_expo=True,
                            passes=5)
    print("RENDU_COFFRE_OK", fichier, compte)
    return chemin


def rendre_pack():
    for fichier, direction in (
            ("produit_master.png", (-1.5, -1.9, 0.95)),
            ("produit_trois-quarts-avant.png", (-1.7, -1.5, 0.70)),
            ("produit_trois-quarts-arriere.png", (1.5, 1.8, 0.85)),
            ("produit_face.png", (-2.0, 0.0, 0.35)),
            ("produit_profil.png", (0.0, -2.0, 0.35))):
        rendre_vue(fichier, direction=direction)

    # La poignee de flanc : on souleve le coffre plein a deux mains.
    rendre_vue(
        "macro_poignee.png", direction=(-0.6, -1.9, 0.40),
        centre=(M.PROF_HORS / 2.0, 9.0, M.POIGNEE_Z),
        champ=300.0, lens=100.0, res=1000, samples=260, preset="macro")
    # L'encoche avant, ouverte vers le haut : jamais un piege a doigts.
    rendre_vue(
        "macro_encoche.png", direction=(-1.6, -0.7, 0.55),
        centre=(9.0, M.LONG_HORS / 2.0, M.HAUTEUR - M.ENCOCHE_H / 2.0),
        champ=340.0, lens=100.0, res=1000, samples=260, preset="macro")
    print("PACK_COFFRE_OK")


if __name__ == "__main__":
    rendre_pack()
