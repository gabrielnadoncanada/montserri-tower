# -*- coding: utf-8 -*-
"""
Preuve d'exhaustivite : le moment de renversement arriere s'ecrit

    F = g * [ somme des m_i (D - x_i) ] / z_enfant

Il n'existe AUCUNE autre variable. Chaque option possible agit sur un terme :
D (arete au sol), m_i et x_i (masses et leurs positions), z (enfant).
On enumere chaque terme, son levier, son etat (plafonne / refuse / ouvert),
et on chiffre ce qui reste.

Seconde question du meme calcul : reduire la matiere. On montre pourquoi
ouvrir les flancs (comme le concurrent) n'economise RIEN en panneau, et ou
est le vrai plancher du cout.
"""
import math

G = 9.81
D, H = 460.0, 880.0
M_TOUR, GX, GZ = 9.40, 288.0, 395.0          # mesure sur le modele
M_ENF, X_ENF, Z_ENF = 11.0, 380.0, 904.0     # pire cas config A
PX_FEUILLE = {"BB/BB": 150.0, "BB/CP": 118.0, "C/C": 95.0}


def force(d=D, m_t=M_TOUR, gx=GX, m_e=M_ENF, x_e=X_ENF, z=Z_ENF,
          m_l=0.0, x_l=0.0):
    mt = m_t + m_e + m_l
    g = (gx * m_t + x_e * m_e + x_l * m_l) / mt
    return mt * G * (d - g) / z


F0 = force()
print("pire cas actuel : %.1f N\n" % F0)

print("=== enumeration des termes de l'equation ===\n")
print("terme        levier                          etat")
print("  D          patin rapporte                  REFUSE (deux fois)")
print("  D          pied integre au profil          nesting : 6 mm maxi, nul")
print("  D          plus de profondeur de flanc     plafonne a 460 (tete-beche)")
print("  D          incliner davantage l'avant      prouve nul (CdG suit l'arete)")
print("  x_i        avancer P07                     REFUSE")
print("  x_i        raccourcir le plateau           REFUSE (Gabriel l'a fait allonger)")
print("  z          descendre le plateau            +5 %% par 40 mm, quasi nul")
print("  z          tour moins haute                le comptoir fixe z, pas la tour")
print("  m_i        LEST a l'avant                  OUVERT — jamais refuse")
print("  m_i        alleger la tour                 CONTRE-PRODUCTIF (voir plus bas)")
print("  externe    appui contre le comptoir        deja vrai en usage ; la traction")
print("             (ou sangle / crochet)           n'existe que la ou ca bloque\n")

print("=== le seul terme ouvert : le lest ===\n")
for m in (1.0, 2.0, 3.0):
    f = force(m_l=m, x_l=60.0)
    print("  %.0f kg a x=60 : %.1f N  (%+.0f %%)" % (m, f, 100 * (f / F0 - 1)))
print("  reference concurrent V2 avec pattes : ~31 N\n")

print("=== pourquoi alleger AGGRAVE le basculement ===\n")
print("chaque gramme retire a x < %d retire du moment stabilisant :" % D)
for x in (100.0, 285.0, 400.0):
    df = -G * 1.0 * (D - x) / Z_ENF
    print("  1 kg retire a x=%3.0f : %+.1f N" % (x, df))
print("\n  la tour du concurrent est LEGERE (barreaux) : c'est pour ca qu'il")
print("  lui faut des pattes. Nos panneaux pleins SONT notre lest.\n")

print("=== matiere : ou est le plancher ===\n")
print("le cout feuille est fixe par les FLANCS : 6 par feuille, cap absolu")
print("(3 par rangee de 1220, 2 rangees de 886 dans 2440). Donc 3 tours,")
print("50 $/tour en BB/BB. Retirer des pieces de panneau ne change RIEN :\n")
print("  P09 en tourillon : -0,033 m2 mais toujours 3 tours/feuille -> 0 $")
print("    et cote quincaillerie : 4 paires (4,40 $) -> 2 paires + tourillon")
print("    a ~4,50 $ = PLUS CHER qu'en panneau (la feuille est deja payee)\n")

print("=== pourquoi ouvrir les flancs n'economise rien ===\n")
print("1. le panneau s'achete au rectangle : un ajour ne rembourse pas")
print("2. recolter les petites pieces DANS les ajours ne marche pas :")
print("   toutes nos traverses font 364-376 mm de long ; un ajour legal doit")
print("   faire < 89 mm ou > 230 mm de petit cote (piegeage), et un ajour de")
print("   380 x 240 dans un flanc de 460 laisse des montants de 40 mm - c'est")
print("   la structure du concurrent, en barreaux massifs, pas en cp de 18")
print("3. chaque kilo d'ajour retire ~%.1f N de resistance au basculement\n"
      % (G * 1.0 * (D - 285.0) / Z_ENF))

print("=== les vrais leviers matiere restants ===\n")
base = PX_FEUILLE["BB/BB"] / 3.0
for grade, px in PX_FEUILLE.items():
    print("  %-6s : %5.1f $/tour  (%+.1f $)" % (grade, px / 3.0, px / 3.0 - base))
print("\n  BB/CP : face interieure des flancs jamais vue de pres -> -10,7 $")
print("  c'est plus que tout ce que la geometrie peut encore donner.")
