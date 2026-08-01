# -*- coding: utf-8 -*-
"""
Contrainte nouvelle : les TROIS planches restent montees dans les deux
configurations. Aucune piece a ranger dans un placard.

On enumere les jeux de niveaux admissibles en bornant chaque hauteur par
l'ergonomie avant de boucler — l'enumeration brute est inutilisable.
"""
ECART, MMAX = 45.0, 170.0
PAS = 5.0


def gamme(lo, hi):
    lo = int(-(-lo // PAS)) * int(PAS)
    return [x for x in range(lo, int(hi) + 1, int(PAS))]


def mont(n):
    n = [0.0] + list(n)
    return [n[i + 1] - n[i] for i in range(len(n) - 1)]


def solve(p05_pairs, mmin, n_niveaux):
    best = []
    for a5, b5 in p05_pairs:
        for a4 in gamme(a5 + mmin, a5 + MMAX):
            for a3 in gamme(a4 + mmin, a4 + MMAX):
                for b4 in gamme(b5 + mmin, b5 + MMAX):
                    if abs(b4 - a4) < ECART and b4 != a4:
                        continue
                    for b3 in gamme(b4 + mmin, b4 + MMAX):
                        niv = sorted(set([a5, b5, a4, b4, a3, b3]))
                        if len(niv) != n_niveaux:
                            continue
                        if any(niv[i + 1] - niv[i] < ECART
                               for i in range(len(niv) - 1)):
                            continue
                        if b3 <= a3:
                            continue
                        cG, cP = mont([b5, b4, b3]), mont([a5, a4, a3])
                        t = cG + cP
                        if max(t) > MMAX:
                            continue
                        best.append((-(b3 - a3), max(t), -min(t),
                                     a5, b5, a4, b4, a3, b3, cG, cP))
    best.sort()
    return best


def montre(titre, res, n):
    print("\n%s" % titre)
    if not res:
        print("   AUCUNE solution")
        return
    pl, mx, mn, a5, b5, a4, b4, a3, b3, cG, cP = res[0]
    niv = sorted(set([a5, b5, a4, b4, a3, b3]))
    print("   %d rainures %s" % (n, " ".join("%.0f" % v for v in niv)))
    print("   plage plateau %3.0f mm | montee max %3.0f | montee mini %3.0f"
          % (-pl, mx, -mn))
    print("   GRANDE  %3.0f / %3.0f / %3.0f   montees %s"
          % (b5, b4, b3, " / ".join("%3.0f" % v for v in cG)))
    print("   PETITE  %3.0f / %3.0f / %3.0f   montees %s"
          % (a5, a4, a3, " / ".join("%3.0f" % v for v in cP)))


# --- 5 rainures : marche basse fixe --------------------------------------
for mmin in (85.0, 100.0, 110.0):
    montre("5 rainures, marche basse fixe a 165, montee mini %.0f mm" % mmin,
           solve([(165.0, 165.0)], mmin, 5), 5)

# --- 6 rainures : marche basse reglable ----------------------------------
# la lamure la plus haute de la traverse basse est a Z95 : le fond de la
# rainure la plus basse doit rester au-dessus de 95 + 6 + 20 = 121 mm
paires = [(a, b) for a in gamme(140.0, 170.0) for b in gamme(140.0, 170.0)
          if b - a >= ECART]
print("\npaires marche basse admissibles (fond de rainure >= 121 mm) : %d" % len(paires))
paires_basses = [(a, b) for a in gamme(121.0 + 18.4, 170.0)
                 for b in gamme(121.0 + 18.4, 170.0) if b - a >= ECART]
for mmin in (100.0, 110.0):
    montre("6 rainures, marche basse reglable, montee mini %.0f mm" % mmin,
           solve(paires_basses, mmin, 6), 6)
