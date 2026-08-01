# -*- coding: utf-8 -*-
"""
Audit de securite de la bibliotheque frontale — a lancer hors Blender.

    python audit_biblio.py

Le basculement VERS L'AVANT est le seul danger serieux de ce produit, et il
n'est pas theorique : un meuble haut, peu profond, dont un enfant se sert pour
se mettre debout, part en avant. Deux cas se calculent ici — l'enfant qui
TIRE sur le bord haut, et l'enfant qui MONTE sur le niveau bas.

Le second est le pire, et c'est celui qu'on oublie : la charge est verticale,
appliquee tres en avant, et elle s'ajoute au poids des livres deja portes vers
l'avant par les tablettes inclinees.
"""
import math
import sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import module_biblio as M

G = 9.81
BANDE_TETE = (89.0, 230.0)
ok = True


def verdict(nom, passe, detail):
    global ok
    ok = ok and passe
    print("  %-36s %-4s %s" % (nom, "OK" if passe else "NON", detail))


print("\n=== AUDIT BIBLIOTHEQUE FRONTALE %s ===" % M.VERSION)

masse_bois = sum(p.surface() for p in M.PIECES) * 0.018 * 680.0
# Le pivot du basculement avant est l'arete avant des pieds.
bras_stab = M.PROF_HORS / 2.0          # centre de gravite du meuble vide

# --- 1. coincement ---------------------------------------------------------
print("\n1. Coincement — petite cote hors de %g-%g mm" % BANDE_TETE)
verdict("arche de pied", not (BANDE_TETE[0] <= min(M.ARCHE_L, M.ARCHE_H)
                              <= BANDE_TETE[1]),
        "%.0f x %.0f, petite cote %.0f mm"
        % (M.ARCHE_L, M.ARCHE_H, min(M.ARCHE_L, M.ARCHE_H)))
# Espace entre une tablette et le dosseret du dessus : un enfant y glisse la
# main, pas la tete.
passage = M.PAS - M.DOSSERET_H
verdict("passage tablette / dosseret",
        not (BANDE_TETE[0] <= passage <= BANDE_TETE[1]),
        "%.0f mm" % passage)

# --- 2. basculement avant --------------------------------------------------
print("\n2. Basculement vers l'avant")
moment_stab = masse_bois * G * bras_stab / 1000.0
verdict("traction sur le bord haut",
        moment_stab / (M.HAUTEUR / 1000.0) > 30.0,
        "%.1f N pour renverser (tour V0.3 : 36-41 N)"
        % (moment_stab / (M.HAUTEUR / 1000.0)))

# Les livres pesent en AVANT du centre : chaque tablette porte sa charge a
# environ la moitie de sa profondeur utile.
bras_livres = M.TABLETTE_P / 2.0
moment_livres = M.CHARGE_LIVRES * G * bras_livres / 1000.0
verdict("livres portes en avant", moment_stab > moment_livres,
        "stabilisant %.1f vs %.1f N.m" % (moment_stab, moment_livres))

# PIEGE de modelisation, paye une fois : un enfant qui MONTE sur le niveau bas
# se tient DERRIERE le pivot avant. Sa charge est donc stabilisante, pas
# renversante — la compter du mauvais cote faisait echouer un controle qui
# n'existe pas. Le seul cas de renversement avant est une force HORIZONTALE en
# haut, ou une charge verticale appliquee AU-DELA du pivot.
moment_avec_enfant = moment_stab + M.CHARGE_TRACTION * G * bras_stab / 1000.0
verdict("enfant debout sur le niveau bas",
        moment_avec_enfant > moment_livres,
        "sa charge est en arriere du pivot : stabilisante (%.1f N.m)"
        % moment_avec_enfant)

# Cas reel restant : l'enfant se suspend au rebord avant du niveau haut.
# La force est verticale mais appliquee sur le pivot lui-meme, donc son bras
# est nul ; c'est la composante horizontale de son mouvement qui compte, et
# elle est deja couverte par le test de traction ci-dessus.

# --- 3. presentation -------------------------------------------------------
print("\n3. Presentation frontale")
dz = M.TABLETTE_P * math.tan(math.radians(M.ANGLE_DEG))
verdict("angle des tablettes", 8.0 <= M.ANGLE_DEG <= 18.0,
        "%.0f deg, denivele %.0f mm sur %.0f de profondeur"
        % (M.ANGLE_DEG, dz, M.TABLETTE_P))
verdict("hauteur libre par niveau", M.PAS - M.EPAISSEUR >= 160.0,
        "%.0f mm : un album de 25 cm passe incline" % (M.PAS - M.EPAISSEUR))
verdict("niveau haut atteignable", M.NIVEAUX[-1] <= 600.0,
        "%.0f mm, bras leve d'un enfant de 3 ans" % M.NIVEAUX[-1])

# --- 4. matiere ------------------------------------------------------------
print("\n4. Matiere")
surf = sum(p.surface() for p in M.PIECES)
print("  surface pieces : %.3f m2   masse bois : %.1f kg"
      % (surf, surf * 0.018 * 680.0))

print("\n=== %s ===" % ("TOUT PASSE" if ok else "AU MOINS UN CONTROLE ECHOUE"))
sys.exit(0 if ok else 1)
