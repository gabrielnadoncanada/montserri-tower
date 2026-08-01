# -*- coding: utf-8 -*-
"""Bibliotheque commune de finitions physiques Petit Eveil.

Un produit choisit un preset et fournit seulement les informations propres a
la piece : axe d'epaisseur, axe du fil et epaisseur nominale. Les couleurs,
textures, plis, rugosites et micro-reliefs vivent exclusivement ici.
"""
import os
import re
import zlib

import bpy

import cnc_kit as K


ASSETS = os.path.abspath(os.path.join(
    os.path.dirname(__file__), "..", "assets", "materials"))


PRESETS = {
    "contreplaque_bouleau_naturel": {
        # Couleurs relevees en sRGB 8 bits, jamais en valeurs shader.
        # Elles sont linearisees une seule fois avant de construire le noeud.
        "face_srgb": (200, 177, 145),
        "edge_srgb": (189, 165, 140),
        "face_tone_dark_srgb": (181, 148, 115),
        "face_tone_light_srgb": (218, 194, 160),
        "edge_ply_dark_srgb": (176, 149, 122),
        "edge_ply_light_srgb": (211, 188, 158),
        "edge_glue_srgb": (164, 135, 108),
        "shadow_lift": 0.500,
        "texture_size_mm": 1500.0,
        "grain_range": (0.05, 0.35),
        "grain_strength": (0.76, 0.98),
        "rough_range": (0.42, 0.62),
        "normal_strength": 0.0,
        "height_strength": 0.075,
        "height_distance": 0.08,
        "face_style": "birch_figure",
        "figure_scale_mm": 240.0,
        "figure_strength": (0.84, 1.09),
        "figure_cross_ratio": 0.58,
        "figure_length_ratio": 1.65,
        "figure_distortion": 0.52,
        "photo_grain_strength": (0.965, 1.030),
        "edge_style": "layered",
        "ply_contrast": 1.00,
        "glue_width": 0.024,
        "edge_phase_jitter": 0.030,
        "edge_jitter_scale_mm": 45.0,
        "edge_transition": (0.20, 0.58),
    },
    "hetre_naturel": {
        "base_srgb": (216, 181, 143),
        "grain_srgb": (184, 134, 93),
        "pore_srgb": (148, 99, 68),
        "grain_color_mix": 0.28,
        "pore_color_mix": 0.160,
        "shadow_lift": 0.080,
        "grain_scale_mm": 180.0,
        "grain_mask_range": (0.24, 0.76),
        "grain_cross_ratio": 0.32,
        "grain_length_ratio": 2.20,
        "grain_distortion": 0.12,
        "roughness": 0.38,
        "pore_strength": 0.050,
        "pore_scale": 32.0,
        "pore_mask_range": (0.58, 0.82),
        "pore_roughness_variation": 0.045,
        "specular_level": 0.42,
    },
}


def _srgb8_vers_lineaire(couleur):
    """Convertit une couleur d'image en albedo lineaire pour le shader."""
    if len(couleur) != 3:
        raise ValueError("Une couleur sRGB doit contenir trois canaux")
    resultat = []
    for canal in couleur:
        c = max(0.0, min(255.0, float(canal))) / 255.0
        resultat.append(
            c / 12.92 if c <= 0.04045
            else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(resultat)


def _parametres_shader(preset):
    """Traduit le preset lisible en parametres lineaires Blender."""
    p = dict(PRESETS[preset])
    if "face_srgb" in p:
        p["face_color"] = _srgb8_vers_lineaire(p.pop("face_srgb"))
    if "edge_srgb" in p:
        p["edge_color"] = _srgb8_vers_lineaire(p.pop("edge_srgb"))
    if "base_srgb" in p:
        p["base_color"] = _srgb8_vers_lineaire(p.pop("base_srgb"))
    conversions = {
        "face_tone_dark_srgb": "face_tone_dark",
        "face_tone_light_srgb": "face_tone_light",
        "edge_ply_dark_srgb": "edge_ply_dark",
        "edge_ply_light_srgb": "edge_ply_light",
        "edge_glue_srgb": "edge_glue_color",
        "grain_srgb": "grain_color",
        "pore_srgb": "pore_color",
    }
    for source, cible in conversions.items():
        if source in p:
            p[cible] = _srgb8_vers_lineaire(p.pop(source))
    return p


def _axe(valeur, champ):
    axe = str(valeur).upper()
    if axe not in "XYZ":
        raise ValueError("%s doit etre X, Y ou Z" % champ)
    return axe


def etiqueter_contreplaque(objet, axe_epaisseur, axe_fil, epaisseur=18.0,
                           preset="contreplaque_bouleau_naturel"):
    """Attache les donnees de fabrication sans creer de materiau Blender."""
    ep = _axe(axe_epaisseur, "axe_epaisseur")
    fil = _axe(axe_fil, "axe_fil")
    if ep == fil:
        raise ValueError("Le fil doit etre dans le plan du panneau")
    objet["material_preset"] = preset
    objet["material_thickness_axis"] = ep
    objet["material_grain_axis"] = fil
    objet["material_thickness_mm"] = float(epaisseur)
    return objet


def etiqueter_hetre(objet, axe_fil='Y', preset="hetre_naturel"):
    """Attache le preset de bois massif a une piece."""
    objet["material_preset"] = preset
    objet["material_grain_axis"] = _axe(axe_fil, "axe_fil")
    return objet


def _nom_sur(nom):
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", nom)


def _decalage_deterministe(nom):
    graine = zlib.crc32(nom.encode("utf-8"))
    return ((graine & 255) / 255.0,
            ((graine >> 8) & 255) / 255.0,
            ((graine >> 16) & 255) / 255.0)


def _image(nom):
    chemin = os.path.join(ASSETS, "birch_plywood", nom)
    if not os.path.exists(chemin):
        raise FileNotFoundError("Carte materiau absente : " + chemin)
    existante = bpy.data.images.get(nom)
    return existante or bpy.data.images.load(chemin)


def _cartes_bouleau():
    return {
        "diffuse": _image("plywood_diff.jpg"),
        "normal": _image("plywood_nor_gl.jpg"),
        "rough": _image("plywood_rough.jpg"),
    }


def nombre_plis(epaisseur):
    """Nombre impair de plis plausible pour un panneau de bouleau."""
    standards = {9.0: 7, 12.0: 9, 15.0: 11, 18.0: 13, 21.0: 15}
    cle = min(standards, key=lambda x: abs(x - float(epaisseur)))
    return standards[cle]


def appliquer_contreplaque(objet, axe_epaisseur, axe_fil, epaisseur=18.0,
                           preset="contreplaque_bouleau_naturel"):
    """Cree et assigne le contreplaque commun a une piece."""
    p = _parametres_shader(preset)
    nom = "MAT_%s_%s" % (preset, _nom_sur(objet.name))
    ancien = bpy.data.materials.get(nom)
    if ancien is not None:
        bpy.data.materials.remove(ancien, do_unlink=True)
    mat = K.plywood_material(
        nom,
        thickness_axis=axe_epaisseur,
        grain_axis=axe_fil,
        thickness=epaisseur,
        plies=nombre_plis(epaisseur),
        maps=_cartes_bouleau(),
        grain_offset=_decalage_deterministe(objet.name),
        **p)
    objet.data.materials.clear()
    objet.data.materials.append(mat)
    etiqueter_contreplaque(
        objet, axe_epaisseur, axe_fil, epaisseur=epaisseur, preset=preset)
    return mat


def appliquer_hetre(objet, axe_fil='Y', preset="hetre_naturel"):
    """Cree et assigne le hetre commun a une piece en bois massif."""
    p = _parametres_shader(preset)
    nom = "MAT_%s_%s" % (preset, _nom_sur(objet.name))
    ancien = bpy.data.materials.get(nom)
    if ancien is not None:
        bpy.data.materials.remove(ancien, do_unlink=True)
    mat = K.solid_wood_material(
        nom,
        grain_axis=axe_fil,
        grain_offset=_decalage_deterministe(objet.name),
        **p)
    objet.data.materials.clear()
    objet.data.materials.append(mat)
    etiqueter_hetre(objet, axe_fil=axe_fil, preset=preset)
    return mat


def appliquer_scene(objets=None, nettoyer_avant=True, strict=True):
    """Habille toutes les pieces deja etiquetees, sans lire leur nom.

    Les objets sans preset sont ignores : quincaillerie, lest, sol et cameras
    gardent ainsi leurs materiaux propres. En mode strict, toute etiquette
    incomplete arrete le rendu au lieu de produire silencieusement un fil faux.
    """
    if nettoyer_avant:
        nettoyer()
    candidats = list(objets) if objets is not None else list(bpy.data.objects)
    appliques = []
    erreurs = []
    for objet in candidats:
        if objet.type != 'MESH' or "material_preset" not in objet:
            continue
        preset = objet["material_preset"]
        try:
            if preset == "contreplaque_bouleau_naturel":
                appliquer_contreplaque(
                    objet,
                    objet["material_thickness_axis"],
                    objet["material_grain_axis"],
                    epaisseur=objet.get("material_thickness_mm", 18.0),
                    preset=preset)
            elif preset == "hetre_naturel":
                appliquer_hetre(
                    objet, axe_fil=objet["material_grain_axis"], preset=preset)
            else:
                raise KeyError("Preset inconnu : " + str(preset))
            appliques.append(objet)
        except Exception as exc:
            erreurs.append("%s: %s" % (objet.name, exc))
    if erreurs and strict:
        raise RuntimeError("Etiquettes materiau invalides :\n" +
                           "\n".join(erreurs))
    return {"appliques": appliques, "erreurs": erreurs}


def nettoyer():
    """Supprime seulement les materiaux generes par cette bibliotheque."""
    for mat in list(bpy.data.materials):
        if mat.name.startswith("MAT_"):
            bpy.data.materials.remove(mat, do_unlink=True)
