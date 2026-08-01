# -*- coding: utf-8 -*-
"""
Audit de securite du marchepied — regles PROPRES A CE PRODUIT.

Un marchepied n'est pas reglemente au Canada : pas de DORS, pas de norme
d'application obligatoire. Ca ne veut pas dire qu'il n'y a rien a verifier —
ca veut dire que personne ne le verifiera a notre place.

Le seul vrai danger est le BASCULEMENT. Tout le reste (coincement, aretes,
glissance) se regle par construction ; le basculement, lui, se calcule.

    python audit_marchepied.py
"""
import module_marchepied as M

G = 9.81
GABARIT = 60.0            # gabarit de tete, meme reference que le lit
BANDE_MIN, BANDE_MAX = 89.0, 230.0      # plage de coincement de la tete

print("=" * 64)
print("AUDIT — %s" % M.NOM)
print("Produit NON reglemente : ces controles sont les notres.")
print("=" * 64)
ko = []

# --- 1. BASCULEMENT --------------------------------------------------------
# On modelise l'enfant comme une masse ponctuelle au centre du palier ou il se
# tient, a mi-hauteur de son tronc. Le marchepied bascule autour de l'arete de
# sa base la plus proche : devant x=0, derriere x=PROF.
print("\n[1] BASCULEMENT")
print("    force horizontale a appliquer au centre de gravite pour faire")
print("    basculer, enfant de %.0f kg en place" % M.CHARGE_ENFANT)
M_MEUBLE = 5.0                      # mesure sur le modele
H_TRONC = 550.0                     # CdG d'un enfant de 5 ans au-dessus de ses pieds

cas = [
    ("marche basse", M.PROF_BASSE / 2.0, M.MARCHE_BASSE),
    ("marche haute", M.PROF_BASSE + M.PROF_HAUTE / 2.0, M.MARCHE_HAUTE),
    ("bord avant marche basse", 60.0, M.MARCHE_BASSE),
    ("bord arriere marche haute", M.MARCHE_HAUTE_FIN - 60.0, M.MARCHE_HAUTE),
]
pire = None
for nom, x_pied, z_marche in cas:
    m_tot = M_MEUBLE + M.CHARGE_ENFANT
    # CdG combine : le meuble au centre de sa base, l'enfant au-dessus du pied
    x_cdg = (M_MEUBLE * M.PROF / 2.0 + M.CHARGE_ENFANT * x_pied) / m_tot
    z_cdg = (M_MEUBLE * M.HAUTEUR / 2.0
             + M.CHARGE_ENFANT * (z_marche + H_TRONC)) / m_tot
    for sens, pivot in (("avant", 0.0), ("arriere", M.PROF)):
        bras = abs(x_cdg - pivot)
        f = m_tot * G * (bras / 1000.0) / (z_cdg / 1000.0)
        etat = "OK" if f >= 50.0 else ("LIMITE" if f >= 35.0 else "<<< FAIBLE")
        print("    %-26s vers l'%-8s bras %5.0f  ->  %5.1f N   %s"
              % (nom, sens, bras, f, etat))
        if pire is None or f < pire[1]:
            pire = ("%s / %s" % (nom, sens), f)
print("    PIRE CAS : %s a %.1f N" % pire)
if pire[1] < 35.0:
    ko.append("basculement, %s" % pire[0])

# --- 2. COINCEMENT ---------------------------------------------------------
print("\n[2] COINCEMENT")
print("    aucune ouverture ne doit tomber entre %.0f et %.0f mm"
      % (BANDE_MIN, BANDE_MAX))
# C'est la PLUS PETITE dimension qui decide : une fente de 100 x 30 ne
# laisse passer aucune tete, ses 100 mm n'y changent rien. Tester chaque cote
# separement donnait deux faux positifs et aurait fait redessiner le produit
# pour rien.
ouvertures = [("poignee", M.POIGNEE_L, M.POIGNEE_H),
              ("arche de pied", M.ARCHE_L, M.ARCHE_H)]
for nom, a, b in ouvertures:
    petit = min(a, b)
    dans = BANDE_MIN <= petit <= BANDE_MAX
    print("    %-20s %4.0f x %-4.0f  petite cote %4.0f   %s"
          % (nom, a, b, petit, "<<< DANS LA BANDE" if dans else "OK"))
    if dans:
        ko.append("ouverture %s" % nom)
# L'arche est-elle un espace ferme ? Non : elle debouche sous le meuble des
# deux cotes, une tete ne peut pas s'y engager. On la controle quand meme.

# --- 3. GEOMETRIE DE MARCHE ------------------------------------------------
print("\n[3] GEOMETRIE DE MARCHE")
hauteurs = [M.MARCHE_BASSE, M.MARCHE_HAUTE - M.MARCHE_BASSE]
print("    montees successives : %s mm"
      % ", ".join("%.0f" % h for h in hauteurs))
regulier = abs(hauteurs[0] - hauteurs[1]) <= 10.0
print("    montees egales a 10 mm pres   %s"
      % ("OK" if regulier else "<<< IRREGULIER, on trebuche"))
if not regulier:
    ko.append("montees inegales")
for nom, p in (("palier bas", M.PROF_BASSE), ("palier haut", M.PROF_HAUTE)):
    ok_p = p >= 140.0
    print("    %-12s %.0f mm de profondeur   %s"
          % (nom, p, "OK" if ok_p else "<<< un pied d'adulte n'y tient pas"))
    if not ok_p:
        ko.append("profondeur %s" % nom)

# --- 4. REBORD LATERAL -----------------------------------------------------
print("\n[4] REBORD LATERAL")
print("    %.0f mm au-dessus de chaque marche   %s"
      % (M.REBORD, "OK" if M.REBORD >= 50.0 else "<<< le pied ripe"))
if M.REBORD < 50.0:
    ko.append("rebord trop bas")

# --- 5. CHARGE -------------------------------------------------------------
print("\n[5] CHARGE ANNONCEE")
print("    %.0f kg. Un adulte monte TOUJOURS sur un marchepied d'enfant :"
      % M.CHARGE_MAXI)
print("    le dimensionner pour l'enfant seul, c'est le dimensionner faux.")

print("\n" + "=" * 64)
if ko:
    print("%d POINT(S) A CORRIGER : %s" % (len(ko), ", ".join(ko)))
else:
    print("tout passe sur les criteres verifies")
print("""
NON VERIFIE ici, et a faire avant fabrication :
  - essai de charge reel (%.0f kg statique, puis cyclique) ;
  - essai de glissance sur carrelage mouille, avec les patins montes ;
  - cotes a confirmer sur l'objet : celles-ci viennent d'une photo.
""" % M.CHARGE_MAXI)
print("=" * 64)
