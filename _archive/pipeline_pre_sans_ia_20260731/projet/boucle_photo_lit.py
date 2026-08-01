# -*- coding: utf-8 -*-
"""
Boucle d'ajustement automatique du rendu Cycles vers la cible IA.

« Ca fait moins photo » n'est pas actionnable. On mesure six grandeurs sur
l'image cible, on rend, on mesure la meme chose, et on corrige chaque
parametre proportionnellement a son erreur. On recommence jusqu'a ce que
l'ecart passe sous le seuil, ou qu'on arrete de progresser.

La cible est le RENDU de l'image IA — teinte, contraste, grain, fond — PAS sa
geometrie, qui est fausse (11 barreaux au lieu de 15, arche inventee sur le
cote long). On copie sa lumiere, pas son dessin.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\boucle_photo_lit.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, os, json, bpy
from mathutils import Vector
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import module_lit as M

ROOT = r"D:\laragon\www\montsorri-tower"
TEX = os.path.join(ROOT, "textures")
OUT = os.path.join(ROOT, "boucle_photo")
CIBLE = os.path.join(ROOT, "visuals_lit_final", "produit_master.png")
os.makedirs(OUT, exist_ok=True)
scn = bpy.context.scene

ITER_MAX = 10
SAMPLES_BOUCLE = 110        # la teinte et le contraste convergent bien avant
SAMPLES_FINAL = 400         # le bruit residuel, lui, demande des samples
RES_BOUCLE = 1024   # meme taille que la cible : sinon le grain n'est pas comparable

# --- parametres ajustables, et leurs bornes -------------------------------
P = {"face_r": 0.9605, "face_g": 0.6526, "face_b": 0.3558,
     "edge_r": 0.9207, "edge_g": 0.5758, "edge_b": 0.3016,
     "key": 2.33e6, "hdri": 0.9585, "normal": 0.5851,
     "sol": 0.90, "fond_haut": 0.9651, "expo": -0.3488,
     "tex_scale": 0.0023, "key_size": 3000.0,
     # Courbe en S a l'etalonnage. C'est LE levier qui manquait : le
     # cyclorama blanc renvoie de la lumiere partout et remplit les ombres,
     # si bien que le contraste plafonnait a 0,17 pour 0,244 vises, quelle
     # que soit la lampe. Tous les packshots passent par une courbe — l'image
     # cible aussi. On etalonne, on ne truque pas la geometrie.
     "contraste": 0.0}
BORNES = {"face_r": (0.55, 1.00), "face_g": (0.40, 0.95), "face_b": (0.18, 0.80),
          "edge_r": (0.45, 1.00), "edge_g": (0.30, 0.90), "edge_b": (0.12, 0.75),
          "key": (3.0e5, 2.0e7), "hdri": (0.25, 2.00), "normal": (0.10, 2.00),
          "sol": (0.30, 1.00), "fond_haut": (0.45, 1.00),
          "expo": (-1.60, 0.90), "tex_scale": (0.0006, 0.0120),
          "key_size": (250.0, 7000.0), "contraste": (0.0, 0.20)}


def borner(cle, v):
    lo, hi = BORNES[cle]
    return max(lo, min(hi, v))


# =====================================================================
# MESURES
# =====================================================================
# On IMPORTE metriques_rendu au lieu de le reecrire : la premiere version
# portait le calcul en numpy dans Blender et donnait des valeurs franchement
# differentes sur la MEME image cible (bois 230/210/184 contre 213/185/152,
# grad -253 contre +7). Deux implementations d'une mesure, c'est une de trop :
# on ne sait plus laquelle ment. PIL est disponible dans Blender, on s'en sert.
import importlib
import metriques_rendu as MR
# Blender garde les modules en cache d'un exec a l'autre : sans ce reload, on
# edite la mesure et la boucle continue d'utiliser l'ancienne version.
importlib.reload(MR)
def mesurer_fichier(chemin):
    m = MR.mesures(chemin)
    return {"fond": m["fond_rgb"], "grad": m["fond_grad"],
            "bois": m["bois_rgb"], "lum": m["bois_lum"],
            "ecart": m["bois_cv"], "grain": m["bois_grain_rel"],
            "sat": m["bois_sat"], "sat_disp": m["bois_sat_disp"],
            "couv": m["couverture"]}


# =====================================================================
# SCENE
# =====================================================================
def img(nom):
    return bpy.data.images.get(nom) or bpy.data.images.load(
        os.path.join(TEX, nom))


MAPS = {"diffuse": img("plywood_diff.jpg"), "normal": img("plywood_nor_gl.jpg"),
        "rough": img("plywood_rough.jpg")}
BUILD = os.path.join(ROOT, "build_lit.py")


def construire():
    exec(compile(open(BUILD, encoding="utf-8").read(), BUILD, "exec"),
         {"__name__": "__main__", "__file__": BUILD})


def habiller():
    for m in list(bpy.data.materials):
        if m.name.startswith("PlyBoucle_"):
            bpy.data.materials.remove(m)
    ply = {a: K.plywood_material(
        "PlyBoucle_" + a, thickness_axis=a, maps=MAPS, thickness=M.EPAISSEUR,
        plies=13, face_color=(P["face_r"], P["face_g"], P["face_b"]),
        edge_color=(P["edge_r"], P["edge_g"], P["edge_b"]),
        scale=P["tex_scale"], rough_range=(0.30, 0.52),
        normal_strength=P["normal"]) for a in "XYZ"}
    for o in [x for x in bpy.data.objects
              if x.type == 'MESH' and x.name.startswith("LIT_P")]:
        a = ('X' if "Tete" in o.name
             else 'Y' if ("Barriere" in o.name or "Haut" in o.name) else 'Z')
        o.data.materials.clear()
        o.data.materials.append(ply[a])
        if not any(md.type == 'BEVEL' for md in o.modifiers):
            b = o.modifiers.new("Bevel_photo", 'BEVEL')
            b.width, b.segments, b.limit_method = 0.9, 3, 'ANGLE'
            b.angle_limit = 0.52


def fond_cyclo():
    """Cyclorama a CONGE : sol et mur raccordes par un arc, comme en studio.

    Un sol et un mur bout a bout laissent une ligne d'horizon nette en plein
    milieu du cadre — l'image cible n'en a aucune, son fond est un degrade
    continu. Le conge supprime l'arete : il n'y a plus de jonction a voir.
    """
    import bmesh, math as _m
    cx, cy = M.HORS_L / 2.0, M.HORS_P / 2.0
    X0, X1 = cx - 16000.0, cx + 16000.0
    Y0, R, H = cy + 2600.0, 2600.0, 13000.0

    profil = [(cy - 9000.0, 0.0), (Y0, 0.0)]
    for k in range(1, 19):                      # arc de 90 degres
        a = _m.pi / 2.0 * k / 18.0
        profil.append((Y0 + R * _m.sin(a), R * (1.0 - _m.cos(a))))
    profil.append((Y0 + R, H))

    ob = bpy.data.objects.get("CYCLO_boucle")
    if ob is not None:
        bpy.data.objects.remove(ob, do_unlink=True)
    me = bpy.data.meshes.new("CYCLO_boucle")
    bm = bmesh.new()
    bas = [bm.verts.new((X0, y, z)) for y, z in profil]
    haut = [bm.verts.new((X1, y, z)) for y, z in profil]
    for i in range(len(profil) - 1):
        bm.faces.new((bas[i], bas[i + 1], haut[i + 1], haut[i]))
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("CYCLO_boucle", me)
    bpy.context.scene.collection.objects.link(ob)
    # lissage : sans lui les 18 facettes de l'arc se lisent comme des bandes
    for f in me.polygons:
        f.use_smooth = True

    nom = "Cyclo_boucle"
    mat = bpy.data.materials.get(nom)
    if mat is None:
        mat = bpy.data.materials.new(nom)
        mat.use_nodes = True
        nt = mat.node_tree
        bsdf = nt.nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = 0.62
        coord = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        mapr = nt.nodes.new('ShaderNodeMapRange')
        mapr.inputs['From Min'].default_value = 0.0
        mapr.inputs['From Max'].default_value = H * 0.55
        mix = nt.nodes.new('ShaderNodeMixRGB')
        mix.name = "CYCLO_MIX"
        nt.links.new(coord.outputs['Object'], sep.inputs['Vector'])
        nt.links.new(sep.outputs['Z'], mapr.inputs['Value'])
        nt.links.new(mapr.outputs['Result'], mix.inputs['Fac'])
        nt.links.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    mix = mat.node_tree.nodes["CYCLO_MIX"]
    b, h = P["sol"], P["fond_haut"]
    # le fond de la cible est CHAUD (242,234,222), pas gris : on garde ce biais
    mix.inputs[1].default_value = (b, b * 0.972, b * 0.925, 1.0)
    mix.inputs[2].default_value = (h, h * 0.972, h * 0.925, 1.0)
    ob.data.materials.append(mat)
    for vieux in ("SOL_boucle", "MUR_boucle"):
        o = bpy.data.objects.get(vieux)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)


def lumiere():
    if not any(i.name.lower().endswith('.hdr') for i in bpy.data.images):
        bpy.data.images.load(os.path.join(ROOT, "brown_photostudio_02_4k.hdr"))
    if scn.world is None:
        scn.world = bpy.data.worlds.new("World")
    w = scn.world
    w.use_nodes = True
    for nd in list(w.node_tree.nodes):
        w.node_tree.nodes.remove(nd)
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    on = w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(bg.outputs['Background'], on.inputs['Surface'])
    K.world_hdri(strength=P["hdri"], rotation_z=-35.0)

    key = bpy.data.objects.get("KEY_boucle")
    if key is None:
        key = bpy.data.objects.new("KEY_boucle",
                                   bpy.data.lights.new("KEY_boucle", 'AREA'))
        scn.collection.objects.link(key)
    # la TAILLE de la source fait la durete de l'ombre, et donc le contraste.
    # A 3200 mm les ombres sont si douces que rien ne se creuse.
    key.data.size, key.data.energy = P["key_size"], P["key"]
    K.aim_camera(key, (2600.0, -2600.0, 2700.0),
                 (M.HORS_L / 2.0, M.HORS_P / 2.0, 450.0))


def decor_et_lumiere():
    fond_cyclo()
    lumiere()


cam = bpy.data.objects.get("CAM_boucle")
if cam is None:
    cam = bpy.data.objects.new("CAM_boucle", bpy.data.cameras.new("CAM_boucle"))
    scn.collection.objects.link(cam)
scn.camera = cam
cam.data.clip_start, cam.data.clip_end = 10.0, 60000.0


def rendre(fichier, samples, res):
    scn.render.engine = 'CYCLES'
    scn.cycles.samples = samples
    scn.cycles.use_denoising = True
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = 'OPTIX'
        for d in cp.get_devices_for_type('OPTIX'):
            d.use = 'CPU' not in d.name.upper()
        scn.cycles.device = 'GPU'
    except Exception:
        pass
    scn.view_settings.view_transform = 'Standard'
    scn.view_settings.look = 'None'
    scn.view_settings.exposure = P["expo"]
    # courbe en S : on descend le point bas et on remonte le point haut
    c = P["contraste"]
    scn.view_settings.use_curve_mapping = c > 0.001
    if c > 0.001:
        cm = scn.view_settings.curve_mapping
        crv = cm.curves[3]
        while len(crv.points) > 2:
            crv.points.remove(crv.points[1])
        crv.points[0].location = (0.0, 0.0)
        crv.points[1].location = (1.0, 1.0)
        crv.points.new(0.25, max(0.0, 0.25 - c * 0.45))
        crv.points.new(0.75, min(1.0, 0.75 + c * 0.28))
        cm.update()
    scn.render.film_transparent = False
    scn.render.resolution_x = scn.render.resolution_y = res
    cam.data.type, cam.data.lens = 'PERSP', 80.0
    c = Vector((M.HORS_L / 2.0, M.HORS_P / 2.0, M.HAUTEUR / 2.0))
    K.aim_camera(cam, c + Vector((1.6, -2.0, 1.05)).normalized()
                 * (1800.0 * 80.0 / 36.0), c)
    scn.render.filepath = os.path.join(OUT, fichier)
    bpy.ops.render.render(write_still=True)
    return os.path.join(OUT, fichier)


# =====================================================================
# BOUCLE
# =====================================================================
def ecart_struct(m, cib):
    """Le contraste, le grain et le fond — SANS la couleur.

    Le pas structurel doit se juger la-dessus seulement. Juge sur l'ecart
    total, il etait puni chaque fois que la couleur oscillait, et le contraste
    restait fige a 32 pendant quatorze iterations.
    """
    return (abs(m["ecart"] - cib["ecart"]) / max(cib["ecart"], 1e-6)
            + abs(m["grain"] - cib["grain"]) / max(cib["grain"], 1e-6)
            + abs(m["grad"] - cib["grad"]) / 25.0
            + abs(m["sat"] - cib["sat"]) / max(cib["sat"], 1e-6) * 2.0
            + abs(m["sat_disp"] - cib["sat_disp"]) / max(cib["sat_disp"], 1e-6))


def ecart_total(m, cib):
    """Une seule note, pour savoir si on progresse. Chaque terme est
    normalise par la valeur cible, sinon la luminance ecrase tout."""
    t = 0.0
    for i in range(3):
        t += abs(m["bois"][i] - cib["bois"][i]) / 255.0 * 1.4
    t += abs(m["ecart"] - cib["ecart"]) / max(cib["ecart"], 1e-6)
    t += abs(m["grain"] - cib["grain"]) / max(cib["grain"], 1e-6)
    t += abs(m["grad"] - cib["grad"]) / 25.0
    # la saturation compte double : c'est elle qui trahit une image truquee
    t += abs(m["sat"] - cib["sat"]) / max(cib["sat"], 1e-6) * 2.0
    t += abs(m["sat_disp"] - cib["sat_disp"]) / max(cib["sat_disp"], 1e-6)
    t += abs(m["lum"] - cib["lum"]) / 255.0 * 2.0
    return t


def corriger(m, cib, pas=1.0):
    """Chaque mesure pilote UN parametre.

    Deux familles, traitees differemment :

    * la COULEUR et l'EXPOSITION se corrigent de facon MULTIPLICATIVE. Le bois
      rendu est en gros la couleur de base fois l'eclairage : viser
      face_r * (cible / mesure) tombe juste en une ou deux passes. Elles
      ignorent le pas adaptatif, sinon on les gele alors qu'elles convergeaient.
    * le CONTRASTE, le GRAIN et le FOND sont structurels et bruites : gain
      proportionnel, et c'est eux seuls que le pas adaptatif ralentit.
    """
    # --- couleur : multiplicatif, borne pour ne pas partir en vrille
    for i, (cf, ce) in enumerate((("face_r", "edge_r"), ("face_g", "edge_g"),
                                  ("face_b", "edge_b"))):
        if m["bois"][i] > 1.0:
            r = max(0.75, min(1.33, cib["bois"][i] / m["bois"][i]))
            P[cf] = borner(cf, P[cf] * r)
            P[ce] = borner(ce, P[ce] * r)

    # --- exposition : en stops, la mesure est une luminance
    if m["lum"] > 1.0:
        import math as _m
        P["expo"] = borner("expo", P["expo"]
                           + 0.75 * _m.log2(cib["lum"] / m["lum"]))

    # --- contraste : la KEY creuse, sa TAILLE durcit, l'HDRI remplit
    rc = (cib["ecart"] - m["ecart"]) / max(cib["ecart"], 1e-6)
    P["key"] = borner("key", P["key"] * (1.0 + rc * 1.10 * pas))
    P["hdri"] = borner("hdri", P["hdri"] * (1.0 - rc * 0.80 * pas))
    P["key_size"] = borner("key_size", P["key_size"] * (1.0 - rc * 0.40 * pas))
    # la courbe agit directement et sans effet de bord sur la teinte
    P["contraste"] = borner("contraste", P["contraste"] + rc * 0.55 * pas)

    # --- grain : force du relief ET finesse de la texture
    rg = (cib["grain"] - m["grain"]) / max(cib["grain"], 1e-6)
    P["normal"] = borner("normal", P["normal"] * (1.0 + rg * 1.10 * pas))
    P["tex_scale"] = borner("tex_scale", P["tex_scale"] * (1.0 + rg * 0.90 * pas))

    # --- degrade du fond : on tire le HAUT ; des qu'il sature, on descend le BAS
    dgr = cib["grad"] - m["grad"]
    if P["fond_haut"] > 0.97 and dgr > 0.0:
        P["sol"] = borner("sol", P["sol"] - dgr * 0.0300 * pas)
    else:
        P["fond_haut"] = borner("fond_haut",
                                P["fond_haut"] + dgr * 0.0045 * pas)


if __name__ == "__main__":
    cib = mesurer_fichier(CIBLE)
    print("CIBLE  bois(%3.0f,%3.0f,%3.0f) lum%6.1f cv%7.4f grain%7.4f "
          "grad%+6.1f" % (cib["bois"][0], cib["bois"][1], cib["bois"][2],
                          cib["lum"], cib["ecart"], cib["grain"], cib["grad"]))
    construire()
    journal, best, best_p, pas = [], None, None, 1.0
    best_s, best_ps = None, dict(P)
    for it in range(1, ITER_MAX + 1):
        habiller()
        decor_et_lumiere()
        f = rendre("iter_%02d.png" % it, SAMPLES_BOUCLE, RES_BOUCLE)
        m = mesurer_fichier(f)
        e = ecart_total(m, cib)
        print("it%02d   bois(%3.0f,%3.0f,%3.0f) lum%6.1f cv%7.4f grain%7.4f "
              "grad%+6.1f  -> ECART %.4f"
              % (it, m["bois"][0], m["bois"][1], m["bois"][2], m["lum"],
                 m["ecart"], m["grain"], m["grad"], e))
        journal.append({"iter": it, "ecart": e, "params": dict(P)})
        if best is None or e < best:
            best, best_p = e, dict(P)
        if e < 0.35:
            print("       convergence atteinte")
            break
        es = ecart_struct(m, cib)
        if best_s is None or es < best_s:
            best_s, pas = es, min(2.5, pas * 1.35)     # ca marche : on accelere
        else:
            pas = max(0.20, pas * 0.65)
            for k in ("key", "hdri", "key_size", "normal", "tex_scale",
                      "sol", "fond_haut"):
                P[k] = best_ps[k]
            print("       struct remonte (%.3f) -> pas %.2f" % (es, pas))
        if best_s is not None and es <= best_s:
            best_ps = dict(P)
        corriger(m, cib, pas)

    P.update(best_p)
    print("\nMEILLEUR ecart %.4f" % best)
    for k in sorted(P):
        print("   %-8s %s" % (k, round(P[k], 4) if P[k] < 1000 else "%.3g" % P[k]))
    habiller()
    decor_et_lumiere()
    rendre("final.png", SAMPLES_FINAL, 1500)
    with open(os.path.join(OUT, "journal.json"), "w", encoding="utf-8") as fh:
        json.dump({"cible": {k: (list(v) if hasattr(v, "tolist") else v)
                             for k, v in cib.items()},
                   "meilleur": best, "params": P, "journal": journal},
                  fh, indent=2, default=float)
    print("final.png ecrit")
