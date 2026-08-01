# -*- coding: utf-8 -*-
"""
Ou part l'argent dans la V0.3 ?

On chiffre a partir des PARAMETRES, pas des maillages : apres booleens les
longueurs de coupe ne sont plus lisibles proprement. Les prix sont des ordres
de grandeur (Quebec, petite serie), pas un devis — c'est la REPARTITION qui
compte, elle est robuste meme si les prix bougent.
"""
import math

TH, DEPTH, HEIGHT, TOP_X = 18.0, 400.0, 880.0, 185.0
W_IN, PIECE_W = 364.0, 376.0
DADO_L, DADO_P, FRAISE = 18.4, 6.0, 6.0
GRIP_STEP, GRIP_MARGE = 15.0, 20.0

# --- prix unitaires -------------------------------------------------------
PX_FEUILLE = 150.0        # contreplaque bouleau BB 18 mm, 1220 x 2440
PX_HEURE = 75.0           # heure machine CNC, operateur compris
PX_PAIRE = 1.10           # boulon M6 six pans creux + ecrou barillet
PX_TOURILLON = 5.00       # hetre O28, 424 mm
PX_FINITION = 3.50        # par m2 de surface developpee, deux couches
AVANCE = 4500.0           # mm/min en fraisage
T_PERCAGE = 3.0           # s par trou, approche et retrait compris
T_OUTIL = 30.0            # s par changement d'outil

# --- pieces a plat --------------------------------------------------------
PIECES = [("P01 flanc gauche", DEPTH, HEIGHT), ("P02 flanc droit", DEPTH, HEIGHT),
          ("P03 plateau", 240.0, PIECE_W), ("P05 marche", 150.0, PIECE_W),
          ("P07 planche arriere", 137.0, W_IN),
          ("P09 traverse basse", 90.0, W_IN)]

surface = sum(a * b for _, a, b in PIECES) / 1e6
print("=== MATIERE ===")
for n, a, b in PIECES:
    print("  %-20s %4.0f x %3.0f = %.3f m2" % (n, a, b, a * b / 1e6))
print("  surface des pieces      : %.3f m2" % surface)
# PIEGE : le taux d'imbrication forfaitaire ment. On achete des feuilles
# entieres, donc seul un nombre ENTIER de tours par feuille compte.
# Placement verifie a la main dans etude_nesting_v2.py.
TOURS_PAR_FEUILLE = 3
cout_mat = PX_FEUILLE / TOURS_PAR_FEUILLE
print("  %d tours par feuille (placement verifie) -> %.2f $\n"
      % (TOURS_PAR_FEUILLE, cout_mat))

# --- usinage --------------------------------------------------------------
passes_ep = math.ceil(TH / 9.0)                 # 2 passes pour traverser 18 mm
passes_dado = math.ceil(DADO_L / FRAISE) * math.ceil(DADO_P / 3.0)

perim_flanc = DEPTH + HEIGHT + (DEPTH - TOP_X) + math.hypot(TOP_X, HEIGHT)
ouvertures = 2 * (240.0 + 56.0) + 2 * 2 * (60.0 + 320.0)
perim_autres = sum(2 * (a + b) for n, a, b in PIECES[2:])

# rainures d'assemblage : 1 niveau pour P05, 2 pour P04, 3 pour P03
dados = 3 * 190.0 + 3 * 255.0

# rainures antiderapantes, 3 mm de large et 1 mm de fond, une seule passe
grip = 0.0        # rainures antiderapantes supprimees (nettoyage cuisine)

OPS = [("contournage des flancs", 2 * perim_flanc * passes_ep),
       ("ouvertures des flancs", 2 * ouvertures * passes_ep),
       ("rainures d'assemblage", 2 * dados * passes_dado),
       ("contournage des autres pieces", perim_autres * passes_ep),
       ("rainures antiderapantes", grip)]

print("=== USINAGE ===")
total_min = 0.0
lignes = []
for nom, mm in OPS:
    t = mm / AVANCE
    total_min += t
    lignes.append((nom, mm, t))

n_trous = 2 * 12 * 2 + 2 * 4 + 2 * 8 + 2 * 4        # flancs (trou + lamure), planches, traverses
t_perc = n_trous * T_PERCAGE / 60.0
total_min += t_perc
lignes.append(("percages (%d)" % n_trous, 0.0, t_perc))
t_out = 5 * T_OUTIL / 60.0
total_min += t_out
lignes.append(("changements d'outil", 0.0, t_out))

for nom, mm, t in sorted(lignes, key=lambda x: -x[2]):
    print("  %-32s %7.0f mm  %5.1f min  %6.2f $"
          % (nom, mm, t, t / 60.0 * PX_HEURE))
cout_usi = total_min / 60.0 * PX_HEURE
print("  TOTAL                                       %5.1f min  %6.2f $\n"
      % (total_min, cout_usi))

# --- quincaillerie et finition -------------------------------------------
cout_qui = 16 * PX_PAIRE + 2 * PX_TOURILLON
dev = 2 * surface + (2 * perim_flanc + perim_autres + ouvertures * 2) * TH / 1e6
cout_fin = dev * PX_FINITION
print("=== QUINCAILLERIE ===")
print("  16 boulons + 16 ecrous barillets : %.2f $" % (16 * PX_PAIRE))
print("  tourillon hetre                  : %.2f $\n" % PX_TOURILLON)
print("=== FINITION ===")
print("  surface developpee %.2f m2       : %.2f $\n" % (dev, cout_fin))

# --- synthese -------------------------------------------------------------
postes = [("usinage CNC", cout_usi), ("matiere", cout_mat),
          ("quincaillerie", cout_qui), ("finition", cout_fin)]
tot = sum(c for _, c in postes)
print("=== OU PART L'ARGENT ===")
for nom, c in sorted(postes, key=lambda x: -x[1]):
    print("  %-16s %6.2f $   %4.1f %%" % (nom, c, 100 * c / tot))
print("  %-16s %6.2f $" % ("COUT DIRECT", tot))
