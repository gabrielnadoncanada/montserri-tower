# -*- coding: utf-8 -*-
"""Assemble uniquement les rendus Cycles produits par rendu_marketing.py."""
import os
import shutil

from PIL import Image

ROOT = r"D:\laragon\www\montsorri-tower"
SOURCE = os.path.join(ROOT, "marketing")
OUT = os.path.join(ROOT, "pack_final")
os.makedirs(OUT, exist_ok=True)

FICHIERS = (
    "produit_master.png",
    "produit_packshot.png",
    "produit_trois-quarts-avant.png",
    "produit_trois-quarts-arriere.png",
    "produit_face.png",
    "produit_profil.png",
    "config_A_haute.png",
    "config_B_moyenne.png",
    "config_C_basse.png",
    "macro_poignee_ronde.png",
    "macro_dossier_chant.png",
    "macro_rainure_plateau.png",
    "macro_cale_pied.png",
    "macro_plateau_lisse.png",
    "macro_lest_sous_marche.png",
)


def copier_images():
    """Copie le pack seulement si toutes les sources natives existent."""
    manquants = [nom for nom in FICHIERS
                 if not os.path.exists(os.path.join(SOURCE, nom))]
    if manquants:
        raise FileNotFoundError(
            "Rendus Cycles manquants : %s" % ", ".join(manquants))
    for nom in FICHIERS:
        shutil.copyfile(os.path.join(SOURCE, nom), os.path.join(OUT, nom))
    return [os.path.join(OUT, nom) for nom in FICHIERS]


def construire_banniere():
    """Construit le trio avec trois rendus natifs de meme cadrage."""
    trio = [os.path.join(OUT, nom) for nom in (
        "config_C_basse.png", "config_B_moyenne.png", "config_A_haute.png")]
    images = [Image.open(path).convert("RGB") for path in trio]
    w, h = images[0].size
    if any(image.size != (w, h) for image in images):
        raise ValueError("Les trois configurations n'ont pas la meme taille")
    marge = 30
    banniere = Image.new(
        "RGB", (w * 3 + marge * 4, h + marge * 2), (250, 243, 235))
    for index, image in enumerate(images):
        banniere.paste(image, (marge + index * (w + marge), marge))
    chemin = os.path.join(OUT, "banniere_3_configurations.png")
    banniere.save(chemin)
    return chemin


def controler_intrus(banniere):
    """Refuse un pack contenant une image qui ne vient pas de ce rendu.

    Le dossier n'est pas vide a l'arrivee : une image heritee du pipeline IA y
    a deja survecu a une migration parce que la copie n'ecrase que ses propres
    fichiers. Un pack livre doit ne contenir que des rendus Cycles.
    """
    attendus = set(FICHIERS) | {os.path.basename(banniere)}
    intrus = sorted(nom for nom in os.listdir(OUT) if nom not in attendus)
    if intrus:
        raise RuntimeError(
            "Fichiers etrangers dans pack_final : %s" % ", ".join(intrus))


if __name__ == "__main__":
    copies = copier_images()
    banniere = construire_banniere()
    controler_intrus(banniere)
    print("PACK_FINAL_CYCLES_OK", len(copies) + 1, banniere)
