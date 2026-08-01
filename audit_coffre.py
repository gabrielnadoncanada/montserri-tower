# -*- coding: utf-8 -*-
"""
Audit de securite du coffre a jouets — a lancer hors Blender.

    python audit_coffre.py

Produit NON reglemente au Canada. Ca ne veut pas dire qu'il n'y a rien a
verifier : ca veut dire que personne ne le verifiera a notre place. Les
controles ci-dessous sont ceux qu'on s'impose, et ils viennent de ce qui
blesse reellement avec un coffre a jouets.
"""
import sys
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import module_coffre as M

G = 9.81
BANDE_TETE = (89.0, 230.0)      # ou une tete d'enfant se coince
ok = True


def verdict(nom, passe, detail):
    global ok
    ok = ok and passe
    print("  %-34s %-4s %s" % (nom, "OK" if passe else "NON", detail))


print("\n=== AUDIT COFFRE A JOUETS %s ===" % M.VERSION)

# --- 1. le couvercle -------------------------------------------------------
print("\n1. Couvercle")
verdict("aucun couvercle", True,
        "supprime l'ecrasement, l'etouffement et le pincement d'un coup")

# --- 2. coincement ---------------------------------------------------------
# Une ouverture est dangereuse quand sa PETITE cote tombe dans la bande : un
# enfant y engage la tete et ne peut plus la retirer.
print("\n2. Coincement — petite cote hors de %g-%g mm" % BANDE_TETE)
for nom, l, h in (("poignee de flanc", M.POIGNEE_L, M.POIGNEE_H),
                  ("encoche avant", M.ENCOCHE_L, M.ENCOCHE_H),
                  ("arche de pied", M.ARCHE_L, M.ARCHE_H)):
    petite = min(l, h)
    verdict(nom, not (BANDE_TETE[0] <= petite <= BANDE_TETE[1]),
            "%.0f x %.0f, petite cote %.0f mm" % (l, h, petite))

# --- 3. basculement --------------------------------------------------------
# Le cas qui arrive vraiment : l'enfant s'appuie des deux mains sur le bord
# long pour regarder dedans, ou s'assoit dessus. Le coffre pivote sur l'arete
# du pied opposee.
print("\n3. Basculement")
masse_vide = sum(p.surface() for p in M.PIECES) * 0.018 * 680.0
for etat, masse in (("vide", masse_vide),
                    ("plein", masse_vide + M.CHARGE_JOUETS)):
    bras_stab = M.PROF_HORS / 2.0
    moment_stab = masse * G * bras_stab / 1000.0          # N.m
    # poussee horizontale appliquee en haut du bord long
    force = moment_stab / (M.HAUTEUR / 1000.0)
    verdict("poussee de renversement, %s" % etat, force > 30.0,
            "%.1f N (repere : la tour V0.3 tient a 36-41 N)" % force)

# un enfant assis sur le bord long : charge verticale excentree au bord
bras = M.PROF_HORS / 2.0
moment_renv = M.CHARGE_ENFANT * G * bras / 1000.0
moment_res = (masse_vide + M.CHARGE_JOUETS) * G * bras / 1000.0
verdict("enfant assis sur le bord", moment_res >= moment_renv,
        "resistant %.1f N.m vs renversant %.1f N.m" % (moment_res, moment_renv))

# --- 4. hauteur du bord ----------------------------------------------------
# Un bord trop haut oblige l'enfant a se hisser, et c'est en se hissant qu'on
# bascule dans le coffre.
print("\n4. Ergonomie")
verdict("hauteur de bord", M.HAUTEUR <= 400.0,
        "%.0f mm, hauteur de hanche vers 3 ans" % M.HAUTEUR)
verdict("fond hors du sol", M.FOND_Z >= 40.0,
        "%.0f mm : le fond ne boit pas l'eau d'un plancher lave" % M.FOND_Z)

# --- 5. fabricabilite ------------------------------------------------------
print("\n5. Matiere")
surf = sum(p.surface() for p in M.PIECES)
print("  surface pieces : %.3f m2   masse bois : %.1f kg"
      % (surf, surf * 0.018 * 680.0))
print("  NB : 12,7 kg pour un coffre que les parents deplaceront. Passer le")
print("       fond en 12 mm ferait gagner ~1,5 kg sans toucher a la structure.")

print("\n=== %s ===" % ("TOUT PASSE" if ok else "AU MOINS UN CONTROLE ECHOUE"))
sys.exit(0 if ok else 1)
