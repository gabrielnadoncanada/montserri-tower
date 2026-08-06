# -*- coding: utf-8 -*-
"""
Dessin du flanc : rendre la tour regardable sans refaire une echelle.

DEUX REGLES, et la deuxieme est la plus dure.

REGLE 1 — l'echelle exterieure.
Le panneau ne fait que 18 mm : n'importe quelle ouverture avec un bord bas
horizontal est un barreau pour un enfant decide — un grimpeur tient sur 10 mm.
Jouer sur la FORME du trou (pointe, cercle, losange) ne protege donc pas
vraiment. Ce qui protege, c'est :
  1. qu'il n'y ait AUCUNE prise en bas pour demarrer la sequence ;
  2. qu'il n'y ait pas deux prises l'une au-dessus de l'autre a moins d'une
     enjambee (400 mm).

REGLE 2 — la jambe qui sort (photo d'un concurrent, envoyee par Gabriel le
05-08-2026 : l'enfant est debout sur le plateau et passe la jambe a travers la
grande ouverture laterale). Ce n'est plus une escalade, c'est une SORTIE — et
un genou qui reste coince. C'est le danger le plus serieux des deux, et il
vient de l'INTERIEUR : aucune position de l'ouverture ne l'evite, seule sa
dimension compte.
  -> plus petite dimension <= 45 mm, PARTOUT dans le flanc.
Un pied de tout-petit fait ~55 mm de large et ~45 mm d'epaisseur : il n'entre
pas dans 45 mm, donc la jambe ne suit pas.

CE QUE LA REGLE 2 TUE : tout hublot, toute ouverture "decorative" large. Un
rond de 100 mm, c'est exactement la photo. Un rond de 55 laisse deja passer un
pied. La variante B ci-dessous est conservee au rendu POUR MONTRER le defaut,
pas comme candidate.

CE QUE LA REGLE 2 LAISSE : des fentes FINES. C'etait la largeur des fentes de
la V0.3 qui etait fautive (60 mm), pas la fente elle-meme. A 32 mm, ni le pied
n'entre, ni la jambe ne passe — et le flanc retrouve sa transparence.

D'ou la piece maitresse de toutes les variantes : la poignee basse (z 52..108)
disparait au profit d'une ARCHE OUVERTE SUR LE SOL. On ne se tient pas dans
quelque chose d'ouvert vers le bas — il n'y a pas de bord. L'arche donne des
pieds a la tour, casse la masse du panneau, et libere le haut pour du decor
puisque plus rien ne permet de commencer a monter.

Contraintes de position, valables pour toutes les variantes :
  x >= 150 : le fond de rainure de la marche fixe est a 130, 20 mm de bois
  x <= 390 : la lamure O12 du boulon bas de P09 va de 423 a 435
  arche <= 85 mm de haut : au-dela, le vide sol/arche entre dans la zone de
           piegeage 89-230
  haut : x 240..400 libre entre la lamure de P06 (204-216) et celle de P07
           (433-445), z <= 852 pour garder 28 mm de bois jusqu'au chant

A lancer sur petit_eveil_tour_V0-4.blend.
"""
import os
import sys

import bpy
from mathutils import Vector

ROOT = r"D:\laragon\www\montsorri-tower"
KITS = r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts"
sys.path.insert(0, KITS)
for m in ("cnc_kit", "materials_kit", "studio_kit"):
    sys.modules.pop(m, None)
import cnc_kit as K
import materials_kit as MAT
import studio_kit as S

OUT = os.path.join(ROOT, "etude_rendu", "flanc_ouvertures")
BUILD = os.path.join(ROOT, "build_tower_V0-4.py")
HDRI = os.path.join(ROOT, "brown_photostudio_02_4k.hdr")
os.makedirs(OUT, exist_ok=True)
SAMPLES = 200

# (x0, x1, z0, z1, rayon)
POIGNEE_HAUTE = (240.0, 400.0, 812.0, 852.0, 20.0)      # 160 x 40
# z0 = -60 : les conges du bas tombent hors du panneau, il ne reste que
# l'arche. 240 de large, 85 de haut, conges R40 en haut.
ARCHE = (150.0, 390.0, -60.0, 85.0, 40.0)
HUBLOT = (270.0, 370.0, 755.0, 855.0, 50.0)             # O100 — CONTRE-EXEMPLE
# Trois fentes de 32 mm, z 490..750 :
#   32 de large : ni le pied (55) ni la jambe ne passent
#   z0 = 490    : rien en dessous une fois la poignee basse remplacee par
#                 l'arche, donc la sequence exterieure ne peut pas demarrer
#   z1 = 750    : 24 mm sous la lamure du boulon bas de P07 (774-786)
#   x 242..408  : entre la lamure de P06 (204-216) et celle de P07 (433-445),
#                 avec 35 mm de bois entre fentes
FENTES_FINES = [(242.0, 274.0, 490.0, 750.0, 16.0),
                (309.0, 341.0, 490.0, 750.0, 16.0),
                (376.0, 408.0, 490.0, 750.0, 16.0)]

VARIANTES = [
    ("0_actuelle", "poignee basse + poignee haute (etat actuel)",
     [(150.0, 400.0, 52.0, 108.0, 28.0), POIGNEE_HAUTE]),
    ("A_arche", "arche basse + poignee haute",
     [ARCHE, POIGNEE_HAUTE]),
    ("B_hublot", "CONTRE-EXEMPLE : hublot O100, la jambe passe (cf. photo)",
     [ARCHE, HUBLOT]),
    ("D_fentes_fines", "arche basse + 3 fentes de 32 + poignee haute",
     [ARCHE, POIGNEE_HAUTE] + FENTES_FINES),
]

# --- controle des deux regles, avant de rendre quoi que ce soit -------------
PASSAGE_PIED = 45.0
ENJAMBEE = 400.0
print("=" * 72)
print("CONTROLE DES VARIANTES")
print("=" * 72)
for code, titre, ouv in VARIANTES:
    print("\n  %s — %s" % (code, titre))
    prises = []
    for x0, x1, z0, z1, r in ouv:
        petit = min(x1 - x0, z1 - z0)
        ouvert_au_sol = z0 < 0.0
        pied = (not ouvert_au_sol) and petit > PASSAGE_PIED
        print("     %3.0f x %3.0f a z %4.0f : %s"
              % (x1 - x0, z1 - z0, max(z0, 0.0),
                 "ouverte sur le sol, pas de bord  OK" if ouvert_au_sol
                 else ("<<< LE PIED PASSE (%.0f > %.0f)" % (petit, PASSAGE_PIED)
                       if pied else "trop etroite pour un pied  OK")))
        if not ouvert_au_sol:
            prises.append((z0, petit))
    prises.sort()
    if prises and prises[0][0] <= ENJAMBEE:
        print("     <<< prise atteignable du sol a z=%.0f" % prises[0][0])
    else:
        print("     aucune prise sous %.0f mm : la montee exterieure ne peut "
              "pas demarrer  OK" % ENJAMBEE)

V04 = ("V0-4", "V0-4_01_Panneaux", "V0-4_02_Planches",
       "V0-4_03_Traverses", "V0-4_04_Quincaillerie")


def charger_hdri():
    if not any(i.name.lower().endswith((".hdr", ".exr"))
               for i in bpy.data.images):
        bpy.data.images.load(HDRI)


def construire(ouvertures):
    exec(compile(open(BUILD, encoding="utf-8").read(), BUILD, "exec"),
         {"__name__": "__main__", "OVERRIDE": {"ouvertures": ouvertures}})
    for c in bpy.data.collections:
        if c.name.startswith(("V0-3", "V0-4")):
            c.hide_render = not c.name.startswith("V0-4")
    quinc = bpy.data.collections.get("V0-4_04_Quincaillerie")
    vis = [o for o in bpy.data.objects
           if o.type == 'MESH' and o.name.startswith("V04_")]
    vis += [o for o in (quinc.objects if quinc else [])
            if o.name.startswith(("Boulon_", "Ecrou_"))]
    for o in vis:
        o.hide_render = False
    return vis


def rendre(vis, fichier, profil=False):
    MAT.appliquer_scene(vis)
    charger_hdri()
    sc = S.studio(objets=vis, direction=(-1.4, -2.0, 0.75), preset="packshot",
                  samples=SAMPLES)
    if profil:
        cam = sc["cam"]
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = 1000.0
        c = sc["centre"]
        K.aim_camera(cam, Vector((c.x, c.y - 6000.0, c.z)), Vector(c))
        res = (820, 1200)
    else:
        res = (950, 1200)
    r = S.prise_de_vue(sc, os.path.join(OUT, fichier), res=res)
    print("rendu -> %s   %+.2f EV" % (r["fichier"], r["exposition"]))


for code, titre, ouv in VARIANTES:
    print("\n=== %s : %s ===" % (code, titre))
    vis = construire(ouv)
    rendre(vis, "%s_3q.png" % code)
    rendre(vis, "%s_profil.png" % code, profil=True)

print("\n>>> variantes dans %s" % OUT)
