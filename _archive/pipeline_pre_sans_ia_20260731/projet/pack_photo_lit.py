# -*- coding: utf-8 -*-
"""
Pack d'images du lit, en rendu photorealiste Cycles.

Reprend la scene de boucle_photo_lit.py (cyclorama a conge, cartes PBR,
chanfrein, courbe de contraste) et applique les reglages retenus dans
reglages_photo_lit.json. Aucune passe IA : le finisseur perd le compte des
15 fentes et invente une deuxieme ceinture ou une arche sur le cote long.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\pack_photo_lit.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, os, json
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
OUT = os.path.join(ROOT, "photo_lit")
os.makedirs(OUT, exist_ok=True)

# on reutilise toute la machinerie de la boucle, sans son __main__
_b = os.path.join(ROOT, "boucle_photo_lit.py")
_src = open(_b, encoding="utf-8").read().split('if __name__ == "__main__":')[0]
G = {"__name__": "boucle_mod", "__file__": _b}
exec(compile(_src, _b, "exec"), G)

K, M, P = G["K"], G["M"], G["P"]
with open(os.path.join(ROOT, "reglages_photo_lit.json"), encoding="utf-8") as f:
    P.update({k: v for k, v in json.load(f).items() if not k.startswith("_")
              and k in P})

SAMPLES = 400
RES = 1500
BUILD = os.path.join(ROOT, "build_lit.py")


def scene(cfg="BAS", bambin=False):
    src = open(BUILD, encoding="utf-8").read()
    src = src.replace("CONFIG = 'BAS'", "CONFIG = '%s'" % cfg, 1)
    src = src.replace("BAMBIN = False", "BAMBIN = %s" % bambin, 1)
    exec(compile(src, BUILD, "exec"), {"__name__": "__main__",
                                       "__file__": BUILD})
    G["habiller"]()          # le rebuild recree les objets : re-habiller
    G["decor_et_lumiere"]()


def prise(direction, fichier, champ=1800.0, centre=None, lens=80.0):
    """Une vue. On appelle etalonnage() pour l'expo et la courbe, PAS rendre()
    de la boucle : celui-la repositionne la camera sur la vue master, ce qui
    obligeait a rendre deux fois — image juste, temps double."""
    import bpy
    cam, scn = G["cam"], G["scn"]
    G["rendre"].__globals__["_etalonner"](scn) if False else None
    scn.render.engine = 'CYCLES'
    scn.cycles.samples = SAMPLES
    scn.cycles.use_denoising = True
    scn.render.film_transparent = False
    scn.render.resolution_x = scn.render.resolution_y = RES
    scn.view_settings.view_transform = 'Standard'
    scn.view_settings.look = 'None'
    scn.view_settings.exposure = P["expo"]
    c_ = P["contraste"]
    scn.view_settings.use_curve_mapping = c_ > 0.001
    if c_ > 0.001:
        cm = scn.view_settings.curve_mapping
        crv = cm.curves[3]
        while len(crv.points) > 2:
            crv.points.remove(crv.points[1])
        crv.points[0].location = (0.0, 0.0)
        crv.points[1].location = (1.0, 1.0)
        crv.points.new(0.25, max(0.0, 0.25 - c_ * 0.45))
        crv.points.new(0.75, min(1.0, 0.75 + c_ * 0.28))
        cm.update()
    cam.data.type, cam.data.lens = 'PERSP', lens
    c = Vector(centre or (M.HORS_L / 2.0, M.HORS_P / 2.0, M.HAUTEUR / 2.0))
    K.aim_camera(cam, c + Vector(direction).normalized() * (champ * lens / 36.0), c)
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    print("  %-30s ok" % fichier)


if __name__ == "__main__":
    G["scn"].render.filepath = os.path.join(OUT, "tmp")
    # --- les trois hauteurs, en plongee franche : a 24 degres le sommier est
    #     masque par le cote long et les trois images sortent identiques.
    for cfg, nom in (("HAUT", "config_haute"), ("MOYEN", "config_moyenne"),
                     ("BAS", "config_basse")):
        scene(cfg)
        prise((1.2, -1.6, 1.8), "%s.png" % nom, champ=1900.0)

    scene("BAS", True)
    prise((1.2, -2.0, 0.85), "mode_bambin.png", champ=1800.0)

    scene("BAS")
    prise((1.6, -2.0, 1.05), "produit_master.png")
    prise((-1.6, -2.0, 1.0), "produit_trois-quarts-arriere.png")
    for fichier, centre, direction, champ in [
            ("macro_ceinture.png", (M.HORS_L / 2.0, 0.0, M.JOINT_Z),
             (0.55, -2.0, 0.30), 330.0),
            ("macro_percages_reglage.png", (0.0, M.HORS_P / 2.0, 400.0),
             (-2.0, -0.9, 0.45), 430.0),
            ("macro_cadre_sommier.png", (300.0, M.HORS_P / 2.0, 200.0),
             (0.9, -1.7, 0.55), 420.0)]:
        prise(direction, fichier, champ=champ, centre=centre, lens=95.0)

    print("\npack photo : %d fichiers" % len(os.listdir(OUT)))
