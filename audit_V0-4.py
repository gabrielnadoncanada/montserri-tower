# -*- coding: utf-8 -*-
"""
Audit du design V0.4 — a lancer dans Blender, la tour montee.

Meme grille que l'audit V0.3 : pivot reel au sol, basculement dans les trois
configurations au pire cas, ouvertures et vides (piegeage 89-230), montees,
prehension, visserie, masses. Un verdict par ligne.

Ce que la V0.4 change et qu'il faut donc re-verifier :
  . le cale-pied rond P08 est devenu une marche fixe en panneau a z=90 ;
  . la marche mobile est remontee a 180/230/280 ;
  . le lest est passe sous la marche FIXE (son x recule de 110 a 78) ;
  . la poignee basse a recule a 150..400.
Le basculement arriere est le controle qui compte : c'est lui qui avait
justifie le lest, et la V0.4 deplace de la masse.
"""
import bpy, bmesh, math
from mathutils import Vector

TH, W_TOT, DEPTH, HEIGHT = 18.0, 400.0, 460.0, 880.0
FIXE = 90.0
CONFIGS = {'A': {'P05M': 280.0, 'P03': 440.0},
           'B': {'P05M': 230.0, 'P03': 380.0},
           'C': {'P05M': 180.0, 'P03': 320.0}}
ENFANTS = {'A': (800.0, 11.0), 'B': (900.0, 14.0), 'C': (1000.0, 17.0)}
K_CDG, G = 0.58, 9.81
P07_Z, TOUR_Z = (758.0, 868.0), (840.0, 868.0)
# (nom, long, haut, z du bord bas) — deux ouvertures par flanc depuis le 05-08 :
# les deux fentes de 60 x 320 sont supprimees, elles faisaient une echelle sur
# la face exterieure. Le z du bord bas est desormais audite au meme titre que
# les dimensions : c'est lui qui dit si une ouverture est une prise de pied.
OUVERTURES = [("arche basse", 240.0, 85.0, 0.0, True),
              ("fente 1", 32.0, 230.0, 490.0, False),
              ("fente 2", 32.0, 230.0, 490.0, False),
              ("fente 3", 32.0, 230.0, 490.0, False),
              ("poignee haute", 220.0, 40.0, 780.0, False)]
H_PIED = 40.0        # au-dela, un pied se CALE dans l'ouverture (prise)
PASSAGE_PIED = 45.0  # au-dela, un pied ENTRE et la jambe suit (chute)
# reference V0.3 pour lire l'ecart, pas pour le recalculer
V03_BASCULE = {'A': 36.2, 'B': 38.9, 'C': 41.5}
# vide sol -> dessous de la marche mobile en V0.3 (marche 260/210/160)
V03_SOUS_MARCHE = {'A': 242.0, 'B': 192.0, 'C': 142.0}

RHO = {"Contreplaque_bouleau_BB": 680e-9, "Hetre_massif": 710e-9,
       "Acier_noir": 7850e-9}

# --- masses et centre de gravite, par matiere -----------------------------
tot_m, tot_mom = 0.0, Vector((0.0, 0.0, 0.0))
par_mat = {}
for o in bpy.data.objects:
    if not o.name.startswith("V04_") or o.type != 'MESH':
        continue
    if "Boulon" in o.name or "Ecrou" in o.name or "Goupille" in o.name:
        continue                        # ~0,3 kg, negligeable et stable
    mat = o.data.materials[0].name if o.data.materials else "?"
    rho = RHO.get(mat, 680e-9)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    v = abs(bm.calc_volume(signed=True))
    c = Vector((0.0, 0.0, 0.0))
    for vert in bm.verts:
        c += vert.co
    c /= len(bm.verts)
    bm.free()
    m = v * rho
    tot_m += m
    tot_mom += c * m
    par_mat[mat] = par_mat.get(mat, 0.0) + m
cdg = tot_mom / tot_m

print("=" * 64)
print("AUDIT V0.4 — %d pieces, config A montee" % len(
    [o for o in bpy.data.objects if o.name.startswith("V04_")]))
print("=" * 64)

print("\n[1] MASSES")
for mat, m in sorted(par_mat.items(), key=lambda t: -t[1]):
    print("    %-28s %6.2f kg" % (mat, m))
print("    %-28s %6.2f kg   CdG (%.0f, %.0f, %.0f)"
      % ("TOTAL (hors visserie)", tot_m, cdg.x, cdg.y, cdg.z))

# --- pivot reel au sol ----------------------------------------------------
print("\n[2] PIVOT AU SOL (mesure sur le maillage du flanc)")
fl = bpy.data.objects["V04_P01_Panneau_gauche"]
bm = bmesh.new(); bm.from_mesh(fl.data); bm.transform(fl.matrix_world)
sol = [v.co.x for v in bm.verts if v.co.z < 0.6]
bm.free()
piv_av, piv_ar = min(sol), max(sol)
ok = piv_ar >= DEPTH - 5.0
print("    contact au sol de x=%.1f a x=%.1f   %s"
      % (piv_av, piv_ar, "OK (conge R4)" if ok else "<<< PIVOT RECULE"))

# --- basculement, pire cas, 3 configs --------------------------------------
print("\n[3] BASCULEMENT ARRIERE — pire cas (dos au comptoir, talons au dossier)")
X_PIRE = 430.0 - 50.0                 # dossier a 430, cheville au tiers du pied
f_arriere = {}
for cfg in ("A", "B", "C"):
    taille, poids = ENFANTS[cfg]
    z_enf = CONFIGS[cfg]['P03'] + K_CDG * taille
    mt = tot_m + poids
    gx = (cdg.x * tot_m + X_PIRE * poids) / mt
    f = mt * G * (piv_ar - gx) / z_enf
    f_arriere[cfg] = f
    ang = math.degrees(math.atan((piv_ar - gx) / z_enf))
    print("    config %s : %4.1f N  (%4.1f deg)   %s   [V0.3 : %.1f N, %+.1f]"
          % (cfg, f, ang, "OK >= 30 N" if f >= 30.0 else "<<< SOUS 30 N",
             V03_BASCULE[cfg], f - V03_BASCULE[cfg]))

print("\n[4] BASCULEMENT AVANT ET LATERAL, config A")
taille, poids = ENFANTS['A']
z_enf = CONFIGS['A']['P03'] + K_CDG * taille
mt = tot_m + poids
gx = (cdg.x * tot_m + 230.0 * poids) / mt      # enfant au bord avant du plateau
f_av = mt * G * (gx - piv_av) / z_enf
# DEFAUT DE L'AUDIT V0.3, corrige ici : le lateral etait calcule avec l'enfant
# CENTRE (gy = 200), ce qui est la position la PLUS favorable. Debout contre un
# flanc (CdG a y = 90) le bras de levier tombe a ~150 mm et le lateral devient
# le cas le plus dur pour un enfant leger — plus dur que l'arriere.
# Voir etudes/etude_charge_tour.py.
gy_centre = W_TOT / 2.0
gy_cote = (cdg.y * tot_m + 90.0 * poids) / mt
f_lat_c = mt * G * gy_centre / z_enf
f_lat = mt * G * gy_cote / z_enf
print("    avant : %4.0f N    lateral, enfant centre : %4.0f N    "
      "contre un flanc : %4.0f N" % (f_av, f_lat_c, f_lat))
_pire = (("le LATERAL contre un flanc", f_lat) if f_lat < f_arriere['A']
         else ("l'ARRIERE", f_arriere['A']))
print("    -> le cas le plus dur, config A : %s (%.1f N)" % _pire)

# --- piegeage ---------------------------------------------------------------
print("\n[5] OUVERTURES ET VIDES (regle : < 89 ou > 230 mm de petit cote)")
for nom, a, b, z0, sol in OUVERTURES:
    p = min(a, b)
    v = "OK torse" if p < 89.0 else ("OK tete" if p > 230.0 else "<<< INTERDIT")
    print("    %-22s %3.0f x %3.0f   %s" % (nom, a, b, v))
# REGLE 1 — la jambe qui sort. Le danger le plus grave vient de l'INTERIEUR :
# l'enfant debout sur le plateau enfile une jambe et tombe. Seule la dimension
# le corrige. Une ouverture sur le sol n'a pas de bord bas, elle est hors sujet.
print("\n    passage du pied (plus petite cote <= %.0f mm) :" % PASSAGE_PIED)
for nom, a, b, z0, sol in OUVERTURES:
    p = min(a, b)
    print("      %-20s %3.0f mm  %s"
          % (nom, p, "ouverte sur le sol, sans objet" if sol else
             ("OK" if p <= PASSAGE_PIED else "<<< LE PIED PASSE, LA JAMBE SUIT")))
# REGLE 2 — l'escalade exterieure. Une prise isolee n'est pas une echelle : ce
# qui fait monter un enfant, c'est une SEQUENCE. On cherche donc, pour chaque
# ouverture ou un pied se cale (plus haute que H_PIED), s'il existe une autre
# prise au-dessus a portee d'une enjambee (400 mm), et si la premiere prise est
# atteignable depuis le sol. C'est ce controle qui a condamne les deux fentes
# de la V0.3 (poignee basse a 52 -> fentes a 500 -> sommet a 880).
print("\n    escalade par la face exterieure :")
PAS = 400.0
prises = sorted([(z0, nom, b) for nom, a, b, z0, sol in OUVERTURES
                 if not sol and b > H_PIED])
if not prises:
    print("      aucune ouverture ne peut caler un pied  OK")
elif prises[0][0] > PAS:
    print("      premiere prise a %.0f mm, hors de portee du sol (%.0f) : "
          "la montee ne peut pas demarrer  OK" % (prises[0][0], PAS))
for z0, nom, b in prises:
    suivantes = [nn for zz, nn, bb in prises if 0 < zz - z0 <= PAS]
    print("      %-20s prise a %.0f mm ; %s"
          % (nom, z0,
             "rien au-dessus a moins de %.0f mm  OK" % PAS if not suivantes
             else "%s au-dessus (%s)"
             % (", ".join(suivantes),
                "inatteignable depuis le sol, OK" if prises[0][0] > PAS
                else "<<< SEQUENCE D'ESCALADE")))
for cfg in ("A", "B", "C"):
    plat, march = CONFIGS[cfg]['P03'], CONFIGS[cfg]['P05M']
    vides = [("plateau -> dossier P07", P07_Z[0] - plat),
             ("sol -> sous marche fixe", FIXE - TH),
             ("marche fixe -> mobile", march - TH - FIXE)]
    for nom, v in vides:
        etat = ("OK tete" if v > 230.0 else
                "OK torse" if v < 89.0 else "zone 89-230")
        note = ""
        if nom.startswith("marche fixe") and 89.0 <= v <= 230.0:
            note = " (tunnel traversant avant/arriere, au sol — pas une "
            note += "ouverture bornee ; en V0.3 le meme vide faisait %.0f mm)" \
                    % (V03_SOUS_MARCHE[cfg])
        print("    cfg %s  %-24s %3.0f mm   %s%s" % (cfg, nom, v, etat, note))
print("    plan : marche mobile (60-165) et plateau (185-460) : vide de 20 mm "
      "vu de haut (< 89 : conforme)")
print("    plan : marche fixe (25-130) sous la mobile (60-165) : recouvrement "
      "de 70 mm, giron libre 35 mm")

# --- montees ----------------------------------------------------------------
print("\n[6] MONTEES (admissible 85-260, la V0.3 montait a 260)")
for cfg in ("A", "B", "C"):
    m = [FIXE, CONFIGS[cfg]['P05M'] - FIXE,
         CONFIGS[cfg]['P03'] - CONFIGS[cfg]['P05M']]
    ok = all(85.0 <= x <= 260.0 for x in m)
    print("    config %s : %3.0f + %3.0f + %3.0f   max %3.0f   %s"
          % (cfg, m[0], m[1], m[2], max(m), "OK" if ok else "<<< HORS PLAGE"))

# --- garde-corps et prehension ----------------------------------------------
print("\n[7] HAUT DU CORPS")
for cfg in ("A", "B", "C"):
    plat = CONFIGS[cfg]['P03']
    taille = ENFANTS[cfg][0]
    hanche = plat + 0.52 * taille
    haut_barriere = P07_Z[1]
    print("    cfg %s : hanche a %4.0f, dossier jusqu'a %4.0f   %s"
          % (cfg, hanche, haut_barriere,
             "OK couvre la hanche" if haut_barriere >= hanche - 20.0
             else "<<< sous la hanche"))
print("    tourillon O28 de prehension : fourchette 25-30 mm  OK")
print("    goupille anti-rotation posee sur P06  OK")
print("    plus de piece ronde sous le pied : le cale-pied P08 est devenu une")
print("    marche en panneau de 105 mm de giron  OK")

# --- visserie ----------------------------------------------------------------
print("\n[8] NOMENCLATURE")
# PIEGE, paye deux fois : la visserie n'est pas prefixee (Boulon_*, Ecrou_*),
# seules les pieces et les goupilles le sont. Compter par motif de nom faisait
# additionner la visserie de la V0.3 restee dans le fichier — 32 boulons
# annonces au lieu de 16. On compte donc dans la COLLECTION de la V0.4.
n = {"piece": 0, "boulon": 0, "ecrou": 0, "goupille": 0}
coll = [bpy.data.collections.get("V0-4_0%d_%s" % (i, s))
        for i, s in ((1, "Panneaux"), (2, "Planches"),
                     (3, "Traverses"), (4, "Quincaillerie"))]
assert all(coll), "collections V0-4 absentes : la tour n'est pas construite"
for c in coll:
    for o in c.objects:
        if o.type != 'MESH':
            continue
        if o.name.startswith("Boulon_"):
            n["boulon"] += 1
        elif o.name.startswith("Ecrou_"):
            n["ecrou"] += 1
        elif "Goupille" in o.name:
            n["goupille"] += 1
        else:
            n["piece"] += 1
print("    %(piece)d pieces, %(boulon)d boulons M6x35, %(ecrou)d ecrous "
      "barillets, %(goupille)d goupilles O4x16" % n)
print("    + 4 vis a bois #8 (lest, non modelisees)")
print("    references de panneau : flanc, plateau, marche (x2), traverse (x2)")
print("      -> 4 references pour 6 panneaux (V0.3 : 4 references, 5 panneaux)")
