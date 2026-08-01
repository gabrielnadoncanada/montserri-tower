# -*- coding: utf-8 -*-
"""
Combien de tours par feuille, selon le FORMAT de panneau ?

Le calcul precedent supposait du 4 x 8 pieds. Or le contreplaque de bouleau se
vend aussi en 5 x 5 (baltique), en 4 x 10 et en 1250 x 2500 metrique — et le
nombre de tours par feuille change completement, parce qu'il depend d'un
nombre ENTIER de flancs qui rentrent en largeur.
"""
S = 6.0                                   # saignee
DEPTH, HEIGHT = 400.0, 880.0
# accessoires : (profondeur, largeur)
ACC = [("plateau", 255.0, 376.0), ("marche", 110.0, 376.0),
       ("P07", 137.0, 364.0), ("P09", 90.0, 364.0)]
S_ACC = sum(a * b for _, a, b in ACC) / 1e6

FORMATS = [("4 x 8 pi", 1220.0, 2440.0, 150.0),
           ("5 x 5 pi (baltique)", 1525.0, 1525.0, 120.0),
           ("4 x 10 pi", 1220.0, 3050.0, 185.0),
           ("5 x 10 pi", 1525.0, 3050.0, 280.0),
           ("1250 x 2500 metrique", 1250.0, 2500.0, 155.0)]


def combinaisons(W, L):
    """(nb de flancs, largeur de bande, hauteur de bande restante) pour chaque
    nombre de rangees envisageable, dans les deux orientations.

    PIEGE : prendre le maximum de flancs est un piege. Sacrifier une rangee
    libere une bande entiere, et sans bande les accessoires n'ont nulle part
    ou aller — on se retrouve avec zero tour complete."""
    a, b = DEPTH + S, HEIGHT + S
    out = []
    for larg, haut in ((a, b), (b, a)):
        par_rangee = int(W // larg)
        if par_rangee == 0:
            continue
        for r in range(int(L // haut), 0, -1):
            out.append((par_rangee * r, W, L - r * haut))
    return out


def accessoires_tiennent(W, reste, n):
    """Range les accessoires de n tours en bandes, orientation choisie."""
    y = 0.0
    # bande 1 : plateaux et marches, hauteur = 376 + saignee
    h1 = 376.0 + S
    if n * (255.0 + S) + n * (110.0 + S) > W:
        return False
    y += h1
    # bande 2 : P07 couches, hauteur = 137 + saignee
    y += 137.0 + S
    if n * (364.0 + S) > W:
        return False
    # bande 3 : P09 couches
    y += 90.0 + S
    if n * (364.0 + S) > W:
        return False
    return y <= reste


print("=== tours par feuille selon le format ===\n")
print("format                  surface   flancs   tours   $/feuille   $/tour")
for nom, W, L, px in FORMATS:
    best = (0, 0)
    for nf, bw, reste in combinaisons(W, L):
        t = nf // 2
        while t > 0 and not accessoires_tiennent(bw, reste, t):
            t -= 1
        if t > best[0]:
            best = (t, nf)
    t, nf = best
    surf = W * L / 1e6
    if t == 0:
        print("  %-22s %.2f m2    %2d      aucune" % (nom, surf, nf))
        continue
    print("  %-22s %.2f m2    %2d       %d      %6.0f      %6.2f"
          % (nom, surf, nf, t, px, px / t))

print("\n=== detail du 5 x 5, le format courant du bouleau baltique ===\n")
W, L = 1525.0, 1525.0
a, b = DEPTH + S, HEIGHT + S
print("  flanc %.0f x %.0f + saignee : %.0f x %.0f" % (DEPTH, HEIGHT, a, b))
print("  %.0f / %.0f = %.2f -> %d colonnes" % (W, a, W / a, int(W // a)))
print("  %.0f / %.0f = %.2f -> %d rangee(s)" % (L, b, L / b, int(L // b)))
print("  soit %d flancs, donc %d tour(s) et un flanc perdu"
      % (int(W // a) * int(L // b), int(W // a) * int(L // b) // 2))
print("\n  a 3 flancs par feuille, 2 feuilles donnent 6 flancs = 3 tours :")
print("     %.2f feuille par tour -> %.2f $" % (2.0 / 3.0, 120.0 * 2.0 / 3.0))
print("     mais il faut verifier que les accessoires de 3 tours tiennent")
print("     dans les deux bandes restantes (%.2f m2 au total)"
      % (2 * W * (L - int(L // b) * b) / 1e6))
print("     accessoires de 3 tours : %.2f m2" % (3 * S_ACC))
