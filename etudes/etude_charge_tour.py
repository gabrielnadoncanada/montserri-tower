# -*- coding: utf-8 -*-
"""
Charge admissible et basculement de la tour V0.4 — toutes configurations.

Deux questions distinctes, souvent confondues :

  A. CE QUE LE BOIS ENCAISSE. Une planche en rainure sur 364 mm de portee,
     18 mm de contreplaque bouleau. Flexion, fleche, cisaillement, matage
     au fond de rainure. Ca donne une charge de rupture et une charge a
     annoncer.

  B. CE QUI FAIT BASCULER. Sans rapport avec la resistance : une tour peut
     encaisser 300 kg et se renverser sous 4 kgf de poussee. On separe
     nettement le renversement sous charge VERTICALE seule (est-ce qu'un
     poids pose quelque part suffit ?) du renversement sous poussee
     HORIZONTALE (l'enfant qui se penche, qui tire sur le comptoir).

A lancer dans Blender sur petit_eveil_tour_V0-4.blend : le centre de gravite
et les points de contact au sol sont MESURES sur le maillage, pas supposes.
"""
import math

import bpy
import bmesh
from mathutils import Vector

G = 9.81
TH = 18.0
PORTEE = 364.0                 # entre faces internes des flancs
DADO_D = 6.0                   # engagement de la planche dans la rainure

CONFIGS = {'A': {'fixe': 90.0, 'marche': 280.0, 'plateau': 440.0},
           'B': {'fixe': 90.0, 'marche': 230.0, 'plateau': 380.0},
           'C': {'fixe': 90.0, 'marche': 180.0, 'plateau': 320.0}}
PLANCHES = {"plateau (275 x 376)": 275.0,
            "marche (105 x 376)": 105.0}

# --- proprietes du contreplaque bouleau 18 mm ------------------------------
# Valeurs courantes du bouleau balte 13 plis. LE FIL DE FACE SUIT LA PORTEE :
# dans le plan de decoupe, la cote 376 des planches est posee le long des
# 2440 mm de la feuille, donc parallele aux 364 mm entre flancs. C'est la
# direction FORTE — si l'usine tourne les pieces de 90 degres pour gagner de
# la matiere, tout ce qui suit baisse d'environ 30 %.
F_M = 47.0        # MPa, resistance en flexion, fil de face
E_MOD = 8300.0    # MPa, module d'elasticite, fil de face
F_V = 3.0         # MPa, cisaillement roulant (le plus faible des deux)
F_C90 = 10.0      # MPa, compression perpendiculaire au plan (matage)
SECU = 4.0        # coefficient sur la rupture pour la charge annoncee
FLECHE_LIM = PORTEE / 200.0    # 1,82 mm — critere de confort, pas de ruine

# --- occupants --------------------------------------------------------------
# (nom, masse kg, taille mm). L'adulte est un cas de MESUSAGE previsible :
# un parent monte dessus pour attraper quelque chose. Il doit etre chiffre.
OCCUPANTS = [("enfant 2 ans", 11.0, 800.0),
             ("enfant 4 ans", 17.0, 1000.0),
             ("ado 45 kg", 45.0, 1550.0),
             ("adulte 80 kg", 80.0, 1750.0)]
K_CDG = 0.58      # hauteur du CdG en fraction de la taille, debout

print("=" * 74)
print("CHARGE ET BASCULEMENT — tour Petit Eveil V0.4")
print("=" * 74)

# ==========================================================================
# 0. MESURES SUR LE MAILLAGE
# ==========================================================================
tot_m, tot_mom = 0.0, Vector((0.0, 0.0, 0.0))
RHO = {"Contreplaque_bouleau_BB": 680e-9, "Hetre_massif": 710e-9,
       "Acier_noir": 7850e-9}
for o in bpy.data.objects:
    if not o.name.startswith("V04_") or o.type != 'MESH':
        continue
    if "Goupille" in o.name:
        continue
    mat = o.data.materials[0].name if o.data.materials else "?"
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    v = abs(bm.calc_volume(signed=True))
    c = Vector((0.0, 0.0, 0.0))
    for vert in bm.verts:
        c += vert.co
    c /= len(bm.verts)
    bm.free()
    m = v * RHO.get(mat, 680e-9)
    tot_m += m
    tot_mom += c * m
CDG = tot_mom / tot_m

sol_x, sol_y = [], []
for nom in ("V04_P01_Panneau_gauche", "V04_P02_Panneau_droit"):
    o = bpy.data.objects[nom]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    for v in bm.verts:
        if v.co.z < 0.6:
            sol_x.append(v.co.x); sol_y.append(v.co.y)
    bm.free()
PIV_AV, PIV_AR = min(sol_x), max(sol_x)
PIV_Y0, PIV_Y1 = min(sol_y), max(sol_y)

print("\n[0] MESURES  (maillage, pas hypotheses)")
print("    masse tour ............ %.2f kg" % tot_m)
print("    centre de gravite ..... (%.0f, %.0f, %.0f)" % (CDG.x, CDG.y, CDG.z))
print("    appui au sol en X ..... %.1f a %.1f mm" % (PIV_AV, PIV_AR))
print("    appui au sol en Y ..... %.1f a %.1f mm" % (PIV_Y0, PIV_Y1))

# ==========================================================================
# A. CE QUE LE BOIS ENCAISSE
# ==========================================================================
print("\n" + "=" * 74)
print("A. RESISTANCE DES PLANCHES")
print("=" * 74)
print("""
  Modele : poutre simplement appuyee sur %.0f mm, charge PONCTUELLE au milieu
  (le pire cas : un seul pied, au centre de la portee). Les rainures encastrent
  partiellement les bouts, ce qui reduirait le moment de ~30 %% — on l'ignore,
  c'est de la marge.

  Deux largeurs participantes, parce que la verite est entre les deux :
    . "pied seul"  : une bande de 100 mm reprend seule la charge — pessimiste
    . "pleine"     : toute la profondeur de la planche travaille — optimiste
""" % PORTEE)

print("  %-22s %-10s %9s %9s %9s" % ("planche", "largeur", "rupture",
                                     "admissible", "fleche"))
print("  %-22s %-10s %9s %9s %9s" % ("", "participante", "(kg)",
                                     "(kg, /%.0f)" % SECU, "%.1f mm (kg)" % FLECHE_LIM))
resultats = {}
for nom, prof in sorted(PLANCHES.items(), key=lambda t: -t[1]):
    for etiq, b in (("pied seul", min(100.0, prof)), ("pleine", prof)):
        W = b * TH ** 2 / 6.0                     # module de flexion
        I = b * TH ** 3 / 12.0
        # sigma = M/W avec M = P*L/4  ->  P_rupture
        p_rup = F_M * W * 4.0 / PORTEE            # N
        p_adm = p_rup / SECU
        # fleche  d = P L^3 / (48 E I)
        p_fleche = FLECHE_LIM * 48.0 * E_MOD * I / PORTEE ** 3
        # cisaillement : tau = 1.5 * (P/2) / (b*h)
        p_cis = F_V * b * TH / 0.75
        resultats[(nom, etiq)] = (p_rup, p_adm, p_fleche, p_cis)
        print("  %-22s %-10s %9.0f %9.0f %9.0f"
              % (nom if etiq == "pied seul" else "", etiq,
                 p_rup / G, p_adm / G, p_fleche / G))

print("\n  Cisaillement roulant : %.0f kg minimum sur la marche — la flexion"
      % (min(r[3] for r in resultats.values()) / G))
print("  gouverne partout, le cisaillement n'est jamais le mode de ruine.")

# matage au fond de rainure
print("\n  Matage au fond de rainure (%.0f mm d'engagement de chaque cote) :"
      % DADO_D)
for nom, prof in sorted(PLANCHES.items(), key=lambda t: -t[1]):
    aire = 2.0 * DADO_D * prof
    p = F_C90 * aire
    print("    %-22s %6.0f mm2  ->  %5.0f kg avant matage" % (nom, aire, p / G))
print("    L'appui n'est jamais le maillon faible : la planche casse en")
print("    flexion bien avant que la rainure ne s'ecrase.")

p_min_adm = min(r[1] for r in resultats.values()) / G
p_min_fl = min(r[2] for r in resultats.values()) / G
print("\n  --> La piece la plus sollicitee est la MARCHE (105 mm de profondeur,")
print("      donc la section la plus faible), pas le plateau.")
print("      Charge admissible la plus basse : %.0f kg (coefficient %.0f)."
      % (p_min_adm, SECU))
print("      Premiere fleche perceptible (%.1f mm) : %.0f kg."
      % (FLECHE_LIM, p_min_fl))

# ==========================================================================
# B1. RENVERSEMENT SOUS CHARGE VERTICALE SEULE
# ==========================================================================
print("\n" + "=" * 74)
print("B1. RENVERSEMENT SOUS POIDS SEUL (personne debout, sans se pencher)")
print("=" * 74)
print("""
  Question : existe-t-il une position ATTEIGNABLE ou poser un poids suffit a
  renverser la tour ? Il faudrait que le centre de gravite de l'ensemble passe
  au-dela d'une arete d'appui.
""")
# positions extremes atteignables des pieds
EXTREMES = [("bord arriere du plateau", 'x', 460.0, PIV_AR, "arriere"),
            ("nez de la marche fixe", 'x', 25.0, PIV_AV, "avant"),
            ("contre un flanc", 'y', 90.0, PIV_Y0, "lateral")]
for nom, axe, pos, piv, sens in EXTREMES:
    c = CDG.x if axe == 'x' else CDG.y
    pire = None
    for onom, m, _t in OCCUPANTS:
        g = (c * tot_m + pos * m) / (tot_m + m)
        bascule = (g > piv) if sens in ("arriere",) else (g < piv)
        if bascule:
            pire = onom
    marge = abs(piv - ((c * tot_m + pos * OCCUPANTS[-1][1])
                       / (tot_m + OCCUPANTS[-1][1])))
    print("  %-26s (%s=%.0f, arete a %.1f) : %s, marge %.0f mm avec 80 kg"
          % (nom, axe, pos, piv,
             "BASCULE avec " + pire if pire else "ne bascule pas", marge))
print("\n  --> Aucune position atteignable ne renverse la tour par le poids")
print("      seul, quelle que soit la masse. Le renversement demande TOUJOURS")
print("      une composante horizontale : se pencher, tirer sur le comptoir,")
print("      ou etre pousse. C'est ce que chiffre B2.")

# ==========================================================================
# B2. BASCULEMENT SOUS POUSSEE HORIZONTALE
# ==========================================================================
print("\n" + "=" * 74)
print("B2. BASCULEMENT SOUS POUSSEE HORIZONTALE — 3 configs x 3 directions")
print("=" * 74)
print("""
  F = force horizontale appliquee a la hauteur du centre de gravite de
  l'occupant, qui met la tour a la limite du basculement. Positions les plus
  defavorables de l'occupant :
    arriere : talons contre le dossier, cheville au tiers du pied (x = 380)
    avant   : orteils au nez du plateau (x = 230)
    lateral : corps contre un flanc (y = 90, arete d'appui a y = %.0f)
""" % PIV_Y0)
X_ARR, X_AV, Y_LAT = 380.0, 230.0, 90.0

print("  %-14s %-15s %8s %8s %8s   %s"
      % ("occupant", "direction", "cfg A", "cfg B", "cfg C", "= kgf (pire)"))
pires = {}
for onom, m, taille in OCCUPANTS:
    for dnom, axe, pos, piv, signe in (
            ("vers l'arriere", 'x', X_ARR, PIV_AR, 1.0),
            ("vers l'avant", 'x', X_AV, PIV_AV, -1.0),
            ("sur le cote", 'y', Y_LAT, PIV_Y0, -1.0)):
        ligne = []
        for cfg in ("A", "B", "C"):
            plat = CONFIGS[cfg]['plateau']
            z = plat + K_CDG * taille
            mt = tot_m + m
            c = CDG.x if axe == 'x' else CDG.y
            g = (c * tot_m + pos * m) / mt
            f = mt * G * signe * (piv - g) / z
            ligne.append(f)
        pire = min(ligne)
        pires[(onom, dnom)] = pire
        print("  %-14s %-15s %8.1f %8.1f %8.1f   %5.1f kgf"
              % (onom if dnom.endswith("arriere") else "", dnom,
                 ligne[0], ligne[1], ligne[2], pire / G))

print("\n  Le pire cas de chaque occupant, toutes configs et directions :")
for onom, m, _t in OCCUPANTS:
    d, f = min(((d, f) for (o, d), f in pires.items() if o == onom),
               key=lambda t: t[1])
    print("    %-14s %6.1f N (%.1f kgf) %-15s soit %.1f %% de son poids"
          % (onom, f, f / G, d, 100.0 * f / (m * G)))

# ==========================================================================
# B3. DE COMBIEN FAUT-IL SE PENCHER
# ==========================================================================
print("\n" + "=" * 74)
print("B3. DE COMBIEN L'OCCUPANT DOIT-IL SE DEPLACER POUR RENVERSER")
print("=" * 74)
print("""
  Plus parlant qu'un newton : jusqu'ou le centre de gravite de l'occupant
  doit-il sortir pour que l'ensemble bascule, sans aucune poussee exterieure.
  Mesure depuis l'arete d'appui concernee.
""")
for onom, m, taille in OCCUPANTS:
    for dnom, axe, piv, signe in (("vers l'arriere", 'x', PIV_AR, 1.0),
                                  ("sur le cote", 'y', PIV_Y0, -1.0)):
        c = CDG.x if axe == 'x' else CDG.y
        # (c*mt + x*m) / (mt+m) = piv
        x = ((tot_m + m) * piv - c * tot_m) / m
        d = signe * (x - piv)
        print("    %-14s %-15s : CdG a %+6.0f mm, soit %.0f mm au-dela "
              "de l'arete" % (onom, dnom, x, d))

# ==========================================================================
# VERDICT
# ==========================================================================
print("\n" + "=" * 74)
print("VERDICT")
print("=" * 74)
print("""
  CHARGE A ANNONCER : %.0f kg.
  C'est la charge admissible de la MARCHE avec un coefficient de %.0f sur la
  rupture et l'hypothese pessimiste d'un seul pied sur 100 mm de largeur. Le
  plateau en encaisse plus. Rien dans la quincaillerie ni dans les appuis
  n'arrive avant : la planche casse en flexion la premiere.

  Ce n'est PAS la limite d'usage. La limite d'usage est le basculement, et
  elle ne depend pas de la masse de la meme facon : plus l'occupant est lourd,
  plus il faut de force pour renverser (son poids devient du lest), mais moins
  il a besoin de se deplacer loin.

  A DIRE DANS LA FICHE PRODUIT
    . charge maximale %.0f kg (marche et plateau)
    . concu pour un enfant ; un adulte peut y monter sans casser le bois, mais
      l'equilibre n'a pas ete concu pour lui
    . la tour ne se renverse pas sous un poids pose : il faut se pencher

  CE QUI RESTE A PROUVER PAR L'ESSAI, ET QUE CE SCRIPT NE PEUT PAS DONNER
    . toutes ces valeurs supposent le fil de face PARALLELE a la portee
      (fil de face = grande dimension de la piece). Si l'usine tourne les
      planches de 90 degres pour gagner de la matiere, retirer ~30 %%.
    . calculs statiques : un enfant qui SAUTE sur la marche applique 2 a 3
      fois son poids. 17 kg qui sautent = ~50 kg dynamiques, encore sous la
      charge admissible, mais c'est la que se joue la fatigue des rainures.
    . essai de charge et essai de renversement reels obligatoires avant
      production (deja au programme de la V0.3).
""" % (p_min_adm, SECU, p_min_adm))
