# -*- coding: utf-8 -*-
"""
Mesure objective d'un rendu produit, pour comparer Blender a la cible IA.

« Ca fait moins photo » n'est pas actionnable. Ces six mesures le sont, et
chacune pointe UN parametre du script de rendu :

    fond_rgb      couleur du fond           -> couleur du sol / du monde
    fond_grad     degrade haut/bas du fond  -> vignettage, lumiere rasante
    bois_rgb      teinte moyenne du bois    -> face_color / edge_color
    bois_lum      luminance moyenne du bois -> exposure
    bois_ecart    ecart-type de luminance   -> contraste : energie de la KEY
    bois_grain    variation locale fine     -> normal_strength, cartes PBR

Le masque « bois » est simple : tout pixel qui s'ecarte assez de la couleur
des coins. Le lit occupe le centre, le fond les bords, ca suffit.

    python metriques_rendu.py <image> [<image de reference>]
"""
import sys
from PIL import Image, ImageFilter, ImageStat


def mesures(chemin, taille=700):
    im = Image.open(chemin).convert("RGB")
    im = im.resize((taille, taille), Image.LANCZOS)
    px = im.load()
    w, h = im.size

    # --- fond : moyenne des quatre coins, sur un carre de 7 %
    c = int(w * 0.07)
    coins = []
    for x0, y0 in ((0, 0), (w - c, 0), (0, h - c), (w - c, h - c)):
        coins.append(ImageStat.Stat(im.crop((x0, y0, x0 + c, y0 + c))).mean)
    fond = [sum(v[i] for v in coins) / 4.0 for i in range(3)]

    # degrade vertical du fond : bande du haut contre bande du bas
    haut = ImageStat.Stat(im.crop((0, 0, w, int(h * 0.06)))).mean
    bas = ImageStat.Stat(im.crop((0, int(h * 0.94), w, h))).mean
    grad = sum(haut) / 3.0 - sum(bas) / 3.0

    # --- masque bois : ecart au fond superieur a un seuil
    seuil = 18.0
    pts, lum = [], []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = px[x, y]
            d = abs(r - fond[0]) + abs(g - fond[1]) + abs(b - fond[2])
            if d > seuil:
                pts.append((r, g, b))
                lum.append(0.2126 * r + 0.7152 * g + 0.0722 * b)
    if not pts:
        raise SystemExit("aucun pixel de produit detecte dans %s" % chemin)
    bois = [sum(p[i] for p in pts) / float(len(pts)) for i in range(3)]
    # SATURATION : un contraste global peut se gagner en saturant les couleurs
    # au lieu de modeler les volumes. Sans cette mesure, l'optimisation pousse
    # la courbe jusqu'a du jaune fluo d'un cote et du brun de l'autre — la note
    # s'ameliore, l'image devient invendable. Mesuree, la derive est bornee.
    sats = [((max(p) - min(p)) / max(p, key=lambda _: 0) if False else
             (max(p) - min(p)) / float(max(max(p), 1))) for p in pts]
    sat = sum(sats) / len(sats)
    sat_disp = (sum((v - sat) ** 2 for v in sats) / len(sats)) ** 0.5
    moy = sum(lum) / len(lum)
    ecart = (sum((v - moy) ** 2 for v in lum) / len(lum)) ** 0.5

    # --- grain : difference entre l'image et sa version floutee, sur le bois
    flou = im.filter(ImageFilter.GaussianBlur(1.6))
    fp = flou.load()
    diffs = []
    for y in range(0, h, 3):
        for x in range(0, w, 3):
            r, g, b = px[x, y]
            if abs(r - fond[0]) + abs(g - fond[1]) + abs(b - fond[2]) > seuil:
                diffs.append(abs(r - fp[x, y][0]) + abs(g - fp[x, y][1])
                             + abs(b - fp[x, y][2]))
    grain = sum(diffs) / float(len(diffs)) if diffs else 0.0

    # NORMALISER par la luminance moyenne est indispensable : un ecart-type
    # brut baisse quand l'image s'assombrit, donc « contraste » et « exposition »
    # se battaient l'un contre l'autre et aucun des deux ne convergeait.
    # Le coefficient de variation, lui, ne depend que du modele et de la lumiere.
    return {"fond_rgb": fond, "fond_grad": grad, "bois_rgb": bois,
            "bois_lum": moy, "bois_ecart": ecart, "bois_grain": grain,
            "bois_sat": sat, "bois_sat_disp": sat_disp,
            "bois_cv": ecart / max(moy, 1.0),
            "bois_grain_rel": grain / max(moy, 1.0),
            "couverture": 100.0 * len(pts) / ((w // 2) * (h // 2))}


def ligne(nom, m):
    return ("%-22s fond(%3.0f,%3.0f,%3.0f) grad%+6.1f | bois(%3.0f,%3.0f,%3.0f) "
            "lum%6.1f cv%6.4f grain%6.4f | couv %4.1f%%"
            % (nom, m["fond_rgb"][0], m["fond_rgb"][1], m["fond_rgb"][2],
               m["fond_grad"], m["bois_rgb"][0], m["bois_rgb"][1],
               m["bois_rgb"][2], m["bois_lum"], m["bois_cv"],
               m["bois_grain_rel"], m["couverture"])
            + "  sat%.3f/%.3f" % (m["bois_sat"], m["bois_sat_disp"]))


if __name__ == "__main__":
    import os
    a = mesures(sys.argv[1])
    print(ligne(os.path.basename(sys.argv[1])[:22], a))
    if len(sys.argv) > 2:
        b = mesures(sys.argv[2])
        print(ligne(os.path.basename(sys.argv[2])[:22], b))
        print("%-22s dR%+5.0f dG%+5.0f dB%+5.0f | dlum%+6.1f decart%+6.1f "
              "dgrain%+6.2f dgradfond%+6.1f"
              % ("ECART (a - b)",
                 a["bois_rgb"][0] - b["bois_rgb"][0],
                 a["bois_rgb"][1] - b["bois_rgb"][1],
                 a["bois_rgb"][2] - b["bois_rgb"][2],
                 a["bois_lum"] - b["bois_lum"],
                 a["bois_ecart"] - b["bois_ecart"],
                 a["bois_grain"] - b["bois_grain"],
                 a["fond_grad"] - b["fond_grad"]))
