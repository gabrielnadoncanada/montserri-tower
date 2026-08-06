# -*- coding: utf-8 -*-
"""
Comparaison visuelle V0.3 / V0.4 : trois coupes de profil et deux trois-quarts.

A lancer sur petit_eveil_tour_V0-4.blend, qui contient encore les collections
de la V0.3 : on rend l'une puis l'autre en basculant hide_render, jamais les
deux ensemble — elles occupent le meme volume.

DEUX PIEGES PAYES ICI, dans cet ordre :

1. Un profil orthographique d'une tour ne montre QUE le flanc — le panneau
   cache exactement ce qu'on veut comparer. La vue de cote n'a d'interet
   qu'en COUPE : on masque le flanc cote camera.

2. Premiere version ecrite a la main : monde gris a 1,5 PLUS les deux lampes
   de secours de rendu_tourillon.py (9e6 et 2,4e6 W), qui n'existent la-bas
   que pour REMPLACER un HDRI manquant. Les deux s'additionnaient, et sans
   boucle d'exposition tout ce qui depassait 1,0 partait en blanc : le
   contreplaque sortait creme et plat, sans grain ni chant — c'est-a-dire
   sans ce qu'on voulait montrer.
   Correction : on passe par les kits partages, comme les packshots. C'est
   `prise_de_vue()` qui MESURE la luminance du produit et corrige
   l'exposition ; aucun reglage de lumiere n'est ecrit ici.
"""
import os
import sys

import bpy
from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
KITS = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, KITS)
for nom_module in ("cnc_kit", "materials_kit", "studio_kit"):
    sys.modules.pop(nom_module, None)
import cnc_kit as K
import materials_kit as MAT
import studio_kit as S

OUT = os.path.join(ROOT, "etude_rendu", "marche_fixe")
BUILD = os.path.join(ROOT, "build_tower_V0-4.py")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
os.makedirs(OUT, exist_ok=True)

SAMPLES = 220          # controle de geometrie, pas un packshot de catalogue
VUE = (-1.4, -2.0, 0.75)


def pieces(prefixe):
    return [o for o in bpy.data.objects
            if o.type == 'MESH' and o.name.startswith(prefixe)]


def charger_hdri():
    if not any(i.name.lower().endswith((".hdr", ".exr"))
               for i in bpy.data.images):
        bpy.data.images.load(HDRI)


def selectionner(prefixe, coupe):
    """Rend visible la version demandee, masque l'autre. `coupe` masque en
    plus le flanc cote camera (gauche = y bas = cote de la camera).

    PIEGE : build_tower_V0-4.py masque les COLLECTIONS de la V0.3, et le
    hide_render d'une collection l'emporte sur celui de ses objets. Remettre
    les objets a False ne suffisait pas — les deux vues V0.3 sortaient vides,
    avec seulement la visserie (elle, non prefixee, vit ailleurs) flottant
    dans le fond."""
    autre = "V03_" if prefixe == "V04_" else "V04_"
    vivante = "V0-4" if prefixe == "V04_" else "V0-3"
    for c in bpy.data.collections:
        if c.name.startswith(("V0-3", "V0-4")):
            c.hide_render = not c.name.startswith(vivante)
    for o in bpy.data.objects:
        if o.type != 'MESH':
            continue
        if o.name.startswith(autre):
            o.hide_render = True
    visibles = []
    for o in pieces(prefixe):
        cache = coupe and ("Panneau_gauche" in o.name or "_L_" in o.name
                           or o.name.endswith("_L"))
        o.hide_render = cache
        if not cache:
            visibles.append(o)
    # La visserie n'est pas prefixee (Boulon_*, Ecrou_*) : celle de la V0.3 et
    # celle de la V0.4 portent les memes noms. On la prend donc par la
    # COLLECTION, jamais par le nom — sinon les deux jeux se retrouvent dans le
    # cadrage et dans le calcul de bornes.
    quinc = bpy.data.collections.get(vivante + "_04_Quincaillerie")
    for o in (quinc.objects if quinc else []):
        if o.type != 'MESH' or not o.name.startswith(("Boulon_", "Ecrou_")):
            continue
        o.hide_render = coupe and o.matrix_world.translation.y < 200.0
        if not o.hide_render:
            visibles.append(o)
    return visibles


def rendre(prefixe, fichier, coupe=False, ortho=None):
    visibles = selectionner(prefixe, coupe)
    MAT.appliquer_scene(visibles)
    charger_hdri()
    sc = S.studio(objets=visibles, direction=VUE, preset="packshot",
                  samples=SAMPLES)
    if ortho:
        # profil strict : la perspective ecrase l'arriere et les hauteurs de
        # marche ne se comparent plus. L'eclairage reste celui du studio.
        cam = sc["cam"]
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = ortho
        centre = sc["centre"]
        K.aim_camera(cam, Vector((centre.x, centre.y - 6000.0, centre.z)),
                     Vector((centre.x, centre.y, centre.z)))
        res = (900, 1250)
    else:
        res = (1000, 1250)
    r = S.prise_de_vue(sc, os.path.join(OUT, fichier), res=res)
    print("rendu -> %s   exposition %+.2f EV" % (r["fichier"], r["exposition"]))


rendre("V03_", "V03_config_A.png", coupe=True, ortho=1050.0)
rendre("V03_", "V03_3q_A.png")

rendre("V04_", "V04_config_A.png", coupe=True, ortho=1050.0)
rendre("V04_", "V04_3q_A.png")

# config C : la marche mobile descend a 180, les deux marches sont au plus
# proche. C'est la config qui montre si l'escalier reste lisible.
exec(compile(open(BUILD, encoding="utf-8").read(), BUILD, "exec"),
     {"__name__": "__main__", "OVERRIDE": {"config": "C"}})
rendre("V04_", "V04_config_C.png", coupe=True, ortho=1050.0)

for o in bpy.data.objects:
    if o.type == 'MESH':
        o.hide_render = False
print("\n>>> 5 vues dans %s" % OUT)
