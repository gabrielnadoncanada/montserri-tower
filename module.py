# -*- coding: utf-8 -*-
"""
Module produit : tour d'apprentissage Petit Eveil V0.3.

C'est le SEUL fichier a ecrire pour un nouveau produit. Il declare ses pieces
et ses regles ; toute la mecanique vient de la skill (cnc_kit pour la
geometrie, fab_kit pour la fabricabilite).

Voir `python fabricabilite.py` pour l'analyse complete.
"""
import sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
from fab_kit import Piece

NOM = "Tour d'apprentissage Petit Eveil"
VERSION = "V0.3 — design gele 28-07-2026"

# --- panneau ---------------------------------------------------------------
EPAISSEUR = 18.0
FEUILLE = "4x8"
SAIGNEE = 6.0
ECROU_DIA = 10.2          # ecrou barillet : c'est lui qui limite l'epaisseur
RAINURE_PROF = 6.0

# --- pieces a plat ---------------------------------------------------------
# biais : le flanc est un trapeze, son montant avant va de (0,0) a (185,880).
# Deux flancs retournes s'emboitent -> une paire occupe 2*460 - 185.
PIECES = [
    Piece("flanc",            460.0, 880.0, qte=2, biais=185.0, groupe='grande'),
    Piece("plateau",          275.0, 376.0, qte=1),
    Piece("marche",           110.0, 376.0, qte=1),
    Piece("dossier/traverse", 110.0, 364.0, qte=2),   # une seule reference x2
]

# --- contour du flanc et ouvertures (pour le controle des bords) ------------
DEPTH, HEIGHT, TOP_X = 460.0, 880.0, 185.0
W_IN = 364.0                      # entre les deux flancs
W_TOT = W_IN + 2 * EPAISSEUR      # 400 — hors tout, la cote qu'on annonce
CONTOUR = [(0.0, 0.0), (DEPTH, 0.0), (DEPTH, HEIGHT), (TOP_X, HEIGHT)]
OUVERTURES = [(130.0, 400.0, 52.0, 108.0, 28.0),      # poignee basse
              (240.0, 300.0, 500.0, 820.0, 30.0),     # fente
              (335.0, 395.0, 500.0, 820.0, 30.0)]     # fente

PERCAGES = ([("marche %.0f" % z, 110.0, z - 9.0) for z in (160., 210., 260.)] +
            [("plateau %.0f" % z, 330.0, z - 9.0) for z in (320., 380., 440.)] +
            [("tourillon haut", 210.0, 854.0),
             ("tourillon cale-pied", 79.0, 90.0),
             ("dossier bas", 439.0, 780.0), ("dossier haut", 439.0, 846.0),
             ("traverse basse 52", 429.0, 52.0),
             ("traverse basse 118", 429.0, 118.0)])
LAMURE_RAYON = 6.0

# --- couts (ordres de grandeur, marche quebecois a l'unite) -----------------
MINUTES_MACHINE = 18.0
QUINCAILLERIE = 16 * 1.10 + 2 * 5.0 + 4 * 0.25 + 2.0   # boulons, tourillons,
                                                        # goupilles, lest
SURFACE_FINITION = 2.1

# --- pieces hors panneau ---------------------------------------------------
AUTRES_PIECES = [
    "2 tourillons hetre O28 x 364 (prehension + cale-pied)",
    "1 lest acier plat 8 mm, 100 x 360, visse sous la marche",
    "16 boulons M6x35 + 16 ecrous barillets O10x12",
    "4 goupilles acier O4x16 (anti-rotation des tourillons)",
]
