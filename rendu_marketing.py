# -*- coding: utf-8 -*-
"""Pack marketing natif de la tour, construit avec le pipeline commun.

Ce fichier ne contient aucun shader ni eclairage. Il ne choisit que les
configurations, directions de vue et cadrages propres a la tour.
"""
import os

from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
SOURCE = os.path.join(ROOT, "rendu_photo_tour.py")
OUT = os.path.join(ROOT, "marketing")
os.makedirs(OUT, exist_ok=True)

espace = {"__name__": "rendu_photo_tour_partage", "__file__": SOURCE}
exec(compile(open(SOURCE, encoding="utf-8").read(), SOURCE, "exec"), espace)

K = espace["K"]
S = espace["S"]
M = espace["M"]
reconstruire = espace["reconstruire"]
monter_studio = espace["monter_studio"]
cadrer = espace["cadrer"]


def rendre_vue(fichier, direction, config="A", centre=None, champ=1200.0,
               lens=85.0, res=(1200, 1200), samples=360,
               preset="packshot"):
    """Rend une vue commerciale a partir des kits partages."""
    reconstruire(config)
    sc = monter_studio(direction=direction, samples=samples)
    if preset != "packshot":
        produit = espace["objets_produit"]()
        sc = S.studio(
            objets=produit, direction=Vector(direction).normalized(),
            preset=preset, samples=samples)
    cadrer(sc, centre=centre, champ=champ, lens=lens)
    chemin = os.path.join(OUT, fichier)
    rapport = S.prise_de_vue(
        sc, chemin, res=res, auto_expo=True, passes=5)
    print("RENDU_MARKETING_OK", config, fichier, rapport)
    return chemin


def rendre_pack():
    """Rend les vues, configurations et macros de la tour."""
    vues = (
        ("produit_master.png", (-1.4, -2.0, 0.75)),
        ("produit_packshot.png", (-1.0, -2.2, 0.65)),
        ("produit_trois-quarts-avant.png", (-1.4, -2.0, 0.75)),
        ("produit_trois-quarts-arriere.png", (1.4, 2.0, 0.75)),
        # X = profondeur : l'ouverture d'acces est du cote -X. Une direction
        # sur -Y donnerait le flanc de profil, pas la face.
        ("produit_face.png", (-2.0, 0.0, 0.25)),
        ("produit_profil.png", (0.0, -2.0, 0.25)),
    )
    for fichier, direction in vues:
        rendre_vue(fichier, direction)

    for config, nom in (("A", "config_A_haute.png"),
                        ("B", "config_B_moyenne.png"),
                        ("C", "config_C_basse.png")):
        rendre_vue(nom, (-1.4, -2.0, 0.75), config=config)

    macros = (
        ("macro_poignee_ronde.png", (210.0, 90.0, 850.0),
         (-0.55, -0.80, 0.28), 230.0),
        ("macro_dossier_chant.png", (439.0, 110.0, 845.0),
         (0.72, -0.58, 0.32), 240.0),
        ("macro_rainure_plateau.png", (200.0, 30.0, 425.0),
         (-0.60, -0.75, 0.22), 260.0),
        ("macro_cale_pied.png", (79.0, 70.0, 95.0),
         (-0.70, -0.65, 0.25), 240.0),
        ("macro_plateau_lisse.png", (300.0, 200.0, 448.0),
         (-0.50, -0.72, 0.40), 430.0),
        # Le lest est visse sous la marche (SPECS P11) : il se voit par
        # dessous, c'est le montage prevu. Ne pas le nommer "cache".
        ("macro_lest_sous_marche.png", (110.0, 130.0, 225.0),
         (-0.72, -0.62, -0.20), 270.0),
    )
    for fichier, centre, direction, champ in macros:
        rendre_vue(
            fichier, direction, centre=centre, champ=champ,
            lens=90.0, res=(1400, 1100), samples=280, preset="macro")

    print("PACK_TOUR_CYCLES_OK")


if __name__ == "__main__":
    rendre_pack()
