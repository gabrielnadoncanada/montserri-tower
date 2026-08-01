# -*- coding: utf-8 -*-
"""
Rendu PHOTOREALISTE du lit, entierement dans Cycles.

Le photorealisme n'a jamais dependu du modele d'image : Cycles le fait. Ce qui
manquait a nos rendus, c'etait le materiau. `plywood_material` de cnc_kit
accepte un jeu de cartes PBR (`maps`) et on l'appelait SANS aucune carte —
d'ou l'aspect plastique. Avec les cartes, le meme moteur donne du bois.

Trois choses font la difference, dans cet ordre :
  1. les CARTES PBR (veinage, relief, variations de brillance) ;
  2. un SOL avec ombre de contact — sans lui l'objet flotte et fait maquette ;
  3. assez de SAMPLES pour que le denoiser n'ait pas a inventer.

Textures : Poly Haven « Plywood », CC0.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\rendu_photo_lit.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, os, importlib, bpy
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import materials_kit as MAT
import studio_kit as S
import module_lit as M
importlib.reload(K)
importlib.reload(MAT)
importlib.reload(S)

ROOT = r"D:\laragon\www\montsorri-tower"
OUT = os.path.join(ROOT, "photo_lit")
os.makedirs(OUT, exist_ok=True)
BUILD = os.path.join(ROOT, "build_lit.py")
scn = bpy.context.scene

SAMPLES = 320           # 140 laissait du bruit que le denoiser lissait en cire


def rebuild(cfg="BAS", bambin=False):
    src = open(BUILD, encoding="utf-8").read()
    src = src.replace("CONFIG = 'BAS'", "CONFIG = '%s'" % cfg, 1)
    src = src.replace("BAMBIN = False", "BAMBIN = %s" % bambin, 1)
    exec(compile(src, BUILD, "exec"), {"__name__": "__main__",
                                       "__file__": BUILD})
    S.isoler_collection_produit("LIT")


def habiller():
    """Habille les pieces depuis leurs etiquettes, sans analyser leur nom."""
    produit = [o for o in bpy.data.objects if o.name.startswith("LIT_")]
    rapport = MAT.appliquer_scene(produit)
    for o in rapport["appliques"]:
        if o.get("material_preset") != "contreplaque_bouleau_naturel":
            continue
        # le chanfrein capte la lumiere : sans lui les aretes sont des traits
        # noirs et l'objet reste une image de synthese.
        if not any(m.type == 'BEVEL' for m in o.modifiers):
            b = o.modifiers.new("Bevel_photo", 'BEVEL')
            b.width, b.segments, b.limit_method = 0.9, 3, 'ANGLE'
            b.angle_limit = 0.52


def decor():
    """Sol infini + ombre de contact. Sans sol, le produit flotte."""
    sol = bpy.data.objects.get("SOL_photo")
    if sol is None:
        bpy.ops.mesh.primitive_plane_add(size=40000.0,
                                         location=(M.HORS_L / 2.0,
                                                   M.HORS_P / 2.0, 0.0))
        sol = bpy.context.active_object
        sol.name = "SOL_photo"
    sol.hide_render = False
    mat = bpy.data.materials.get("Sol_studio") or K.mat(
        "Sol_studio", (0.90, 0.885, 0.86), rough=0.62)
    sol.data.materials.clear()
    sol.data.materials.append(mat)
    return sol


def eclairage():
    if not any(i.name.lower().endswith('.hdr') for i in bpy.data.images):
        bpy.data.images.load(os.path.join(ROOT, "brown_photostudio_02_4k.hdr"))
    if scn.world is None:
        scn.world = bpy.data.worlds.new("World")
    w = scn.world
    w.use_nodes = True
    for nd in list(w.node_tree.nodes):
        w.node_tree.nodes.remove(nd)
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(bg.outputs['Background'], out.inputs['Surface'])
    K.world_hdri(strength=1.0, rotation_z=-35.0)
    # une KEY adoucie par-dessus l'HDRI : elle creuse les fentes, sinon la
    # facade est plate et les 15 barreaux se confondent.
    key = bpy.data.objects.get("KEY_photo")
    if key is None:
        d = bpy.data.lights.new("KEY_photo", 'AREA')
        key = bpy.data.objects.new("KEY_photo", d)
        scn.collection.objects.link(key)
    key.data.size = 3200.0
    # 9e6 delavait tout : le bois sortait blanc et le veinage disparaissait.
    key.data.energy = 2.2e6
    K.aim_camera(key, (2600.0, -2600.0, 2700.0),
                 (M.HORS_L / 2.0, M.HORS_P / 2.0, 450.0))


def cycles():
    scn.render.engine = 'CYCLES'
    scn.cycles.samples = SAMPLES
    scn.cycles.use_denoising = True
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = 'OPTIX'
        for d in cp.get_devices_for_type('OPTIX'):
            d.use = 'CPU' not in d.name.upper()
        scn.cycles.device = 'GPU'
    except Exception as e:
        print("GPU indisponible :", e)
    # Filmic ecrase le bois en gris ; Standard garde la teinte du materiau,
    # et c'est la teinte qui doit etre juste sur une fiche produit.
    scn.view_settings.view_transform = 'Standard'
    scn.view_settings.look = 'None'
    scn.view_settings.exposure = -0.35        # garde les hautes lumieres
    scn.render.film_transparent = False


cam = bpy.data.objects.get("CAM_photo")
if cam is None:
    cam = bpy.data.objects.new("CAM_photo", bpy.data.cameras.new("CAM_photo"))
    scn.collection.objects.link(cam)
scn.camera = cam
cam.data.clip_start, cam.data.clip_end = 10.0, 60000.0


def prise(direction, fichier, champ=1800.0, centre=None, lens=80.0,
          res=(1500, 1500)):
    cam.data.type, cam.data.lens = 'PERSP', lens
    scn.render.resolution_x, scn.render.resolution_y = res
    c = Vector(centre or (M.HORS_L / 2.0, M.HORS_P / 2.0, M.HAUTEUR / 2.0))
    K.aim_camera(cam, c + Vector(direction).normalized() * (champ * lens / 36.0), c)
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    print("  %-26s ok" % fichier)


def scene(cfg="BAS", bambin=False):
    rebuild(cfg, bambin)
    habiller()          # le rebuild recree les objets : re-habiller a chaque fois


if __name__ == "__main__":
    rebuild("BAS", False)
    cycles()
    eclairage()
    decor()
    habiller()

    # --- les trois hauteurs. PLONGEE FRANCHE : a 24 degres le sommier est
    #     masque par le cote long et les trois images sortent identiques.
    for cfg, nom in (("HAUT", "config_haute"), ("MOYEN", "config_moyenne"),
                     ("BAS", "config_basse")):
        scene(cfg)
        prise((1.2, -1.6, 1.8), "%s.png" % nom, champ=1900.0)

    # --- le mode converti
    scene("BAS", True)
    prise((1.2, -2.0, 0.85), "mode_bambin.png", champ=1800.0)

    # --- vues produit
    scene("BAS")
    prise((1.6, -2.0, 1.05), "photo_master.png")
    prise((-1.6, -2.0, 1.0), "produit_trois-quarts-arriere.png")

    # --- macros : la ou les cartes PBR paient vraiment, on voit les plis
    MACROS = [
        ("macro_ceinture.png", (M.HORS_L / 2.0, 0.0, M.JOINT_Z),
         (0.55, -2.0, 0.30), 330.0),
        ("macro_percages_reglage.png", (0.0, M.HORS_P / 2.0, 400.0),
         (-2.0, -0.9, 0.45), 430.0),
        ("macro_cadre_sommier.png", (300.0, M.HORS_P / 2.0, 200.0),
         (0.9, -1.7, 0.55), 420.0),
    ]
    for fichier, centre, direction, champ in MACROS:
        prise(direction, fichier, champ=champ, centre=centre, lens=95.0)

    print("\nrendu photo : %d fichiers dans %s" % (len(os.listdir(OUT)), OUT))
