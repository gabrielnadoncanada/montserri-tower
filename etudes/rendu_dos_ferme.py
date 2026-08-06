# -*- coding: utf-8 -*-
"""
A quoi ressemble le dos ferme amovible.

Quatre vues : la tour actuelle et la tour a dos ferme, chacune vue de
l'arriere (cote comptoir, la ou le panneau se voit) et de l'avant (pour
verifier que rien ne change pour l'enfant).

A lancer sur petit_eveil_tour_V0-4.blend.
"""
import os
import sys

import bpy
from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
KITS = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, KITS)
for m in ("cnc_kit", "materials_kit", "studio_kit"):
    sys.modules.pop(m, None)
import cnc_kit as K
import materials_kit as MAT
import studio_kit as S

OUT = os.path.join(ROOT, "etude_rendu", "dos_ferme")
BUILD = os.path.join(ROOT, "build_tower_V0-4.py")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
os.makedirs(OUT, exist_ok=True)
SAMPLES = 200

# X = profondeur, 0 = cote entree. L'arriere est le cote comptoir (x grand),
# donc la camera doit venir de x POSITIF pour voir le panneau de dos.
AVANT = (-1.4, -2.0, 0.75)
ARRIERE = (1.5, -1.7, 0.70)


def charger_hdri():
    if not any(i.name.lower().endswith((".hdr", ".exr"))
               for i in bpy.data.images):
        bpy.data.images.load(HDRI)


def construire(**ov):
    exec(compile(open(BUILD, encoding="utf-8").read(), BUILD, "exec"),
         {"__name__": "__main__", "OVERRIDE": ov})
    for c in bpy.data.collections:
        if c.name.startswith(("V0-3", "V0-4")):
            c.hide_render = not c.name.startswith("V0-4")
    quinc = bpy.data.collections.get("V0-4_04_Quincaillerie")
    vis = [o for o in bpy.data.objects
           if o.type == 'MESH' and o.name.startswith("V04_")]
    vis += [o for o in (quinc.objects if quinc else [])
            if o.name.startswith(("Boulon_", "Ecrou_"))]
    for o in vis:
        o.hide_render = False
    return vis


def rendre(vis, direction, fichier):
    MAT.appliquer_scene(vis)
    charger_hdri()
    sc = S.studio(objets=vis, direction=direction, preset="packshot",
                  samples=SAMPLES)
    r = S.prise_de_vue(sc, os.path.join(OUT, fichier), res=(950, 1200))
    print("rendu -> %s   %+.2f EV" % (r["fichier"], r["exposition"]))


vis = construire()
rendre(vis, ARRIERE, "actuel_arriere.png")
rendre(vis, AVANT, "actuel_avant.png")

vis = construire(dos_ferme=True)
rendre(vis, ARRIERE, "dos_arriere.png")
rendre(vis, AVANT, "dos_avant.png")

print("\n>>> 4 vues dans %s" % OUT)
