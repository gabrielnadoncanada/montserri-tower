# -*- coding: utf-8 -*-
"""
Rassemble le pack marketing final dans pack_final/, en ne prenant QUE des
images passees par le finisseur IA. Refuse de copier un rendu Blender brut :
c'est la regle qui garantit l'homogeneite du pack.

Reconstruit aussi la banniere des 3 configurations a partir des versions
traitees, et verifie que le trio a bien conserve trois hauteurs de plateau
distinctes (la passe matiere peut les uniformiser en silence).
"""
import os, shutil
from PIL import Image

ROOT = r"D:\laragon\www\montsorri-tower"
OUT = os.path.join(ROOT, "pack_final")
os.makedirs(OUT, exist_ok=True)

SOURCES = [
    # (destination, chemin relatif depuis ROOT)
    ("hero_lifestyle.png",        r"marketing_ai\lifestyle-scene\lifestyle-scene.png"),
    ("produit_master.png",        r"marketing_ai\master-product\master-product.png"),
    ("produit_packshot.png",      r"marketing_ai\neutral-packshot\neutral-packshot.png"),
    ("produit_trois-quarts-avant.png",  r"marketing_ai\front-three-quarter\front-three-quarter.png"),
    ("produit_trois-quarts-arriere.png", r"marketing_ai\rear-three-quarter\rear-three-quarter.png"),
    ("produit_face.png",          r"marketing_ai\front-view\front-view.png"),
    ("config_A_haute.png",        r"marketing_ai_mat\config_A\material-pass\material-pass.png"),
    ("config_B_moyenne.png",      r"marketing_ai_mat\config_B\material-pass\material-pass.png"),
    ("config_C_basse.png",        r"marketing_ai_mat\config_C\material-pass\material-pass.png"),
]
MACROS = ["macro_poignee_ronde", "macro_dossier_chant", "macro_rainure_plateau",
          "macro_cale_pied", "macro_plateau_lisse", "macro_lest_cache"]
for m in MACROS:
    SOURCES.append((m + ".png",
                    os.path.join("marketing_ai_mat2", m, "material-pass",
                                 "material-pass.png")))

print("=== copie du pack ===")
manquants = []
for dest, rel in SOURCES:
    src = os.path.join(ROOT, rel)
    if not os.path.exists(src):
        manquants.append(dest)
        print("  %-34s MANQUANT" % dest)
        continue
    shutil.copyfile(src, os.path.join(OUT, dest))
    print("  %-34s ok" % dest)

# --- banniere des 3 configurations, versions traitees uniquement
trio = [os.path.join(OUT, "config_%s_%s.png" % (c, n)) for c, n in
        (("C", "basse"), ("B", "moyenne"), ("A", "haute"))]
if all(os.path.exists(p) for p in trio):
    imgs = [Image.open(p).convert("RGB") for p in trio]
    w, h = imgs[0].size
    pad = 30
    ban = Image.new("RGB", (w * 3 + pad * 4, h + pad * 2), (247, 244, 238))
    for i, im in enumerate(imgs):
        ban.paste(im, (pad + i * (w + pad), pad))
    ban.save(os.path.join(OUT, "banniere_3_configurations.png"))
    print("\nbanniere reconstruite : %d x %d" % ban.size)

    # --- QA : les trois hauteurs de plateau doivent rester distinctes.
    # On mesure la colonne centrale de chaque vignette et on compare la
    # position verticale de la transition la plus marquee (arete du plateau).
    print("\n=== QA hauteurs du trio ===")
    reperes = []
    for nom, im in zip(("C basse", "B moyenne", "A haute"), imgs):
        g = im.convert("L")
        cx = g.width // 2
        col = [g.getpixel((cx, y)) for y in range(int(g.height * 0.25),
                                                  int(g.height * 0.85))]
        saut, pos = 0, 0
        for y in range(1, len(col)):
            d = abs(col[y] - col[y - 1])
            if d > saut:
                saut, pos = d, y
        rel = (pos + int(g.height * 0.25)) / g.height
        reperes.append(rel)
        print("  %-10s transition principale a %.1f %% de la hauteur"
              % (nom, rel * 100))
    ecarts = [abs(reperes[i + 1] - reperes[i]) for i in range(2)]
    if min(ecarts) < 0.02:
        print("  <<< ALERTE : deux configurations se ressemblent trop,")
        print("      la passe matiere a peut-etre uniformise les hauteurs")
    else:
        print("  les trois hauteurs restent distinctes  OK")

print("\n%d image(s) dans %s" % (len(os.listdir(OUT)), OUT))
if manquants:
    print("MANQUANT : %s" % ", ".join(manquants))
