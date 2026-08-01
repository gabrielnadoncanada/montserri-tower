# -*- coding: utf-8 -*-
"""Rendus rapproches avec la meme chaine commune que le master.

Ces vues ne servent pas a definir la geometrie. Elles isolent le placage,
les chants de contreplaque et le hetre pour eviter qu'un packshot flatteur
masque un defaut local.
"""
SOURCE = r"D:\laragon\www\montsorri-tower\rendu_photo_tour.py"
g = {"__name__": "rendu_photo_tour_controle", "__file__": SOURCE}
exec(compile(open(SOURCE, encoding="utf-8").read(), SOURCE, "exec"), g)

g["reconstruire"]("A")

# Coin superieur : placage du flanc, chant arrondi et tourillon.
sc = g["monter_studio"]((-1.10, 2.00, 0.32), samples=192)
g["cadrer"](
    sc,
    centre=(205.0, 382.0, 805.0),
    champ=410.0,
    lens=105.0)
g["S"].prise_de_vue(
    sc,
    g["os"].path.join(g["OUT"], "controle_macro_tourillon.png"),
    res=(720, 720),
    auto_expo=True,
    passes=4)

# Zone des marches : grande face, chant frontal et interieur eclaire.
sc = g["monter_studio"]((-1.25, 2.00, 0.18), samples=192)
g["cadrer"](
    sc,
    centre=(225.0, 380.0, 410.0),
    champ=455.0,
    lens=105.0)
g["S"].prise_de_vue(
    sc,
    g["os"].path.join(g["OUT"], "controle_macro_marche.png"),
    res=(720, 720),
    auto_expo=True,
    passes=4)

print("CONTROLE_MATERIAU_TERMINE")
