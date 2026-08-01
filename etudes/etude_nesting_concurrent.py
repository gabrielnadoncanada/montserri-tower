# -*- coding: utf-8 -*-
"""
Pourquoi la tour concurrente tient a 3 par feuille et pas la notre.

Cotes lues sur leur plan : 387 x 400 x 902 mm, plateau a 360/430/500,
marche a 180/260. Les profondeurs de leur plateau et de leur marche ne sont
pas cotees : elles sont ESTIMEES au dessin, et signalees comme telles.
"""
FEUILLE_W, FEUILLE_L = 1220.0, 2440.0
FEUILLE_S = FEUILLE_W * FEUILLE_L / 1e6
PX, MARGE = 150.0, 6.0

# (nom, profondeur flanc, largeur totale, hauteur, plateau_p, marche_p,
#  nb de traverses en panneau)
CAS = [("nous, 2 planches", 425.0, 460.0, 900.0, 260.0, 150.0, 3),
       ("eux (estime)",     387.0, 400.0, 902.0, 250.0, 130.0, 1)]


def tour(d, w, h, pp, mp, n_trav):
    ep = 18.0
    interne = w - 2 * ep + 12.0          # largeur des pieces + rainures
    p = [("flanc", d, h), ("flanc", d, h),
         ("plateau", pp, interne), ("marche", mp, interne)]
    for i in range(n_trav):
        p.append(("traverse", 137.0 if i == 0 else 90.0, w - 2 * ep))
    return p


def colonnes(d):
    return int(FEUILLE_W // (d + MARGE))


print("=== combien de flancs par feuille ===\n")
print("le seuil est brutal : 1220 / 3 = 406,7 mm.")
print("un flanc plus profond que 406 ne tient qu'a 2 de front.\n")
print("nom                 profondeur   colonnes   rangees   flancs   tours")
for nom, d, w, h, pp, mp, nt in CAS:
    c = colonnes(d)
    r = int(FEUILLE_L // (h + MARGE))
    print("  %-18s %5.0f        %d          %d        %2d       %d"
          % (nom, d, c, r, c * r, c * r // 2))

print("\n=== et la surface totale, elle, doit tenir ===\n")
print("nom                 flanc     accessoires   1 tour    3 tours   feuille")
for nom, d, w, h, pp, mp, nt in CAS:
    pieces = tour(d, w, h, pp, mp, nt)
    s_flanc = d * h / 1e6
    s_acc = sum(a * b for n, a, b in pieces if n not in ("flanc",)) / 1e6
    s = 2 * s_flanc + s_acc
    print("  %-18s %.3f     %.3f       %.3f    %.3f    %.3f  %s"
          % (nom, s_flanc, s_acc, s, 3 * s, FEUILLE_S,
             "<- passe" if 3 * s <= FEUILLE_S else "<- deborde"))

print("\n=== d'ou vient l'ecart ===\n")
n, d, w, h, pp, mp, nt = CAS[0]
n2, d2, w2, h2, pp2, mp2, nt2 = CAS[1]
print("  flanc      : %.3f contre %.3f m2   -> %+.0f %% chez nous"
      % (d * h / 1e6, d2 * h2 / 1e6, 100 * (d * h) / (d2 * h2) - 100))
print("     profondeur %3.0f contre %3.0f   (le seuil des 3 colonnes est a 406)"
      % (d, d2))
a1 = sum(a * b for nn, a, b in tour(d, w, h, pp, mp, nt) if nn != "flanc") / 1e6
a2 = sum(a * b for nn, a, b in tour(d2, w2, h2, pp2, mp2, nt2) if nn != "flanc") / 1e6
print("  accessoires: %.3f contre %.3f m2   -> %+.0f %% chez nous"
      % (a1, a2, 100 * a1 / a2 - 100))
print("     largeur %3.0f contre %3.0f, et %d traverses en panneau contre %d"
      % (w, w2, nt, nt2))
print("     (leurs traverses sont des tourillons : ils ne coutent pas de panneau)")

print("\n=== ce qu'il nous faudrait pour passer a 3 ===\n")
cible = FEUILLE_S / 3.0
print("  budget par tour : %.3f m2   (nous sommes a %.3f)" % (cible,
      2 * d * h / 1e6 + a1))
for prof in (400.0, 390.0, 380.0):
    for larg in (460.0, 430.0, 400.0):
        for haut in (900.0, 870.0):
            pieces = tour(prof, larg, haut, pp, mp, nt)
            s = sum(a * b for _, a, b in pieces) / 1e6
            if s <= cible and colonnes(prof) >= 3:
                print("  %3.0f x %3.0f x %3.0f -> %.3f m2  OK  (matiere %.2f $/tour)"
                      % (prof, larg, haut, s, PX / 3))
