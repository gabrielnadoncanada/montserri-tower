# -*- coding: utf-8 -*-
"""
Studio photo GENERIQUE pour un produit en panneaux — valable pour n'importe
quel module, sans reglage manuel.

Pourquoi ce module existe
-------------------------
Les premiers packshots reglaient des POSITIONS ABSOLUES : lampe a (-1500,
-2200, 2600), champ 1080, exposition -0,05. Ces nombres ne veulent rien dire
pour un autre produit — un marchepied de 300 mm et un lit de 1400 mm ne
peuvent pas partager une lampe placee a 2,6 m. Chaque produit repartait donc
de zero, et chaque reglage etait du tatonnement.

Ici tout est exprime **relativement a la boite englobante du produit et a la
direction de vue**. On demande une vue, on obtient une image exposee juste,
quel que soit le produit, sa taille ou sa couleur.

Les quatre piegess que ce module resout une fois pour toutes
------------------------------------------------------------
1. ECHELLE. Cycles fait sa photometrie comme si les unites etaient des metres.
   En scene millimetrique, une lampe a 3 000 unites est a 3 km : 2,6e6 W n'y
   changent l'image que de 0,4 sur 255. L'energie est donc CALCULEE a partir
   de la distance (P = E x 4 pi d2), jamais saisie a la main.
2. CAVITES. Une tour, un lit, une etagere sont des boites : l'interieur est
   dans l'ombre de ses propres parois, et aucune lampe exterieure ne l'atteint.
   Un panneau de remplissage place dans l'axe de vue, a hauteur de l'ouverture,
   fait ce que fait le reflecteur d'un photographe.
3. FOND. Un sol infini eclaire par une lampe n'est clair qu'en son centre et
   ramene un degrade. Le fond vient du World (vu par la camera seule) et le sol
   n'est qu'un capteur d'ombre.
4. EXPOSITION. Un produit clair et un produit fonce n'ont pas la meme
   luminance a eclairage egal. On rend une vignette, on MESURE, on corrige.
   Deux iterations suffisent et le resultat ne depend plus de l'operateur.
"""
import math
import os

import bpy
from mathutils import Vector

import cnc_kit as K

__all__ = ["studio", "prise_de_vue", "equilibrer_exposition",
           "isoler_collection_produit", "nettoyer_studio", "PRESETS"]


def _srgb8_vers_lineaire(couleur):
    """Convertit une couleur visuelle sRGB 8 bits en valeurs Blender."""
    if len(couleur) != 3:
        raise ValueError("Une couleur sRGB doit contenir trois canaux")
    resultat = []
    for canal in couleur:
        c = max(0.0, min(255.0, float(canal))) / 255.0
        resultat.append(
            c / 12.92 if c <= 0.04045
            else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(resultat)


def _couleur_preset(preset, cle_srgb, cle_lineaire, defaut):
    """Lit une couleur de preset avec une convention explicite."""
    if cle_srgb in preset:
        return _srgb8_vers_lineaire(preset[cle_srgb])
    return preset.get(cle_lineaire, defaut)


def isoler_collection_produit(collection):
    """Rend visible un seul produit et masque les anciens meshes de la scene.

    Blender conserve volontiers les collections d'un rendu precedent. Cette
    fonction isole par appartenance a une collection, jamais par une liste de
    noms de pieces. Les lampes et cameras ne sont pas touchees; le studio peut
    donc etre construit apres l'isolation.
    """
    coll = (bpy.data.collections.get(collection)
            if isinstance(collection, str) else collection)
    if coll is None:
        raise KeyError("Collection produit absente : %s" % collection)
    garder = set(coll.all_objects)
    for objet in bpy.data.objects:
        if objet.type == 'MESH':
            objet.hide_render = objet not in garder
    return list(garder)


def nettoyer_studio():
    """Supprime les anciens studios avant de monter la prise suivante."""
    prefixes = ("STUDIO_", "SOL_")
    scn = bpy.context.scene
    groupe_actif = scn.compositing_node_group
    if (groupe_actif is not None and
            groupe_actif.name.startswith("STUDIO_compositeur_ombre")):
        scn.compositing_node_group = None
    for groupe in list(bpy.data.node_groups):
        if (groupe.bl_idname == 'CompositorNodeTree' and
                groupe.name.startswith("STUDIO_compositeur_ombre")):
            bpy.data.node_groups.remove(groupe)
    for objet in list(bpy.data.objects):
        # Le studio devient l'unique proprietaire des cameras et lumieres.
        # Nettoyer par nom ratait Key, Fill et Rim sans suffixe, qui restaient
        # actives et rendaient le resultat dependant de la prise precedente.
        if objet.type in {'LIGHT', 'CAMERA'} or objet.name.startswith(prefixes):
            bpy.data.objects.remove(objet, do_unlink=True)


# Chaque preset dit COMMENT eclairer, jamais OU : les distances sont des
# multiples du rayon du produit, les puissances des irradiances.
PRESETS = {
    # packshot de catalogue : focale longue, lumiere haute et douce
    "packshot": dict(lens=110.0, remplissage=0.86, elev=48.0, azim=-34.0,
                     key_dist=2.1, key_taille=1.70, key_irr=0.50,
                     hdri_offset=93.5,
                     view_transform="Standard",
                     fill_ratio=0.21, fill_ombres=False,
                     ambient_ratio=0.32,
                     ambient_taille=2.8,
                     ambient_srgb=(255, 252, 248),
                     top_ratio=3.00,
                     top_dist_ratio=0.95,
                     top_taille=1.60,
                     top_srgb=(255, 252, 248),
                     ouverture_ratio=1.15,
                     ouverture_dist_ratio=0.95,
                     ouverture_largeur=1.90,
                     ouverture_hauteur=1.90,
                     ouverture_z_ratio=0.20,
                     ouverture_cible_z_ratio=-0.04,
                     ouverture_srgb=(255, 252, 248),
                     fond_srgb=(250, 243, 235), fond_force=1.0,
                     ombre_opacite=1.0,
                     cible_lum=188.0, cible_mediane=188.0,
                     hautes_lum=230.0,
                     percentile_hautes=0.98, hdri=0.55),
    # trois-quarts plus contraste, pour les visuels de page
    "editorial": dict(lens=85.0, remplissage=0.82, elev=34.0, azim=-42.0,
                      key_dist=1.9, key_taille=0.70, key_irr=0.85,
                      hdri_offset=93.5,
                      fill_ratio=0.18, ouverture_ratio=0.16,
                      ouverture_srgb=(255, 252, 248),
                      ambient_srgb=(255, 252, 248),
                      fond_srgb=(250, 243, 235), fond_force=1.0,
                      cible_lum=178.0, hautes_lum=242.0,
                      percentile_hautes=0.98, hdri=0.45),
    # gros plan sur un detail : lumiere rasante, elle revele le relief
    "macro": dict(lens=120.0, remplissage=0.92, elev=26.0, azim=-52.0,
                  key_dist=1.7, key_taille=0.55, key_irr=0.95,
                  hdri_offset=93.5,
                  fill_ratio=0.22, ouverture_ratio=0.10,
                  ouverture_srgb=(255, 252, 248),
                  ambient_srgb=(255, 252, 248),
                  fond_srgb=(250, 243, 235), fond_force=1.0,
                  cible_lum=182.0, hautes_lum=244.0,
                  percentile_hautes=0.98, hdri=0.40),
}


def _mesurer_produit(chemin, seuil=16):
    """Luminance moyenne des pixels du PRODUIT, fond exclu.

    Le fond est estime sur les quatre coins. Ne jamais mesurer la moyenne de
    l'image entiere : sur un packshot le fond occupe la moitie du cadre et la
    'luminance du produit' devient celle du fond.
    """
    try:
        from PIL import Image, ImageStat
    except ImportError:
        return None
    im = Image.open(chemin).convert("RGB")
    im.thumbnail((420, 420))
    px, (w, h) = im.load(), im.size
    c = max(3, int(w * 0.06))
    coins = []
    for x0, y0 in ((0, 0), (w - c, 0), (0, h - c), (w - c, h - c)):
        coins.append(ImageStat.Stat(im.crop((x0, y0, x0 + c, y0 + c))).mean)
    fond = [sum(v[i] for v in coins) / 4.0 for i in range(3)]
    tot, n = 0.0, 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = px[x, y]
            if abs(r - fond[0]) + abs(g - fond[1]) + abs(b - fond[2]) > seuil:
                tot += (r + g + b) / 3.0
                n += 1
    return (tot / n) if n else None


def _mesurer_sonde_masque(chemin_rgb, chemin_masque, percentile=0.98):
    """Mesure le rendu opaque avec la silhouette alpha du produit.

    Blender 5.1 ne donne pas les memes valeurs RGB avec ``film_transparent``.
    On mesure donc le vrai rendu opaque et on n'utilise le rendu transparent
    que comme masque geometrique.
    """
    try:
        from PIL import Image
    except ImportError:
        return None
    im = Image.open(chemin_rgb).convert("RGB")
    masque = Image.open(chemin_masque).convert("RGBA")
    if masque.size != im.size:
        return None
    valeurs = []
    for (r, g, b), (_, _, _, a) in zip(im.getdata(), masque.getdata()):
        if a >= 250:
            valeurs.append(0.2126 * r + 0.7152 * g + 0.0722 * b)
    if not valeurs:
        return None
    valeurs.sort()
    i = min(len(valeurs) - 1,
            max(0, int(round((len(valeurs) - 1) * percentile))))
    milieu = valeurs[len(valeurs) // 2]
    return dict(moyenne=sum(valeurs) / len(valeurs),
                mediane=milieu, haute=valeurs[i], pixels=len(valeurs))


def equilibrer_exposition(chemin_temp, cible_lum=188.0, hautes_lum=242.0,
                          percentile_hautes=0.98, passes=2, taille=360,
                          samples=48, tolerance=2.5, objets=None,
                          cible_mediane=None):
    """Regle l'exposition sur le produit seul et protege les hautes lumieres.

    La sonde est rendue sur fond transparent, capteurs d'ombre masques. La
    correction vise la luminance moyenne, mais elle est bornee pour que le
    percentile choisi ne depasse pas ``hautes_lum``. Une surface interieure
    ne peut donc plus etre brulee pour sauver une moyenne globale.
    """
    scn = bpy.context.scene
    memo = dict(samples=scn.cycles.samples,
                res_x=scn.render.resolution_x,
                res_y=scn.render.resolution_y,
                percentage=scn.render.resolution_percentage,
                transparent=scn.render.film_transparent,
                format=scn.render.image_settings.file_format,
                mode=scn.render.image_settings.color_mode,
                filepath=scn.render.filepath,
                compositeur=scn.compositing_node_group)
    cibles = list(objets or [o for o in bpy.data.objects
                             if o.type == 'MESH' and not o.hide_render
                             and not getattr(o, "is_shadow_catcher", False)
                             and not o.name.startswith(("STUDIO_", "SOL"))])
    cibles_noms = {o.name_full for o in cibles}
    hors_cibles = [(o, o.hide_render) for o in bpy.data.objects
                   if o.type == 'MESH' and o.name_full not in cibles_noms]
    chemin_base, _ = os.path.splitext(chemin_temp)
    chemin_rgb = chemin_base + "_rgb.png"
    chemin_masque = chemin_base + "_masque.png"
    journal = []
    try:
        # Le masque d'exposition doit lire les vraies passes du rendu, pas
        # l'image deja composee sur le fond graphique.
        scn.compositing_node_group = None
        scn.cycles.samples = samples
        scn.render.resolution_x = scn.render.resolution_y = taille
        scn.render.resolution_percentage = 100
        scn.render.image_settings.file_format = 'PNG'
        scn.render.image_settings.color_mode = 'RGBA'

        for _ in range(passes):
            # Vraies couleurs : meme fond et meme composition que le final.
            scn.render.film_transparent = False
            scn.cycles.samples = samples
            scn.render.filepath = chemin_rgb
            bpy.ops.render.render(write_still=True)

            # Silhouette : fond transparent, seuls les objets cibles visibles.
            scn.render.film_transparent = True
            scn.cycles.samples = 1
            for o, _ in hors_cibles:
                o.hide_render = True
            scn.render.filepath = chemin_masque
            bpy.ops.render.render(write_still=True)
            for o, etat in hors_cibles:
                o.hide_render = etat

            m = _mesurer_sonde_masque(
                chemin_rgb, chemin_masque, percentile_hautes)
            if m is None:
                break
            mesure_cible = (m["mediane"] if cible_mediane is not None
                            else m["moyenne"])
            valeur_cible = (cible_mediane if cible_mediane is not None
                            else cible_lum)
            corr_moy = math.log2(max(valeur_cible, 1.0)
                                 / max(mesure_cible, 1.0))
            corr_haut = math.log2(max(hautes_lum, 1.0)
                                  / max(m["haute"], 1.0))
            correction = min(corr_moy, corr_haut)
            journal.append(dict(
                moyenne=round(m["moyenne"], 1),
                mediane=round(m["mediane"], 1),
                haute=round(m["haute"], 1),
                correction=round(correction, 3),
                exposition=round(scn.view_settings.exposure, 3)))
            if (abs(corr_moy) <= 0.02
                    and m["haute"] <= hautes_lum + tolerance):
                break
            scn.view_settings.exposure += correction
    finally:
        scn.cycles.samples = memo["samples"]
        scn.render.resolution_x = memo["res_x"]
        scn.render.resolution_y = memo["res_y"]
        scn.render.resolution_percentage = memo["percentage"]
        scn.render.film_transparent = memo["transparent"]
        scn.render.image_settings.file_format = memo["format"]
        scn.render.image_settings.color_mode = memo["mode"]
        scn.render.filepath = memo["filepath"]
        scn.compositing_node_group = memo["compositeur"]
        for o, etat in hors_cibles:
            o.hide_render = etat
        for chemin in (chemin_temp, chemin_rgb, chemin_masque):
            try:
                os.remove(chemin)
            except OSError:
                pass
    return journal


def _energie(irradiance, distance):
    """Puissance a donner a une lampe pour une irradiance voulue.

    C'est la ligne qui rend le module insensible a l'echelle : la meme
    irradiance donne la meme image, que le produit fasse 300 mm ou 1 400 mm.
    """
    return irradiance * 4.0 * math.pi * distance * distance


def _lampe(nom, taille):
    ob = bpy.data.objects.get(nom)
    if ob is None:
        d = bpy.data.lights.new(nom, 'AREA')
        ob = bpy.data.objects.new(nom, d)
        bpy.context.scene.collection.objects.link(ob)
    ob.data.size = taille
    return ob


FOND_APLAT = "STUDIO_fond_aplat"
COMPOSITEUR_OMBRE = "STUDIO_compositeur_ombre"
COMPOSITEUR_FOND = "STUDIO_comp_fond"


def _fond_uniforme(couleur, hdri_force, force=1.0, rotation_z=0.0):
    """
    Fond de studio : aplat pour la camera, HDRI pour l'eclairage.

    Le montage est reconstruit a chaque appel APRES nettoyage. Sans ce
    nettoyage les noeuds s'empilent — 17 apres trois produits — et on finit
    par ne plus savoir lequel alimente la sortie.
    """
    scn = bpy.context.scene
    if scn.world is None:
        scn.world = bpy.data.worlds.new("World")
    w = scn.world
    K.world_hdri(strength=hdri_force, rotation_z=rotation_z)
    nt = w.node_tree
    for n in list(nt.nodes):
        if n.type in ('LIGHT_PATH', 'MIX_SHADER') or n.name == FOND_APLAT:
            nt.nodes.remove(n)
    sortie = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    hdri = next((n for n in nt.nodes
                 if n.type == 'BACKGROUND' and n.inputs['Color'].is_linked),
                None)
    if hdri is None:
        return None
    aplat = nt.nodes.new('ShaderNodeBackground')
    aplat.name = aplat.label = FOND_APLAT
    aplat.inputs['Color'].default_value = (*couleur, 1.0)
    aplat.inputs['Strength'].default_value = force
    aplat["studio_force"] = force
    chemin = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(chemin.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(hdri.outputs['Background'], mix.inputs[1])
    nt.links.new(aplat.outputs['Background'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], sortie.inputs['Surface'])
    return aplat


def _compositeur_ombre(couleur_fond, opacite=1.0):
    """Compose une ombre reglable sur un fond uni, sans plan visible.

    Le Shadow Catcher natif fournit une opacite en niveaux de gris. Le
    Combined est rendu sur fond transparent, puis pose sur le fond graphique.
    L'opacite reste un choix de preset et ne depend d'aucun produit.
    """
    scn = bpy.context.scene
    calque = scn.view_layers[0]
    calque.cycles.use_pass_shadow_catcher = True
    calque.update_render_passes()

    ancien = bpy.data.node_groups.get(COMPOSITEUR_OMBRE)
    if ancien is not None:
        if scn.compositing_node_group == ancien:
            scn.compositing_node_group = None
        bpy.data.node_groups.remove(ancien)

    groupe = bpy.data.node_groups.new(
        COMPOSITEUR_OMBRE, 'CompositorNodeTree')
    groupe.interface.new_socket(
        name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n, l = groupe.nodes, groupe.links
    rendu = n.new('CompositorNodeRLayers')

    fond = n.new('CompositorNodeRGB')
    fond.name = fond.label = COMPOSITEUR_FOND
    fond.outputs['Color'].default_value = (*couleur_fond, 1.0)
    fond["studio_couleur"] = list(couleur_fond)

    inverse = n.new('CompositorNodeInvert')
    l.new(rendu.outputs['Shadow Catcher'], inverse.inputs['Color'])
    noir = n.new('CompositorNodeRGB')
    noir.outputs['Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    alpha_ombre = n.new('CompositorNodeSetAlpha')
    l.new(noir.outputs['Color'], alpha_ombre.inputs['Image'])
    l.new(inverse.outputs['Color'], alpha_ombre.inputs['Alpha'])

    ombre = n.new('CompositorNodeAlphaOver')
    ombre.inputs['Factor'].default_value = max(
        0.0, min(1.0, float(opacite)))
    l.new(fond.outputs['Color'], ombre.inputs['Background'])
    l.new(alpha_ombre.outputs['Image'], ombre.inputs['Foreground'])

    premier_plan = n.new('CompositorNodeAlphaOver')
    premier_plan.inputs['Factor'].default_value = 1.0
    l.new(ombre.outputs['Image'], premier_plan.inputs['Background'])
    l.new(rendu.outputs['Image'], premier_plan.inputs['Foreground'])

    sortie = n.new('NodeGroupOutput')
    l.new(premier_plan.outputs['Image'], sortie.inputs['Image'])
    scn.compositing_node_group = groupe
    return groupe


def _compenser_fond():
    """
    Annule l'effet de l'exposition sur le FOND seulement.

    Le fond est un choix graphique, pas une consequence de l'eclairage : il
    doit rester identique d'un produit a l'autre. Or l'auto-exposition, qui
    vise la luminance du PRODUIT, l'assombrit au passage — un produit fonce
    fait remonter l'exposition et eclaircit le fond, et inversement. Le
    montage « Is Camera Ray » permet de decoupler les deux : on multiplie la
    force de l'aplat par 2^-E.
    """
    scn = bpy.context.scene
    w = scn.world
    if w is None or not w.use_nodes:
        return
    aplat = w.node_tree.nodes.get(FOND_APLAT)
    if aplat is not None:
        aplat.inputs['Strength'].default_value = (
            aplat.get("studio_force", 1.0)
            * 2.0 ** (-scn.view_settings.exposure))
    groupe = scn.compositing_node_group
    if (groupe is not None and
            groupe.name.startswith(COMPOSITEUR_OMBRE)):
        fond_comp = groupe.nodes.get(COMPOSITEUR_FOND)
        if fond_comp is not None:
            couleur = fond_comp.get("studio_couleur")
            if couleur is not None:
                gain = 2.0 ** (-scn.view_settings.exposure)
                fond_comp.outputs['Color'].default_value = (
                    float(couleur[0]) * gain,
                    float(couleur[1]) * gain,
                    float(couleur[2]) * gain,
                    1.0)


def _capteur_ombre(centre, rayon, facteur=10.0):
    """
    Capteur d'ombre limite a l'empreinte utile.

    A 60 fois le rayon, le sol remplit tout le cadre : son occlusion ambiante
    grise alors le fond entier — 230 mesure au lieu des 250 voulus — alors
    qu'on croit regarder le World. Dix fois le rayon couvre les cadrages
    trois-quarts larges sans laisser apparaitre le bord du capteur.
    """
    sol = bpy.data.objects.get("STUDIO_sol")
    if sol is None:
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0.0, 0.0, 0.0))
        sol = bpy.context.active_object
        sol.name = "STUDIO_sol"
    sol.scale = (rayon * facteur,) * 3
    sol.location = (centre.x, centre.y, 0.0)
    sol.is_shadow_catcher = True
    return sol


def studio(objets=None, direction=(-1.4, -2.0, 0.75), preset="packshot",
           fond=(0.98, 0.945, 0.90), exclure=("STUDIO_", "SOL", "CAM", "KEY",
                                              "FILL", "OUV"),
           samples=256):
    """
    Monte un studio complet autour du produit et rend la camera prete.

    Retourne un dict decrivant la scene (centre, rayon, lampes, camera) —
    utile pour enchainer plusieurs prises sans tout reconstruire.
    """
    scn = bpy.context.scene
    P = dict(PRESETS[preset])
    nettoyer_studio()

    # bounds_of renvoie (centre, rayon) — pas les deux coins de la boite.
    cibles = objets or [o for o in bpy.data.objects
                        if o.type == 'MESH' and not o.hide_render
                        and not getattr(o, "is_shadow_catcher", False)
                        and not any(o.name.startswith(p) for p in exclure)]
    if not cibles:
        raise RuntimeError("studio() : aucun objet a photographier")
    c, r = K.bounds_of(cibles)
    centre = Vector(c)
    rayon = max(float(r), 1.0)

    # --- moteur et colorimetrie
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
    scn.view_settings.view_transform = P.get("view_transform", "Standard")
    scn.view_settings.look = 'None'
    scn.view_settings.exposure = 0.0
    scn.view_settings.use_curve_mapping = False
    scn.render.film_transparent = False

    d = Vector(direction).normalized()
    az = math.atan2(d.y, d.x)
    rotation_hdri = math.degrees(az) + P.get("hdri_offset", 93.5)
    couleur_fond = _couleur_preset(
        P, "fond_srgb", "fond_couleur", fond)
    _fond_uniforme(couleur_fond, P["hdri"],
                   P.get("fond_force", 1.0), rotation_z=rotation_hdri)
    _capteur_ombre(centre, rayon)
    _compositeur_ombre(
        couleur_fond, opacite=P.get("ombre_opacite", 1.0))

    # --- KEY : elevation et azimut relatifs a l'axe de vue
    a = az + math.radians(P["azim"])
    el = math.radians(P["elev"])
    dist = rayon * P["key_dist"] * 2.0
    key = _lampe("KEY_studio", rayon * P["key_taille"] * 2.0)
    key.data.energy = _energie(P["key_irr"], dist)
    K.aim_camera(key, centre + Vector((math.cos(a) * math.cos(el),
                                       math.sin(a) * math.cos(el),
                                       math.sin(el))) * dist, centre)

    # --- FILL : de l'autre cote, doux, il ouvre les ombres
    a2 = az - math.radians(P["azim"] * 1.6)
    fill = _lampe("FILL_studio", rayon * 1.6 * 2.0)
    fill.data.energy = _energie(P["key_irr"] * P["fill_ratio"], dist)
    fill.data.use_shadow = P.get("fill_ombres", True)
    K.aim_camera(fill, centre + Vector((math.cos(a2) * 0.92,
                                        math.sin(a2) * 0.92, 0.38)) * dist,
                 centre)

    # --- OUVERTURE : un softbox rectangulaire couvrant le produit projete.
    # Un panneau carre dimensionne sur le rayon ne couvrait pas simultanement
    # le haut et les compartiments sous tablette. La largeur est mesuree dans
    # l'axe lateral de la camera et la hauteur sur Z : aucun produit ni aucune
    # tablette n'est encode ici.
    dist_ouv = dist * P.get("ouverture_dist_ratio", 1.0)
    front = Vector((d.x, d.y, 0.0))
    if front.length < 1e-6:
        front = d.copy()
    front.normalize()
    lateral = Vector((-front.y, front.x, 0.0)).normalized()
    coins = [o.matrix_world @ Vector(co)
             for o in cibles for co in o.bound_box]
    projections = [co.dot(lateral) for co in coins]
    largeur_produit = max(projections) - min(projections)
    hauteur_produit = (
        max(co.z for co in coins) - min(co.z for co in coins))
    position_front = (
        centre + front * dist_ouv +
        Vector((0.0, 0.0, hauteur_produit *
                P.get("ouverture_z_ratio", 0.0))))

    ouv = _lampe("OUV_studio", largeur_produit)
    ouv.data.shape = 'RECTANGLE'
    ouv.data.size = (
        largeur_produit * P.get("ouverture_largeur", 1.15))
    ouv.data.size_y = (
        hauteur_produit * P.get("ouverture_hauteur", 1.18))
    ouv.data.energy = _energie(
        P["key_irr"] * P.get("ouverture_ratio", 0.25), dist_ouv)
    ouv.data.color = _couleur_preset(
        P, "ouverture_srgb", "ouverture_couleur", (1.0, 1.0, 1.0))
    ouv.data.use_shadow = True
    K.aim_camera(
        ouv, position_front,
        centre + Vector((
            0.0, 0.0,
            hauteur_produit * P.get("ouverture_cible_z_ratio", -0.06))))

    # --- AMBIANT : leve les ombres de mobilier sans connaitre ses cavites.
    # Une tablette coupe necessairement toute source exterieure. Un faible
    # remplissage sans ombre reproduit la lumiere multirebond d'un grand studio
    # et evite d'ajouter une lampe propre a chaque compartiment.
    ambient = _lampe(
        "AMBIENT_studio",
        rayon * P.get("ambient_taille", 2.8) * 2.0)
    ambient.data.energy = _energie(
        P["key_irr"] * P.get("ambient_ratio", 0.0), dist)
    ambient.data.color = _couleur_preset(
        P, "ambient_srgb", "ambient_couleur", (1.0, 1.0, 1.0))
    ambient.data.use_shadow = False
    K.aim_camera(
        ambient,
        centre + front * dist + Vector((0.0, 0.0, rayon * 0.05)),
        centre)

    # --- PLAFOND : eclaire selectivement les faces horizontales.
    # Sa position et sa taille suivent le rayon du produit. Il revele les
    # marches et plateaux sans relever uniformement toutes les parois.
    top = None
    top_ratio = P.get("top_ratio", 0.0)
    if top_ratio > 0.0:
        dist_top = dist * P.get("top_dist_ratio", 1.0)
        top = _lampe(
            "TOP_studio",
            rayon * P.get("top_taille", 1.6) * 2.0)
        top.data.energy = _energie(
            P["key_irr"] * top_ratio, dist_top)
        top.data.color = _couleur_preset(
            P, "top_srgb", "top_couleur", (1.0, 1.0, 1.0))
        top.data.use_shadow = P.get("top_ombres", True)
        K.aim_camera(
            top,
            centre + Vector((0.0, 0.0, dist_top)),
            centre)

    # --- camera : cadrage calcule, focale longue = perspective de catalogue
    cam = bpy.data.objects.get("CAM_studio")
    if cam is None:
        cam = bpy.data.objects.new("CAM_studio",
                                   bpy.data.cameras.new("CAM_studio"))
        scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.clip_start, cam.data.clip_end = 1.0, 200000.0
    cam.data.lens = P["lens"]
    dcam = K.frame_distance(rayon, P["lens"], fill=P["remplissage"])
    K.aim_camera(cam, centre + d * dcam, centre)

    attendues = {
        "KEY_studio", "FILL_studio", "OUV_studio", "AMBIENT_studio"}
    if top is not None:
        attendues.add("TOP_studio")
    presentes = {o.name for o in bpy.data.objects if o.type == 'LIGHT'}
    if presentes != attendues:
        raise RuntimeError(
            "Sources studio inattendues : %s" %
            sorted(presentes.symmetric_difference(attendues)))

    return dict(centre=centre, rayon=rayon, cam=cam, key=key, fill=fill,
                ouv=ouv, ambient=ambient, top=top, preset=P, direction=d,
                objets=cibles)


def prise_de_vue(sc, chemin, res=(1400, 1400), auto_expo=True, passes=2,
                 tolerance=2.5):
    """
    Rend, MESURE la luminance du produit, corrige l'exposition, recommence.

    C'est ce qui rend le studio universel : un contreplaque clair et un panneau
    laque noir n'ont pas la meme luminance sous le meme eclairage. Plutot que
    de redemander un reglage a chaque produit, on vise une luminance et on la
    tient. Deux passes suffisent — la correction est logarithmique donc la
    premiere iteration place deja a moins de 3 points.
    """
    scn = bpy.context.scene
    scn.render.resolution_x, scn.render.resolution_y = res
    cible = sc["preset"]["cible_lum"]
    journal = []

    if auto_expo:
        essai = os.path.join(os.path.dirname(chemin) or ".",
                             "_expo_sonde_alpha.png")
        journal = equilibrer_exposition(
            essai, cible_lum=cible,
            cible_mediane=sc["preset"].get("cible_mediane"),
            hautes_lum=sc["preset"].get("hautes_lum", 242.0),
            percentile_hautes=sc["preset"].get("percentile_hautes", 0.98),
            passes=passes, tolerance=tolerance, objets=sc.get("objets"))

    # le fond ne doit pas suivre l'exposition du produit
    _compenser_fond()
    transparent_memo = scn.render.film_transparent
    groupe = scn.compositing_node_group
    try:
        if (groupe is not None and
                groupe.name.startswith(COMPOSITEUR_OMBRE)):
            scn.render.film_transparent = True
        scn.render.filepath = chemin
        bpy.ops.render.render(write_still=True)
    finally:
        scn.render.film_transparent = transparent_memo
    return dict(fichier=chemin, exposition_journal=journal,
                exposition=round(scn.view_settings.exposure, 3))
