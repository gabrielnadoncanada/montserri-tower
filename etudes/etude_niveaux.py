# -*- coding: utf-8 -*-
"""
Placement des niveaux de rainure sous la contrainte :
  chaque planche va jusqu'au BOUT de sa rainure
  -> une rainure ne sert qu'a UNE planche
  -> deux planches ne partagent jamais une hauteur

On enumere les jeux de niveaux admissibles et on garde les meilleurs.

Regles :
  ecart mini entre deux rainures : 45 mm (rainure 18,4 + 26,6 de matiere)
  montee mini utile              : 90 mm  (en dessous, la marche ne sert a rien)
  montee maxi                    : 170 mm (jambe d'un enfant de 18 mois)
"""
ECART_MIN, MONTEE_MIN, MONTEE_MAX = 45.0, 90.0, 170.0
P05 = 165.0                      # marche basse, fixe
PAS = 5.0


def montees(niveaux):
    n = [0.0] + list(niveaux)
    return [n[i + 1] - n[i] for i in range(len(n) - 1)]


def ok(m):
    return all(MONTEE_MIN <= v <= MONTEE_MAX for v in m)


def ecarts_ok(levels):
    s = sorted(levels)
    return all(s[i + 1] - s[i] >= ECART_MIN for i in range(len(s) - 1))


sols = []
rng = [x * PAS for x in range(int(210 / PAS), int(500 / PAS) + 1)]

# A : P05 + marche haute a1 + plateforme 465
# B : P05 + marche haute a2 + plateforme p2
# C : P05 + plateforme p3   (marche haute retiree)
for a1 in rng:
    if not ok(montees([P05, a1, 465.0])):
        continue
    for p3 in rng:
        if not ok(montees([P05, p3])):
            continue
        for p2 in rng:
            for a2 in rng:
                if not ok(montees([P05, a2, p2])):
                    continue
                lv = [P05, a1, a2, p2, p3, 465.0]
                if len(set(lv)) != 6 or not ecarts_ok(lv):
                    continue
                mm = (montees([P05, a1, 465.0]) + montees([P05, a2, p2]) +
                      montees([P05, p3]))
                plage = 465.0 - min(p2, p3)
                sols.append((max(mm), -plage, a1, a2, p2, p3))

sols.sort()
print("3 CONFIGURATIONS, 6 niveaux distincts")
print("solutions admissibles : %d" % len(sols))
if sols:
    print("\n%-6s %-9s %-9s %-9s %-9s %s"
          % ("", "A", "B", "C", "montee max", "plage plateforme"))
    vus = set()
    for s in sols:
        cle = (s[2], s[3], s[4], s[5])
        if cle in vus:
            continue
        vus.add(cle)
        mmax, mplage, a1, a2, p2, p3 = s
        print("  A %3.0f/%3.0f/%3.0f   B %3.0f/%3.0f/%3.0f   C %3.0f/%3.0f"
              "      max %3.0f   plage %3.0f"
              % (P05, a1, 465.0, P05, a2, p2, P05, p3, mmax, -mplage))
        if len(vus) >= 8:
            break

# --- variante a 2 configurations -----------------------------------------
print("\n2 CONFIGURATIONS, 4 niveaux distincts")
best = []
for a1 in rng:
    if not ok(montees([P05, a1, 465.0])):
        continue
    for p3 in rng:
        if not ok(montees([P05, p3])):
            continue
        lv = [P05, a1, p3, 465.0]
        if len(set(lv)) != 4 or not ecarts_ok(lv):
            continue
        mm = montees([P05, a1, 465.0]) + montees([P05, p3])
        best.append((max(mm), -(465.0 - p3), a1, p3))
best.sort()
print("solutions admissibles : %d" % len(best))
for mmax, mplage, a1, p3 in best[:5]:
    print("  A %3.0f/%3.0f/%3.0f   C %3.0f/%3.0f      max %3.0f   plage %3.0f  "
          "-> 4 rainures/flanc"
          % (P05, a1, 465.0, P05, p3, mmax, -mplage))
