# -*- coding: utf-8 -*-
"""
Remplacer le tourillon bas avant (P08) par une marche fixe.

Proposition de Gabriel (05-08-2026) : le cale-pied O28 en hetre est un mauvais
premier appui — 28 mm de giron, rond, et il a fallu lui poser une goupille
anti-rotation PARCE QU'ON MARCHE DESSUS. Une planche a sa place.

Ce script chiffre la proposition avant de toucher au design gele :
  1. montees et girons, avant / apres
  2. piegeage (89-230) des vides crees ou supprimes
  3. collisions rainure / poignee basse
  4. nesting : ce que coute vraiment la piece en plus
  5. masse, visserie, cout

Python pur, hors Blender.
"""
import math

# ---------------------------------------------------------------- geometrie
TH = 18.0
DEPTH, HEIGHT, TOP_X = 460.0, 880.0, 185.0
W_IN = 364.0
PIECE_W = W_IN + 2 * 6.0          # 376, largeur d'une planche engagee en rainure
RAIL_W = W_IN                     # 364, largeur d'une traverse boulonnee
DADO_H = TH + 0.4
PENTE = TOP_X / HEIGHT            # 0.2102 : x du bord avant du flanc a la cote z

MIN_MONTEE, MAX_MONTEE = 85.0, 260.0
ZONE = (89.0, 230.0)              # piegeage tete/cou


def bord_avant(z):
    """x du montant avant incline a la hauteur z (hors conge R25 du pied)."""
    return PENTE * z


def etat(v):
    return ("OK torse" if v < ZONE[0] else
            "OK tete" if v > ZONE[1] else "zone 89-230")


print("=" * 72)
print("MARCHE FIXE BASSE — remplacement du tourillon P08")
print("=" * 72)

# ------------------------------------------------------------------ 1. plans
# V0.3 : marche mobile 160/210/260, plateau 320/380/440, cale-pied rond a 90.
# V0.4 : marche fixe a 90, marche mobile relevee, plateau inchange.
#   la marche mobile DOIT remonter : a 160 elle ne serait plus qu'a 70 mm
#   au-dessus de la marche fixe, sous le minimum de 85.
#   pas de 50 mm entre positions (contrainte de rainure), donc 180/230/280.
V03 = {'fixe': None, 'marche': {'A': 260.0, 'B': 210.0, 'C': 160.0},
       'plateau': {'A': 440.0, 'B': 380.0, 'C': 320.0},
       'nez_marche': 55.0, 'nez_fixe': None}
# La marche fixe est reculee de 35 mm par rapport a la mobile : c'est ce qui
# donne un giron. Meme piece (105 x 376, boulon au centre), autre rainure.
V04 = {'fixe': 90.0, 'marche': {'A': 280.0, 'B': 230.0, 'C': 180.0},
       'plateau': {'A': 440.0, 'B': 380.0, 'C': 320.0},
       'nez_marche': 60.0, 'nez_fixe': 25.0}

print("\n[1] MONTEES (admissible %.0f-%.0f mm)\n" % (MIN_MONTEE, MAX_MONTEE))
for nom, P in (("V0.3 (tourillon)", V03), ("V0.4 (marche fixe)", V04)):
    print("  %s" % nom)
    for cfg in "ABC":
        niv = [0.0] + ([P['fixe']] if P['fixe'] else []) \
              + [P['marche'][cfg], P['plateau'][cfg]]
        mont = [niv[i + 1] - niv[i] for i in range(len(niv) - 1)]
        bad = [m for m in mont if not MIN_MONTEE <= m <= MAX_MONTEE]
        print("    cfg %s : %s   max %3.0f   %s"
              % (cfg, " + ".join("%3.0f" % m for m in mont), max(mont),
                 "OK" if not bad else "<<< HORS PLAGE " + str(bad)))
    print()

print("[2] GIRON (recul du nez d'une marche a la suivante)\n")
print("  Le montant avant est incline a %.1f deg : le nez d'une marche qui"
      % math.degrees(math.atan(1.0 / PENTE)))
print("  affleure le profil recule de %.2f mm par mm de montee. Un escalier"
      % PENTE)
print("  n'est pas possible ici, c'est une echelle — comme tout le marche.\n")
for nom, P in (("V0.3", V03), ("V0.4", V04)):
    for cfg in ("A",):
        nez = []
        if P['fixe']:
            nez.append(("marche fixe", P['fixe'], P['nez_fixe']))
        nez.append(("marche mobile", P['marche'][cfg], P['nez_marche']))
        nez.append(("plateau", P['plateau'][cfg], 185.0))
        print("  %s cfg %s :" % (nom, cfg))
        for i in range(len(nez) - 1):
            g = nez[i + 1][2] - nez[i][2]
            r = nez[i + 1][1] - nez[i][1]
            print("     %-14s -> %-14s  montee %3.0f  giron %4.0f"
                  % (nez[i][0], nez[i + 1][0], r, g))
        print()

# --------------------------------------------------------------- 3. piegeage
print("[3] VIDES ET PIEGEAGE (regle : < 89 ou > 230 mm)\n")
print("  V0.3 — sous la marche mobile, un tunnel du sol jusqu'a son dessous :")
for cfg in "ABC":
    v = V03['marche'][cfg] - TH
    print("    cfg %s : %3.0f mm   %s" % (cfg, v, etat(v)))
print("\n  V0.4 — la marche fixe coupe ce tunnel en deux :")
for cfg in "ABC":
    v1 = V04['fixe'] - TH                      # sol -> dessous marche fixe
    v2 = V04['marche'][cfg] - TH - V04['fixe']  # dessus fixe -> dessous mobile
    print("    cfg %s : sol->fixe %3.0f mm (%s) | fixe->mobile %3.0f mm (%s)"
          % (cfg, v1, etat(v1), v2, etat(v2)))
print("\n  Verdict : le vide le plus haut passe de %.0f a %.0f mm."
      % (max(V03['marche'][c] for c in "ABC") - TH,
         max(V04['marche'][c] - TH - V04['fixe'] for c in "ABC")))
print("  Il reste dans la zone en A et B, comme aujourd'hui, mais il est")
print("  ouvert de part en part (avant/arriere) : ce n'est pas une ouverture")
print("  bornee. Meme statut qu'en V0.3 — pas de regression.\n")

# --------------------------------- 4. collision rainure basse / poignee basse
print("[4] COLLISION RAINURE DE LA MARCHE FIXE / POIGNEE BASSE\n")
rz0, rz1 = V04['fixe'] - DADO_H, V04['fixe']
rx1 = V04['nez_fixe'] + 105.0      # fond de rainure = bout de la planche (130)


def bord_gauche_poignee(x0, x1, z0, z1, z):
    """La poignee est un stade (r = demi-hauteur) : son bord gauche a la cote z
    n'est pas x0 mais le cercle du bout."""
    r = min(28.0, (x1 - x0) / 2.0, (z1 - z0) / 2.0)
    cz = z0 + r
    if abs(z - cz) >= r:
        return None
    return x0 + r - math.sqrt(r * r - (z - cz) ** 2)


print("  rainure de la marche fixe : x -20..%.0f, z %.1f..%.1f" % (rx1, rz0, rz1))
for nom, (px0, px1, pz0, pz1) in (("V0.3  x 130..400", (130.0, 400.0, 52.0, 108.0)),
                                  ("V0.4  x 150..400", (150.0, 400.0, 52.0, 108.0))):
    bords = [bord_gauche_poignee(px0, px1, pz0, pz1, z)
             for z in (rz0, V04['fixe'] - DADO_H / 2.0, rz1)]
    mini = min(b for b in bords if b is not None)
    pont = mini - rx1
    print("  poignee %s (%.0f x %.0f) : bord le plus avance x=%.1f  -> pont de bois %.1f mm  %s"
          % (nom, px1 - px0, pz1 - pz0, mini, pont,
             "OK" if pont >= 15.0 else "<<< LA RAINURE DEBOUCHE DANS LA POIGNEE"))
POIGNEE_V04 = (150.0, 400.0, 52.0, 108.0)
print("\n  retenu : poignee %.0f..%.0f, %.0f x %.0f mm, petit cote %s"
      % (POIGNEE_V04[0], POIGNEE_V04[1], POIGNEE_V04[1] - POIGNEE_V04[0],
         POIGNEE_V04[3] - POIGNEE_V04[2], etat(POIGNEE_V04[3] - POIGNEE_V04[2])))
print("     bord droit -> lamure du boulon bas de P09 (x 429, O12) : %.0f mm  %s"
      % (429.0 - 6.0 - POIGNEE_V04[1],
         "OK >= 12" if 429.0 - 6.0 - POIGNEE_V04[1] >= 12.0 else "<<< TROP PRES"))
print("     boulon de la marche fixe (x %.0f, lamure O12) -> poignee : %.0f mm  OK"
      % (V04['nez_fixe'] + 52.5, POIGNEE_V04[0] - (V04['nez_fixe'] + 52.5 + 6.0)))

# ------------------------------------------------- 5. conflits entre rainures
print("\n[5] RAINURES DU FLANC\n")
niveaux = [("fixe", V04['fixe'], -20.0, V04['nez_fixe'] + 105.0)] \
    + [("marche %s" % c, V04['marche'][c], -20.0, V04['nez_marche'] + 105.0)
       for c in "CBA"] \
    + [("plateau %s" % c, V04['plateau'][c], 185.0, DEPTH + 20.0) for c in "CBA"]
conf = 0
for i in range(len(niveaux)):
    for j in range(i + 1, len(niveaux)):
        a, b = niveaux[i], niveaux[j]
        dz = min(a[1], b[1]) - max(a[1] - DADO_H, b[1] - DADO_H)
        dx = min(a[3], b[3]) - max(a[2], b[2])
        if dz > 0 and dx > 0:
            print("  <<< CONFLIT %s / %s" % (a[0], b[0]))
            conf += 1
meme_x = sorted(n[1] for n in niveaux if n[2] < 0)
ecarts = [meme_x[i + 1] - meme_x[i] for i in range(len(meme_x) - 1)]
print("  %d rainures par flanc (6 en V0.3)" % len(niveaux))
print("  colonne avant : %s -> ecart mini %.0f mm  %s"
      % ("/".join("%.0f" % v for v in meme_x), min(ecarts),
         "OK >= 50" if min(ecarts) >= 50.0 else "<<< SOUS 50"))
print("  collisions : %d" % conf)
print("  marche mobile a %.0f : bord avant du flanc a x=%.1f, nez a x=%.0f  %s"
      % (V04['marche']['A'], bord_avant(V04['marche']['A']), V04['nez_marche'],
         "OK, elle affleure" if V04['nez_marche'] >= bord_avant(V04['marche']['A'])
         else "<<< ELLE DEBORDE"))
print("  marche fixe a %.0f  : bord avant du flanc a x=%.1f, nez a x=%.0f  %s"
      % (V04['fixe'], bord_avant(V04['fixe']), V04['nez_fixe'],
         "OK, retrait %.1f mm" % (V04['nez_fixe'] - bord_avant(V04['fixe']))
         if V04['nez_fixe'] >= bord_avant(V04['fixe']) else "<<< ELLE DEBORDE"))
print("  les deux marches sont LA MEME PIECE : 105 x 376, boulon au centre")
print("  (a 52.5 du nez). Seule la rainure change de place dans le flanc.")

# ----------------------------------------------------------------- 6. nesting
print("\n[6] NESTING — feuille 1220 x 2440, saignee 6 mm\n")
FW, FL, S = 1220.0, 2440.0, 6.0
rangs = int(FL // (HEIGHT + S))
bande = FL - rangs * (HEIGHT + S)
paire = 2 * DEPTH - TOP_X + S
solo = DEPTH + S
flancs_rangee = 2 + int((FW - paire) // solo)
print("  flancs : %d rangees de %.0f mm, %d flancs/rangee (paire tete-beche"
      % (rangs, HEIGHT + S, flancs_rangee))
print("           %.0f + 1 seul %.0f = %.0f / %.0f, marge %.0f mm)"
      % (paire, solo, paire + solo, FW, FW - paire - solo))
print("  -> %d flancs = %d tours par feuille, bande libre %.0f mm\n"
      % (flancs_rangee * rangs, flancs_rangee * rangs // 2, bande))


def bandes(pieces, n_tours=3):
    """Hauteur de bande necessaire. Une piece (a x b) peut etre posee a plat
    (hauteur a, largeur b) ou tournee (hauteur b, largeur a). On empile par
    bandes homogenes en hauteur, 3 tours a la fois."""
    tot = 0.0
    detail = []
    for nom, a, b, n in pieces:
        # pose tournee : la grande dimension fait la hauteur de bande
        h, w = max(a, b), min(a, b)
        par_bande = int(FW // (w + S))
        nb = math.ceil(n * n_tours / par_bande)
        cout_tourne = nb * (h + S)
        # pose a plat : la petite dimension fait la hauteur de bande
        h2, w2 = min(a, b), max(a, b)
        par_bande2 = int(FW // (w2 + S))
        nb2 = math.ceil(n * n_tours / par_bande2)
        cout_plat = nb2 * (h2 + S)
        if cout_plat <= cout_tourne:
            tot += cout_plat
            detail.append((nom, n * n_tours, nb2, h2 + S, par_bande2, cout_plat))
        else:
            tot += cout_tourne
            detail.append((nom, n * n_tours, nb, h + S, par_bande, cout_tourne))
    return tot, detail


# la marche mobile et la marche fixe sont LA MEME REFERENCE (105 x 376),
# comme P07 et P09 le sont deja : une piece de plus, pas une reference de plus.
ACC_V03 = [("plateau 275x376", 275.0, PIECE_W, 1),
           ("marche 110x376", 110.0, PIECE_W, 1),
           ("P07=P09 110x364", 110.0, RAIL_W, 2)]
ACC_V04 = [("plateau 275x376", 275.0, PIECE_W, 1),
           ("marche 105x376 x2", 105.0, PIECE_W, 2),
           ("P07=P09 110x364", 110.0, RAIL_W, 2)]

for nom, acc in (("V0.3", ACC_V03), ("V0.4", ACC_V04)):
    tot, det = bandes(acc)
    print("  %s — accessoires de 3 tours :" % nom)
    for d in det:
        print("     %-20s %2d pieces, %d bande(s) de %3.0f mm (%d/bande) = %3.0f mm"
              % (d[0], d[1], d[2], d[3], d[4], d[5]))
    print("     total %3.0f mm sur %.0f de bande libre -> %s (marge %+.0f mm)\n"
          % (tot, bande, "TIENT" if tot <= bande else "NE TIENT PAS", bande - tot))

tot03, _ = bandes(ACC_V03)
tot04, _ = bandes(ACC_V04)
# feuille mixte : quelques feuilles sans flanc, uniquement des accessoires
acc_par_tour = tot04 / 3.0
tours_flancs = flancs_rangee * rangs / 2.0            # par feuille type "2 rangees"
tours_acc_2r = bande / acc_par_tour
tours_acc_0r = FL / acc_par_tour
# fraction f de feuilles "accessoires seuls"
f = (tours_flancs - tours_acc_2r) / (tours_acc_0r + tours_flancs - tours_acc_2r)
rendement = tours_flancs * (1 - f)
print("  Le nesting a une feuille ne tient plus. Sur un lot, on melange :")
print("     feuille A (2 rangees de flancs) : %.2f tours de flancs, %.2f d'accessoires"
      % (tours_flancs, tours_acc_2r))
print("     feuille B (accessoires seuls)   : %.2f tours d'accessoires" % tours_acc_0r)
print("     1 feuille B pour %.0f feuilles A -> %.3f tour/feuille"
      % ((1 - f) / f, rendement))
print("     V0.3 : 3.000 tour/feuille   V0.4 : %.3f   -> matiere +%.1f %%"
      % (rendement, (3.0 / rendement - 1.0) * 100.0))

# ------------------------------------------------------- 7. masse, visserie
print("\n[7] MASSE, VISSERIE, COUT\n")
RHO_CP, RHO_HETRE = 680e-9, 710e-9
v_marche = 105.0 * PIECE_W * TH
m_marche = v_marche * RHO_CP
v_tour = math.pi * 14.0 ** 2 * RAIL_W
m_tour = v_tour * RHO_HETRE
print("  + 1 marche cp 105x376x18 .......... +%.2f kg (x=112, z=81)" % m_marche)
print("  - 1 tourillon hetre O28 x 364 ..... -%.2f kg" % m_tour)
print("  = %+.2f kg  (11.8 -> %.1f kg)" % (m_marche - m_tour, 11.8 + m_marche - m_tour))
print("  boulons M6 : 16 -> 16 (la marche fixe reprend les 2 du tourillon)")
print("  ecrous barillets : 16 -> 16")
print("  goupilles O4 : 4 -> 2 (plus de tourillon a bloquer en bas)")
print("  percages par flanc : 12 -> 12 ; trous borgnes de goupille : 2 -> 1")
print("  rainures par flanc : 6 -> 7 (+1 passe de ~0.4 min)")
print("  matiere +%.1f %% sur ~13 $ sortie usine = +%.2f $"
      % ((3.0 / rendement - 1.0) * 100.0, 13.0 * (3.0 / rendement - 1.0)))
print("  hetre economise ~ -0.60 $, 2 goupilles ~ -0.10 $")
print("  -> cout net proche de zero, la piece se paie sur le tourillon supprime")

print("\n" + "=" * 72)
print("VERDICT")
print("=" * 72)
print("""
  POUR
   . le premier appui devient une vraie marche : giron 105 mm au lieu de 28,
     plat au lieu de rond. La goupille anti-rotation du cale-pied etait
     l'aveu que la piece etait mal choisie — on marchait sur un rouleau.
   . la montee maximale tombe de 260 a 190 mm (config A) : c'est LE gain.
     260 mm etait assume comme "le concurrent le fait", pas comme un bon
     chiffre pour un enfant de 18 mois.
   . la marche fixe est un panneau en rainure boulonne : une liaison rigide
     de plus en bas, la ou le tourillon monoboulon n'etait qu'une bielle.
   . meme reference que la marche mobile (105 x 376, boulon au centre) :
     une piece de plus, zero reference de plus. La rainure basse est
     reculee de 35 mm, c'est elle qui fait le giron — pas la piece.
   . le lest peut descendre sous la marche FIXE : il ne bouge plus jamais,
     et la marche mobile perd 2.26 kg a manipuler a chaque reconfiguration.

  CONTRE / A PAYER
   . la marche mobile doit remonter (160/210/260 -> 180/230/280) sinon la
     montee de la config C tombe a 70 mm. Le nez passe de 55 a 60 mm.
   . la poignee basse doit reculer (130..400 -> 150..400) : la rainure de
     la marche fixe debouchait dedans. Elle garde 250 mm de long.
   . le nesting a 3 tours/feuille tombe : il faut melanger les feuilles.
     Cout reel : +2 a 3 %% de matiere, pas la perte de la 3e tour.
   . V0.3 est un design GELE et audite : ceci est une V0.4, a re-auditer et
     a re-photographier (fiches boutique, animations).
""")
