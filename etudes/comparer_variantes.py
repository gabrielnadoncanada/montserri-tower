# -*- coding: utf-8 -*-
"""
Monte cote a cote les deux philosophies, trois configurations chacune :

  3 PLANCHES  marche basse + marche haute + plateau   -> montees <= 165 mm
  1 MARCHE    marche unique + plateau                 -> montees jusqu'a 250 mm

Six tours dans la collection "Variantes", alignees en largeur.
"""
import sys, bpy, os
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

BUILD = r"D:\laragon\www\montsorri-tower\build_tower_V0-3.py"
OUT = r"D:\laragon\www\montsorri-tower\etude"
# 460 de large mais 475 de profond : sous un angle oblique, chaque tour
# deborde sur la suivante. Il faut l'entraxe de la DIAGONALE, pas de la largeur.
PAS_Y = 1050.0
SOURCES = ("V0-3_01_Panneaux", "V0-3_02_Planches",
           "V0-3_03_Traverses", "V0-3_04_Quincaillerie")

VARIANTES = [
    ("3P", dict(tops={'P05': [165.0], 'P04': [250.0, 300.0],
                      'P03': [345.0, 405.0, 465.0]},
                configs={'A': {'P05': 165.0, 'P04': 300.0, 'P03': 465.0},
                         'B': {'P05': 165.0, 'P04': 300.0, 'P03': 405.0},
                         'C': {'P05': 165.0, 'P04': 250.0, 'P03': 345.0}})),
    ("1M", dict(tops={'P05': [160.0], 'P04': [],
                      'P03': [300.0, 355.0, 410.0]},
                configs={'A': {'P05': 160.0, 'P04': None, 'P03': 410.0},
                         'B': {'P05': 160.0, 'P04': None, 'P03': 355.0},
                         'C': {'P05': 160.0, 'P04': None, 'P03': 300.0}})),
]

for n in ["Variantes"] + ["%s_%s" % (v, c) for v, _ in VARIANTES for c in "ABC"]:
    c = bpy.data.collections.get(n)
    if c:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
racine = K.collection("Variantes")

src = open(BUILD, encoding="utf-8").read()
code = compile(src, BUILD, "exec")
rangees = {}
i = 0
for nom, spec in VARIANTES:
    for cfg in ("A", "B", "C"):
        g = {"__name__": "__main__",
             "OVERRIDE": dict(spec, config=cfg)}
        exec(code, g)
        dest = K.collection("%s_%s" % (nom, cfg), racine)
        rangees.setdefault(nom, []).append(dest)
        for s in SOURCES:
            coll = bpy.data.collections[s]
            for o in list(coll.objects):
                coll.objects.unlink(o)
                dest.objects.link(o)
                o.name = "%s%s|%s" % (nom, cfg, o.name)
                o.location.y += i * PAS_Y
        i += 1
bpy.context.view_layer.update()          # sinon matrix_world reste en cache

print("%d tours montees" % i)
for nom, colls in rangees.items():
    for c in colls:
        p = [o for o in c.objects if "P03_Plateau" in o.name]
        z = max((o.matrix_world @ Vector(b)).z for o in p for b in o.bound_box)
        print("  %-6s plateau %3.0f mm  (%d pieces)" % (c.name, z, len(c.objects)))


# ------------------------------------------------------------------- rendus
def cadrer_et_rendre(colls, fichier, titre, haut=1250):
    objs = [o for c in colls for o in c.objects]
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for b in o.bound_box:
            w = o.matrix_world @ Vector(b)
            for j in range(3):
                mn[j] = min(mn[j], w[j]); mx[j] = max(mx[j], w[j])
    centre = (mn + mx) / 2.0
    for c in bpy.data.collections:
        c.hide_render = True
    racine.hide_render = False
    for c in colls:
        c.hide_render = False
    champ = (mx.y - mn.y) * 1.06
    cam_d.type = 'PERSP'
    cam_d.lens = 55.0
    scn.render.resolution_x, scn.render.resolution_y = 2400, haut
    d = champ * cam_d.lens / 36.0
    K.aim_camera(cam, centre + Vector((-0.975, -0.09, 0.20)).normalized() * d, centre)
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    print("%-28s -> %s" % (titre, scn.render.filepath))


scn = bpy.context.scene
cam_d = bpy.data.cameras.new("CAM_var")
cam_d.clip_start, cam_d.clip_end = 10.0, 60000.0
cam = bpy.data.objects.new("CAM_var", cam_d)
scn.collection.objects.link(cam)
prev = (scn.camera, scn.render.engine, scn.render.resolution_x,
        scn.render.resolution_y, scn.render.filepath)
scn.camera = cam
scn.render.engine = 'CYCLES'
scn.cycles.samples = 130
K.world_hdri(strength=1.0, rotation_z=-35.0)
scn.view_settings.view_transform = 'Standard'
scn.view_settings.exposure = 0.0

cadrer_et_rendre(rangees["3P"], "variante_3planches.png", "3 planches, A/B/C")
cadrer_et_rendre(rangees["1M"], "variante_1marche.png", "1 marche, A/B/C")
# six tours en ligne : le champ horizontal double, il faut ecraser le format
# sinon les tours occupent un quart de la hauteur d'image.
cadrer_et_rendre(rangees["3P"] + rangees["1M"], "variantes_toutes.png",
                 "les six", haut=580)

for c in bpy.data.collections:
    c.hide_render = False
(scn.camera, scn.render.engine, scn.render.resolution_x,
 scn.render.resolution_y, scn.render.filepath) = prev
bpy.data.objects.remove(cam, do_unlink=True)
