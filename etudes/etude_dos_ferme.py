# -*- coding: utf-8 -*-
"""
Faut-il fermer le dos de la tour ?

Question de Gabriel, 05-08-2026. Aujourd'hui le dos n'est ferme que par P07
(dossier, z 758..868) et P09 (traverse basse, z 30..140). Entre le plateau et
le bas de P07 il y a un vide de 318 a 438 mm selon la configuration.

L'audit le declare "OK tete" parce qu'il est PLUS GRAND que 230 mm : la tete
passe librement, donc pas de coincement. Mais "pas de coincement" n'est pas
"pas de chute". Un enfant accroupi ou assis sur le plateau peut sortir a
reculons sous le dossier. Le seul chose qui ferme ce vide aujourd'hui, c'est
LE COMPTOIR — c'est-a-dire une hypothese d'usage, pas une piece.

Ce script compare trois reponses :
  OUVERT   l'etat actuel
  PARTIEL  une barre intermediaire
  FERME    un panneau de dos

Cotes mesurees de la V0.4 reprises telles quelles (audit_V0-4.py du 05-08).
"""
import math

G = 9.81
TH, W_IN = 18.0, 364.0
PIV_AR, PIV_AV = 458.0, 25.6
M_TOUR, CDG_X = 12.81, 241.0
P07_Z0, P07_Z1, P07_X = 758.0, 868.0, 439.0
PLATEAUX = {'A': 440.0, 'B': 380.0, 'C': 320.0}
ENFANTS = {'A': (800.0, 11.0), 'B': (900.0, 14.0), 'C': (1000.0, 17.0)}
K_CDG = 0.58
X_PIRE = 380.0
RHO_CP = 680e-9
ZONE = (89.0, 230.0)


def etat(v):
    return ("OK tete" if v > ZONE[1] else
            "OK torse" if v < ZONE[0] else "<<< ZONE 89-230")


def bascule(m_sup, x_sup, cfg):
    """Force horizontale de basculement arriere avec une masse ajoutee."""
    taille, poids = ENFANTS[cfg]
    z = PLATEAUX[cfg] + K_CDG * taille
    mt = M_TOUR + m_sup
    gx = (CDG_X * M_TOUR + x_sup * m_sup) / mt if m_sup else CDG_X
    g_tot = (gx * mt + X_PIRE * poids) / (mt + poids)
    return (mt + poids) * G * (PIV_AR - g_tot) / z


print("=" * 76)
print("FERMER LE DOS DE LA TOUR ?")
print("=" * 76)

# ---------------------------------------------------------------- 1. ouvert
print("\n[1] ETAT ACTUEL — dos ouvert\n")
print("  cfg   plateau  vide plateau -> bas du dossier   piegeage   sortie ?")
for cfg in "ABC":
    v = P07_Z0 - PLATEAUX[cfg]
    print("   %s     %3.0f            %3.0f mm                  %-9s  %s"
          % (cfg, PLATEAUX[cfg], v, etat(v),
             "OUI, l'enfant passe" if v > 230.0 else "non"))
print("""
  Le vide est declare conforme PARCE QU'il est trop grand pour coincer une
  tete. C'est la meme cote qui le rend traversable : un enfant accroupi sort
  a reculons. Le comptoir le ferme — mais le comptoir est une hypothese
  d'usage, pas une piece du produit. Tour au milieu de la piece, il n'y a
  plus rien.
""")

# --------------------------------------------------------------- 2. partiel
print("[2] UNE BARRE INTERMEDIAIRE\n")
print("  Une barre coupe le vide en deux. Chaque moitie doit rester < 89 ou")
print("  > 230. On balaie toutes les hauteurs de barre possibles :\n")
for ep, nom in ((28.0, "tourillon O28"), (110.0, "planche 110")):
    ok_partout = []
    for z_bas in range(int(PLATEAUX['C']) + 10, int(P07_Z0 - ep), 5):
        bon = True
        for cfg in "ABC":
            if z_bas < PLATEAUX[cfg]:          # la barre serait sous le plateau
                bon = False
                break
            g1 = z_bas - PLATEAUX[cfg]
            g2 = P07_Z0 - (z_bas + ep)
            if not (g1 < ZONE[0] or g1 > ZONE[1]):
                bon = False
            if not (g2 < ZONE[0] or g2 > ZONE[1]):
                bon = False
        if bon:
            ok_partout.append(z_bas)
    print("    %-16s : %s"
          % (nom, "%d positions valables : %s" % (len(ok_partout), ok_partout)
             if ok_partout else
             "AUCUNE position ne convient aux 3 configurations"))
print("""
  ATTENTION AU PIEGE DE LECTURE. Le balayage trouve des positions valables
  pour un tourillon (vers z = 700), et une premiere lecture ferait croire que
  le probleme est resolu. Il ne l'est pas : ces positions ne sont conformes
  QUE PARCE QUE le grand vide restant depasse 230 mm. Or c'est exactement ce
  vide-la, celui par lequel l'enfant sort. On aurait ajoute une piece qui
  passe l'audit sans rien fermer.

  Pour VRAIMENT fermer, il faut que tous les vides tombent sous 89 mm. En
  config C il y a 438 mm a combler : avec des tourillons O28 il en faudrait
  quatre, et leurs positions devraient encore tenir dans les configs A et B
  ou le plateau est 60 et 120 mm plus haut.

  -> une fermeture PARTIELLE est soit inutile, soit aussi lourde qu'un
     panneau. C'est ouvert, ou c'est ferme.
""")
print("  Verification : combien de barres pour que TOUT tombe sous 89 mm ?")
for cfg in "ABC":
    v = P07_Z0 - PLATEAUX[cfg]
    for n in range(1, 8):
        if (v - n * 28.0) / (n + 1) < ZONE[0]:
            print("    cfg %s : %3.0f mm a combler -> %d tourillons O28"
                  % (cfg, v, n))
            break
print()

# ----------------------------------------------------------------- 3. ferme
print("[3] PANNEAU DE DOS — ce que ca coute\n")
# il doit couvrir depuis le plateau le PLUS BAS, et il remplace P07
Z0 = PLATEAUX['C']
Z1 = P07_Z1
h = Z1 - Z0
m_dos = W_IN * h * TH * RHO_CP
m_p07 = W_IN * (P07_Z1 - P07_Z0) * TH * RHO_CP
m_net = m_dos - m_p07
print("  panneau %0.f x %.0f x %.0f, il absorbe P07" % (W_IN, h, TH))
print("  masse %+.2f kg net (%.2f de panneau - %.2f de P07 supprimee)"
      % (m_net, m_dos, m_p07))
print("  tour : %.2f -> %.2f kg\n" % (M_TOUR, M_TOUR + m_net))

print("  vides restants :")
for cfg in "ABC":
    v = max(0.0, Z0 - PLATEAUX[cfg]) if PLATEAUX[cfg] < Z0 else 0.0
    print("    cfg %s : %.0f mm  %s" % (cfg, v, "ferme" if v <= 0 else etat(v)))

print("\n  BASCULEMENT ARRIERE — la surprise :")
print("  %-8s %10s %10s %8s" % ("config", "ouvert", "dos ferme", "ecart"))
for cfg in "ABC":
    f0 = bascule(0.0, 0.0, cfg)
    f1 = bascule(m_net, P07_X, cfg)
    print("  %-8s %8.1f N %8.1f N %+7.1f N" % (cfg, f0, f1, f1 - f0))
print("""
  Le panneau pese 2 kg place a x = %.0f, et l'arete de basculement est a
  %.0f : son bras de levier est de %.0f mm, autant dire zero. Il n'aide pas,
  mais il ne nuit pas non plus.

  CECI CORRIGE UNE CROYANCE DE LA V0.3. La note du 28-07 justifiait la
  suppression du tourillon arriere par "masse EN HAUT cote comptoir = pire
  endroit pour le renversement". La hauteur n'entre pas dans l'equation
  statique — seul le x compte. A x = %.0f on est sur l'arete : effet nul.
  La vraie raison de supprimer ce tourillon restait bonne (personne ne s'y
  agrippe), mais l'argument de stabilite etait faux.
""" % (P07_X, PIV_AR, PIV_AR - P07_X, P07_X))

# --------------------------------------------------- 3b. echelle de barreaux
print("[3b] L'AUTRE FERMETURE : DES BARREAUX HORIZONTAUX\n")
D_T, RHO_HETRE = 28.0, 710e-9
CRIB = 60.0        # ecart maxi entre barreaux d'un lit d'enfant (DORS/2016-152)
span = P07_Z0 - PLATEAUX['C']
# Le placement uniforme est FAUX : il pose des barreaux la ou le plateau
# passe. Les trois bandes interdites sont les trois positions du plateau, plus
# 3 mm de jeu. On place donc au plus bas possible en sautant ces bandes, et on
# verifie ensuite les ecarts DANS CHAQUE CONFIG (en config A les barreaux sous
# le plateau ne comptent pas, c'est le plateau qui ferme).
INTERDIT = [(PLATEAUX[c] - TH - 3.0, PLATEAUX[c] + 3.0) for c in "ABC"]


def libre(a, b):
    return all(b <= i0 or a >= i1 for i0, i1 in INTERDIT)


def poser(lim, n_max=12):
    """Pose au plus haut permis (ecart = lim), puis REDESCEND le barreau tant
    qu'il tombe dans une bande interdite. Descendre ne fait que reduire
    l'ecart, donc c'est toujours sur ; les bandes ne font que 21 mm et lim en
    fait au moins 60, la descente aboutit toujours."""
    z = PLATEAUX['C']
    pos = []
    while P07_Z0 - z > lim and len(pos) < n_max:
        a = min(z + lim, P07_Z0 - D_T)
        while not libre(a, a + D_T):
            a -= 1.0
        pos.append((a, a + D_T))
        z = a + D_T
    return pos


def ecarts_max(pos):
    pire = 0.0
    for cfg in "ABC":
        z = PLATEAUX[cfg]
        for a, b in pos:
            if b <= z:                 # barreau sous le plateau : sans objet
                continue
            pire = max(pire, a - z)
            z = b
        pire = max(pire, P07_Z0 - z)
    return pire


for lim, nom in ((ZONE[0], "regle piegeage 89"), (CRIB, "regle lit 60")):
    pos = poser(lim)
    n = len(pos)
    m = n * math.pi * (D_T / 2.0) ** 2 * W_IN * RHO_HETRE
    print("  %-20s : %d tourillons O28, ecart maxi %.0f mm, %.2f kg, %d boulons"
          % (nom, n, ecarts_max(pos), m, 2 * n))
    print("     axes %s" % " ".join("%.0f" % ((a + b) / 2) for a, b in pos))
    bloque = [cfg for cfg in "ABC" for a, b in pos
              if not (b <= PLATEAUX[cfg] - TH or a >= PLATEAUX[cfg])]
    print("     plateau : %s"
          % ("<<< HEURTE OU BLOQUE en " + ", ".join(sorted(set(bloque)))
             if bloque else
             "aucune collision, engagement par l'arriere libre  OK"))
    print("     verdict : %s"
          % ("OK, tous les vides sous %.0f mm" % lim
             if ecarts_max(pos) <= lim + 0.01 and not bloque
             else "<<< NE FERME PAS"))
print("""
  Zero matiere de feuille : le tourillon est du stock achete au metre. Et le
  plateau garde son engagement par l'arriere, parce que sa rainure tombe
  toujours dans un intervalle.

  MAIS — et c'est redhibitoire apres tout ce qu'on vient de faire — quatre
  barreaux horizontaux sur le dos, c'est UNE ECHELLE. On passe la conversation
  a supprimer les prises de pied du flanc pour en remonter cinq a l'arriere.
  Contre le comptoir ca ne se voit pas ; au milieu d'une piece, si.

  Des barreaux VERTICAUX (la solution du lit a barreaux, inclimbable) sont
  impossibles ici : ils traverseraient la hauteur ou passe le plateau.
""")

# ------------------------------------------------------------- 4. le nesting
print("[4] NESTING\n")
FW, FL, S = 1220.0, 2440.0, 6.0
HAUT_FLANC = 880.0
bande = FL - int(FL // (HAUT_FLANC + S)) * (HAUT_FLANC + S)
PIECE_W = W_IN + 2 * 6.0


def bandes(pieces, n=3):
    tot = 0.0
    for _nom, a, b, q in pieces:
        best = None
        for hh, ww in ((max(a, b), min(a, b)), (min(a, b), max(a, b))):
            par = int(FW // (ww + S))
            if par < 1:
                continue
            c = math.ceil(q * n / par) * (hh + S)
            best = c if best is None else min(best, c)
        tot += best
    return tot


ACTUEL = [("plateau", 275.0, PIECE_W, 1), ("marche x2", 105.0, PIECE_W, 2),
          ("P07=P09", 110.0, W_IN, 2)]
FERME = [("plateau", 275.0, PIECE_W, 1), ("marche x2", 105.0, PIECE_W, 2),
         ("P09", 110.0, W_IN, 1), ("dos", h, W_IN, 1)]
for nom, acc in (("dos ouvert", ACTUEL), ("dos ferme", FERME)):
    t = bandes(acc)
    par_tour = t / 3.0
    tours_flancs = 3.0
    f = ((tours_flancs - bande / par_tour)
         / (FL / par_tour + tours_flancs - bande / par_tour))
    rend = tours_flancs * (1 - f)
    print("  %-12s : %4.0f mm de bande pour 3 tours (%.0f dispo) -> "
          "%.2f tour/feuille" % (nom, t, bande, rend))
    if nom == "dos ouvert":
        ref = rend
    else:
        print("  matiere : %+.0f %% par rapport au dos ouvert"
              % ((ref / rend - 1.0) * 100.0))

print("""
[5] LE VRAI COUT, CELUI QU'ON NE VOIT PAS DANS LES CHIFFRES

  Le plateau s'engage PAR L'ARRIERE (decision 12 de la V0.3 : sa rainure ne
  laisse alors que 15 mm ouverts contre le comptoir au lieu de 105 mm ouverts
  devant). Un panneau de dos bouche exactement ce passage.

  Trois issues, aucune gratuite :
    a) plateau engage par l'AVANT -> 92 mm de rainure ouverte sur le chant
       avant, a hauteur de plateau, la ou passent les mains. Refuse en V0.3.
    b) plateau raccourci a x = 430 pour passer devant le dos -> il perd 30 mm
       de profondeur (275 -> 245). La decision 13 s'etait battue pour ces
       30 mm.
    c) panneau de dos AMOVIBLE, pose apres le plateau, 4 boulons.
       La reconfiguration demande alors de le retirer — mais on demonte deja
       le plateau et la marche pour reconfigurer, donc le geste existe deja.

  (c) transforme le cout en argument de vente : "dos fermable, a retirer
  quand la tour est contre le comptoir". C'est la seule des trois qui ne
  reprend rien a personne.
""")

print("=" * 76)
print("VERDICT")
print("=" * 76)
print("""
  OUI, c'est plus sur, et pour une raison precise : le vide arriere est le
  SEUL endroit ou un enfant peut sortir de la tour tout seul. Il est declare
  conforme parce qu'il est trop grand pour coincer une tete — la meme cote
  qui le rend traversable. Aujourd'hui il n'est ferme que par le comptoir,
  c'est-a-dire par une hypothese.

  Ca ne coute presque rien en stabilite (%+.1f N) : contrairement a ce que
  disait la note de la V0.3, la hauteur de la masse n'entre pas dans
  l'equation, et a x = 439 on est sur l'arete de basculement.

  Ca coute de la matiere (voir [4]) et ca oblige a rendre le panneau
  amovible.

  NE PAS faire de fermeture PARTIELLE (une seule barre) : demontre en [2],
  elle passe l'audit sans rien fermer, parce qu'elle n'est conforme que grace
  au grand vide qu'elle laisse.

  DEUX FERMETURES COMPLETES TIENNENT, il faut choisir :
    . PANNEAU  +1,95 kg, +17 %% de matiere, aucune prise a l'exterieur,
               oblige a le rendre amovible (il bouche l'engagement du plateau)
    . 4 BARREAUX O28  +0,64 kg, zero matiere de feuille, et le plateau garde
               son engagement par l'arriere — mais c'est une echelle de plus
               a l'exterieur, apres une conversation entiere passee a en
               supprimer. 6 barreaux si on veut l'ecart 60 des lits d'enfant.

  Le dos est contre le comptoir : personne ne le voit. L'argument esthetique
  ne joue pas ici, seul l'argument d'escalade joue — et il designe le panneau.
""" % (bascule(m_net, P07_X, 'A') - bascule(0.0, 0.0, 'A')))
