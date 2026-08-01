# -*- coding: utf-8 -*-
"""Rendu du bibliotheque frontale avec les materiaux et le studio communs.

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

for nom_module in ("cnc_kit", "materials_kit", "studio_kit", "module_biblio"):
    sys.modules.pop(nom_module, None)

import cnc_kit as K
import materials_kit as MAT
import studio_kit as S
import module_biblio as M

for module_kit in (K, MAT, S):
    origine = os.path.abspath(module_kit.__file__)
    if not origine.startswith(os.path.abspath(KITS) + os.sep):
        raise RuntimeError("Kit hors bibliotheque partagee : %s" % origine)

OUT = os.path.join(ROOT, "photo_biblio")
BUILD = os.path.join(ROOT, "build_biblio.py")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
os.makedirs(OUT, exist_ok=True)


def reconstruire():
    source = open(BUILD, encoding="utf-8").read()
    exec(compile(source, BUILD, "exec"),
         {"__name__": "__main__", "__file__": BUILD})
    S.isoler_collection_produit("BB")


def objets_produit():
    return [o for o in bpy.data.objects
            if o.type == 'MESH' and o.name.startswith("BB_")]


def rendre_vue(fichier, direction=(-1.7, -1.5, 0.55),
               centre=None, champ=1000.0, lens=85.0,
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
        M.PROF_HORS / 2.0, M.LARG_HORS / 2.0, M.HAUTEUR / 2.0))
    sc["cam"].data.lens = lens
    distance = champ * lens / 36.0
    K.aim_camera(sc["cam"], cible + sc["direction"] * distance, cible)
    focus = bpy.data.objects.get("FOCUS_studio")
    if focus is not None:
        focus.location = cible
    chemin = os.path.join(OUT, fichier)
    compte = S.prise_de_vue(sc, chemin, res=(res, res), auto_expo=True,
                            passes=5)
    print("RENDU_BIBLIO_OK", fichier, compte)
    return chemin


def rendre_pack():
    for fichier, direction in (
            ("produit_master.png", (-1.7, -1.5, 0.55)),
            ("produit_trois-quarts-avant.png", (-1.9, -1.0, 0.40)),
            ("produit_trois-quarts-arriere.png", (1.6, 1.6, 0.60)),
            ("produit_face.png", (-2.0, 0.0, 0.22)),
            ("produit_profil.png", (0.0, -2.0, 0.30))):
        rendre_vue(fichier, direction=direction)

    # L'inclinaison d'un niveau : c'est elle qui presente la couverture, et
    # c'est tout l'argument du produit.
    rendre_vue(
        "macro_niveau.png", direction=(-1.5, -1.2, 0.45),
        centre=(M.TABLETTE_P / 2.0, M.LARG_HORS / 2.0, M.NIVEAUX[1]),
        champ=560.0, lens=100.0, res=1000, samples=260, preset="macro")
    # Le pied : arche decoupee dans le flanc, deux appuis par cote.
    rendre_vue(
        "macro_pied.png", direction=(-1.4, -1.4, 0.35),
        centre=(M.PROF_HORS / 2.0, 9.0, M.ARCHE_H + 40.0),
        champ=440.0, lens=100.0, res=1000, samples=260, preset="macro")
    print("PACK_BIBLIO_OK")


if __name__ == "__main__":
    rendre_pack()
