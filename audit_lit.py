# -*- coding: utf-8 -*-
"""
Audit de securite du lit d'enfant — regles PROPRES A CE PRODUIT.

C'est la partie qui ne se copie jamais d'un module a l'autre : un lit
d'enfant est REGLEMENTE au Canada (DORS/2016-152, renvoyant a ASTM F1169),
la ou la tour d'apprentissage ne l'est pas.

Sources verifiees le 29-07-2026 :
  - gabarit rectangulaire plein 60 x 100 x 100 mm : ne doit passer par AUCUN
    espace entierement ferme de la zone de retenue ;
  - montants : pas plus de 1,5 mm au-dessus des cotes adjacents, dans les
    76 mm de leur face externe ;
  - surface de couchage > 5 500 cm2 pour etre un lit d'enfant.

HAUTEUR DE COTE — lu sur le texte du reglement le 29-07-2026 :
  art. 25  support en position la plus BASSE  : le dessus du cote fixe est au
           moins 660 mm plus haut que la FACE SUPERIEURE DU SUPPORT ;
           510 mm seulement pour un cote d'acces.
  art. 26  support en position la plus HAUTE  : au moins 230 mm, meme datum.
  Le dessous du cote doit etre plus bas que la face superieure du support.

/!\ LE DATUM EST LE SUPPORT DE MATELAS, PAS LE DESSUS DU MATELAS. Je l'avais
d'abord mesure depuis le matelas, soit 130 mm de trop : c'est ce qui avait fait
monter le lit de 880 a 1000 mm sans aucune raison. Ne jamais reintroduire
EP_MATELAS dans ces deux controles.
"""
import module_lit as M

GABARIT = 60.0            # mm, la plus petite dimension du gabarit reglementaire
COTE_MINI_BAS = 660.0     # art. 25, cote fixe, position basse du support
COTE_MINI_HAUT = 230.0    # art. 26, position haute du support
JEU_MATELAS_MAXI = 30.0   # ASTM F1169 — A VERIFIER

print("=" * 62)
print("AUDIT REGLEMENTAIRE — %s" % M.NOM)
print("Reglement sur les lits d'enfant (DORS/2016-152) + ASTM F1169")
print("=" * 62)

ko = []

print("\n[1] ESPACEMENT DES BARREAUX")
print("    le gabarit de %.0f mm ne doit passer nulle part" % GABARIT)

for cote, n, jeu, larg in (("tete", M.N_BARREAUX_TETE, M.BARREAU_JEU, M.INT_P),
                           ("cote long", M.N_BARREAUX_COTE,
                            M.BARREAU_JEU_COTE, M.INT_L)):
    ok2 = jeu < GABARIT
    print("    %-10s %2d barreaux, jeu reparti %.1f mm (tous egaux)   %s"
          % (cote, n, jeu, "OK" if ok2 else "<<< NON CONFORME"))
    if not ok2:
        ko.append("espacement %s" % cote)

print("\n[2] HAUTEUR DES COTES au-dessus de la FACE SUPERIEURE DU SUPPORT")
print("    (art. 25 et 26 — le matelas n'entre PAS dans cette mesure)")
# Les 660 mm ne s'exigent qu'a la position la PLUS BASSE, celle qui doit etre
# utilisee des que l'enfant se met debout. Aux positions hautes, reservees au
# nourrisson qui ne se leve pas encore, le minimum de 230 s'applique.
USAGE = {"BAS": "il se met debout", "MOYEN": "il s'assoit seul",
         "HAUT": "nourrisson"}
z_mini = min(M.SUPPORTS.values())
for nom, z in sorted(M.SUPPORTS.items(), key=lambda kv: kv[1]):
    h = M.HAUTEUR - z
    mini = COTE_MINI_BAS if z == z_mini else COTE_MINI_HAUT
    etat = "OK" if h >= mini else "<<< SOUS %.0f" % mini
    print("    %-6s (%-18s) support %3.0f -> cote %3.0f  seuil %3.0f  %s"
          % (nom, USAGE.get(nom, ""), z, h, mini, etat))
    if h < mini:
        ko.append("hauteur de cote, position %s" % nom)

print("\n[2a] REPERE, hors reglement : hauteur au-dessus du MATELAS")
print("     ce n'est pas le critere legal, mais c'est ce que le parent voit")
for nom, z in sorted(M.SUPPORTS.items(), key=lambda kv: kv[1]):
    print("    %-6s %3.0f mm au-dessus du matelas"
          % (nom, M.HAUTEUR - z - M.EP_MATELAS))

print("\n[2c] LE DESSOUS DU COTE PASSE SOUS LE SUPPORT (art. 25)")
_bas_cote, _sup_bas = M.COTE_Z0, min(M.SUPPORTS.values())
print("    dessous du cote %3.0f, support le plus bas %3.0f   %s"
      % (_bas_cote, _sup_bas, "OK" if _bas_cote < _sup_bas else "<<< NON"))
if _bas_cote >= _sup_bas:
    ko.append("le dessous du cote ne passe pas sous le support")

print("\n[2b] ECART ENTRE DEUX POSITIONS VOISINES")
# Un ecart trop faible ne sert a rien ; un ecart trop grand laisse trop de bois
# a enlever entre deux percages. On verifie surtout qu'il reste du bois.
niveaux = sorted(M.SUPPORTS.values())
for a, b in zip(niveaux, niveaux[1:]):
    reste = (b - a) - M.LONGERON_H
    etat = "OK" if reste >= 30.0 else "<<< moins de 30 mm de bois entre deux"
    print("    %3.0f -> %3.0f : ecart %3.0f, bois entre deux appuis %3.0f  %s"
          % (a, b, b - a, reste, etat))
    if reste < 30.0:
        ko.append("bois entre les appuis de sommier")

print("\n[2d] CONVERSION EN LIT BAMBIN")
# Une fois converti, le produit sort du champ du reglement sur les lits
# d'enfant : c'est un lit pour tout-petit, regi par ASTM F1821 / 16 CFR 1217,
# qui exige une barriere depassant de 127 mm la surface de couchage.
_h_barriere = M.JOINT_Z - (min(M.SUPPORTS.values()) + M.EP_MATELAS)
_ok = _h_barriere >= M.BARRIERE_MINI
print("    barriere a %3.0f, matelas a %3.0f -> %3.0f mm au-dessus du couchage"
      % (M.JOINT_Z, min(M.SUPPORTS.values()) + M.EP_MATELAS, _h_barriere))
print("    seuil ASTM F1821 : %3.0f mm   %s"
      % (M.BARRIERE_MINI, "OK" if _ok else "<<< TROP BAS"))
if not _ok:
    ko.append("barriere du lit bambin")
# La ceinture pleine doit couvrir le joint des deux panneaux avec assez de
# bois de chaque cote, sinon le bord du panneau casse au premier choc.
_marge = min(M.JOINT_Z - M.CEINTURE[0], M.CEINTURE[1] - M.JOINT_Z)
print("    ceinture pleine %.0f-%.0f, joint a %.0f -> %.0f mm de bois "
      "de chaque cote   %s"
      % (M.CEINTURE[0], M.CEINTURE[1], M.JOINT_Z, _marge,
         "OK" if _marge >= 25.0 else "<<< MOINS DE 25 mm"))
if _marge < 25.0:
    ko.append("bois autour du joint des panneaux de cote")
# La conversion se fait OBLIGATOIREMENT sommier en position basse : un enfant
# assez grand pour un lit bambin ne peut pas dormir sur un sommier haut. C'est
# donc la position basse qu'on controle.
_couchage_bas = min(M.SUPPORTS.values()) + M.EP_MATELAS
print("    conversion en position basse : matelas a %3.0f, joint a %3.0f   %s"
      % (_couchage_bas, M.JOINT_Z,
         "OK" if _couchage_bas < M.JOINT_Z else "<<< matelas au-dessus"))
if _couchage_bas >= M.JOINT_Z:
    ko.append("matelas au-dessus du joint en position basse")

# MAIS rien n'empeche physiquement de retirer le panneau haut en laissant le
# sommier en haut : le matelas deborderait alors la barriere. Aucune piece ne
# peut l'interdire — seul un avertissement le peut, et il doit etre GRAVE dans
# le bois, pas imprime sur une notice qui se perd.
_dangereux = sorted(k for k, z in M.SUPPORTS.items()
                    if z + M.EP_MATELAS >= M.JOINT_Z)
if _dangereux:
    print("    /!\\ positions ou le matelas depasse le joint : %s"
          % ", ".join(_dangereux))
    print("        -> avertissement GRAVE obligatoire sur la face interieure")
    print("           des tetes, a cote des percages concernes.")

print("\n[3] JEU AUTOUR DU MATELAS")
jeu = (M.INT_P - M.MATELAS_P) / 2.0
print("    %.1f mm de chaque cote (maxi %.0f)   %s"
      % (jeu, JEU_MATELAS_MAXI, "OK" if jeu <= JEU_MATELAS_MAXI else "<<< TROP"))
if jeu > JEU_MATELAS_MAXI:
    ko.append("jeu du matelas")

print("\n[4] SURFACE DE COUCHAGE")
s = M.MATELAS_L * M.MATELAS_P / 100.0
print("    %.0f cm2 (> 5 500 pour un lit d'enfant)   %s"
      % (s, "OK" if s > 5500.0 else "<<< c'est un berceau, autres regles"))

print("\n[5] OUVERTURES DECORATIVES")
print("    arche des pieds : %.0f mm de haut" % 120.0)
print("    -> sous le support de matelas, hors zone de retenue : admis,")
print("       mais A CONFIRMER sur le texte d'ASTM F1169.")

print("\n" + "=" * 62)
if ko:
    print("%d POINT(S) NON CONFORME(S) : %s" % (len(ko), ", ".join(ko)))
else:
    print("tout passe sur les criteres verifies")
print("""
NON VERIFIE ici, et obligatoire avant fabrication :
  - essais mecaniques des annexes (resistance des barreaux, integrite
    structurale, stabilite) — ils exigent un prototype, pas un modele ;
  - inflammabilite ;
  - etiquetage reglementaire et notice.
Un calcul ne remplace pas la certification.""")
print("=" * 62)
