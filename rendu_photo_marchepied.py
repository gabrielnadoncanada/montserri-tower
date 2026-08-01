# -*- coding: utf-8 -*-
"""Rendu du marchepied avec les materiaux et le studio communs."""
import os
import sys

import bpy
from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
KITS = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, KITS)
sys.path.insert(0, ROOT)

for nom_module in (
        "cnc_kit", "materials_kit", "studio_kit", "module_marchepied"):
    sys.modules.pop(nom_module, None)

import cnc_kit as K
import materials_kit as MAT
import studio_kit as S
import module_marchepied as M

for module_kit in (K, MAT, S):
    origine = os.path.abspath(module_kit.__file__)
    if not origine.startswith(os.path.abspath(KITS) + os.sep):
        raise RuntimeError("Kit hors bibliotheque partagee : %s" % origine)

OUT = os.path.join(ROOT, "photo_marchepied")
BUILD = os.path.join(ROOT, "build_marchepied.py")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
os.makedirs(OUT, exist_ok=True)


def reconstruire():
    """Regenere le marchepied et isole sa collection."""
    source = open(BUILD, encoding="utf-8").read()
    exec(compile(source, BUILD, "exec"),
         {"__name__": "__main__", "__file__": BUILD})
    S.isoler_collection_produit("MP")


def objets_produit():
    return [o for o in bpy.data.objects
            if o.type == 'MESH' and o.name.startswith("MP_")]


def rendre_vue(fichier, direction=(-1.35, -2.0, 0.82),
               centre=None, champ=620.0, lens=90.0,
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
    sc = S.studio(
        objets=produit, direction=Vector(direction).normalized(),
        preset=preset, samples=samples)
    cible = Vector(centre or (
        M.PROF / 2.0, M.LARG_HORS / 2.0, M.HAUTEUR / 2.0))
    sc["cam"].data.lens = lens
    distance = champ * lens / 36.0
    K.aim_camera(
        sc["cam"], cible + sc["direction"] * distance, cible)
    # La mise au point suit le sujet cadre : la camera vient d'etre deplacee,
    # et une distance de nettete figee laisserait le detail flou sans le dire.
    focus = bpy.data.objects.get("FOCUS_studio")
    if focus is not None:
        focus.location = cible
    chemin = os.path.join(OUT, fichier)
    compte = S.prise_de_vue(
        sc, chemin, res=(res, res), auto_expo=True, passes=5)
    print("RENDU_MARCHEPIED_OK", fichier, compte)
    return chemin


def rendre_pack():
    """Le jeu de vues d'une fiche produit : ensemble, angles, details."""
    for fichier, direction in (
            ("produit_master.png", (-1.35, -2.0, 0.82)),
            ("produit_trois-quarts-avant.png", (-1.6, -1.8, 0.60)),
            ("produit_trois-quarts-arriere.png", (1.4, 1.9, 0.75)),
            ("produit_profil.png", (0.0, -2.0, 0.30)),
            ("produit_face.png", (-2.0, 0.0, 0.30))):
        rendre_vue(fichier, direction=direction)

    # Les deux montees font exactement 150 mm : c'est l'argument du produit,
    # il lui faut sa vue.
    rendre_vue(
        "macro_marches.png", direction=(-1.0, -1.8, 0.35),
        centre=(M.PROF_BASSE, M.LARG_HORS / 2.0, M.MARCHE_BASSE),
        champ=360.0, lens=100.0, res=900, samples=240, preset="macro")
    # Poignee decoupee dans le flanc, pour montrer qu'aucune piece n'est
    # rapportee.
    px, pz = M.POIGNEES[0]
    rendre_vue(
        "macro_poignee.png", direction=(-0.55, -1.9, 0.35),
        centre=(px, 9.0, pz),
        champ=260.0, lens=100.0, res=900, samples=240, preset="macro")
    print("PACK_MARCHEPIED_OK")


if __name__ == "__main__":
    rendre_pack()
