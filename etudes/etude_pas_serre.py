# -*- coding: utf-8 -*-
"""
Approche de la tour de reference : pas serre et regulier (70 mm entre niveaux
de plateau, 80 mm entre niveaux de marche) plutot que d'ecarter au maximum.

On cherche 3 configurations avec les TROIS planches montees a chaque fois.
  plateau      : 3 positions
  marche haute : 2 positions, dont une reutilisee par deux configurations
  marche basse : fixe
"""
ECART, MMAX, MMIN = 45.0, 170.0, 80.0
P05, PAS = 165.0, 5.0


def mont(p05, q, p):
    return [p05, q - p05, p - q]


def ok(m):
    return all(MMIN <= v <= MMAX for v in m)


def gam(lo, hi):
    return [x * PAS for x in range(int(-(-lo // PAS)), int(hi // PAS) + 1)]


sols = []
for p1 in gam(250.0, 420.0):                       # plateau bas
    for pas_p in gam(45.0, 90.0):                  # pas entre positions de plateau
        p2, p3 = p1 + pas_p, p1 + 2 * pas_p
        if p3 > 500.0:
            continue
        for q1 in gam(P05 + MMIN, 380.0):          # marche haute, position basse
            for q2 in gam(q1 + ECART, 380.0):      # marche haute, position haute
                niv = sorted(set([P05, q1, q2, p1, p2, p3]))
                if len(niv) != 6:
                    continue
                if any(niv[i + 1] - niv[i] < ECART for i in range(5)):
                    continue
                # chaque position de plateau doit trouver une marche compatible
                choix = []
                for p in (p1, p2, p3):
                    cand = [q for q in (q1, q2) if ok(mont(P05, q, p))]
                    if not cand:
                        break
                    # on prend la marche qui equilibre le mieux les deux montees
                    cand.sort(key=lambda q: abs((q - P05) - (p - q)))
                    choix.append((p, cand[0]))
                if len(choix) != 3:
                    continue
                toutes = [v for p, q in choix for v in mont(P05, q, p)]
                sols.append((-(p3 - p1), max(toutes), -min(toutes),
                             pas_p, q1, q2, choix))

sols.sort()
print("3 CONFIGURATIONS, 3 planches montees, 6 rainures")
print("%d jeux admissibles\n" % len(sols))
vus = set()
for pl, mx, mn, pas_p, q1, q2, choix in sols:
    cle = (pas_p, q1, q2, choix[0][0])
    if cle in vus:
        continue
    vus.add(cle)
    niv = sorted(set([P05, q1, q2] + [p for p, q in choix]))
    print("amplitude %3.0f mm | pas plateau %2.0f | montee %3.0f-%3.0f"
          % (-pl, pas_p, -mn, mx))
    print("   rainures : %s" % "  ".join("%.0f" % v for v in niv))
    for i, (p, q) in enumerate(sorted(choix, reverse=True)):
        m = mont(P05, q, p)
        print("   config %s : plateau %3.0f  marche %3.0f  montees %s  garde-corps %3.0f"
              % ("ABC"[i], p, q, " / ".join("%3.0f" % v for v in m), 900.0 - p))
    if len(vus) >= 4:
        break
