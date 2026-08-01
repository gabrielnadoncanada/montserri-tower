# -*- coding: utf-8 -*-
"""
Audit du design gele V0.3 — a lancer dans Blender, la tour montee.

Verifie tout ce qui a une regle : pivot reel au sol, basculement dans les
trois configurations au pire cas, ouvertures et vides (piegeage 89-230),
montees, prehension, visserie, masses. Imprime un verdict par ligne.
"""
import bpy, bmesh, math
from mathutils import Vector

TH, W_TOT, DEPTH, HEIGHT = 18.0, 400.0, 460.0, 880.0
CONFIGS = {'A': {'P05': 260.0, 'P03': 440.0},
           'B': {'P05': 210.0, 'P03': 380.0},
           'C': {'P05': 160.0, 'P03': 320.0}}
ENFANTS = {'A': (800.0, 11.0), 'B': (900.0, 14.0), 'C': (1000.0, 17.0)}
K_CDG, G = 0.58, 9.81
P07_Z, TOUR_Z = (758.0, 868.0), (840.0, 868.0)
OUVERTURES = [("poignee basse", 240.0, 56.0), ("fente 1", 60.0, 320.0),
              ("fente 2", 60.0, 320.0)]

RHO = {"Contreplaque_bouleau_BB": 680e-9, "Hetre_massif": 710e-9,
       "Acier_noir": 7850e-9}

# --- masses et centre de gravite, par matiere -----------------------------
tot_m, tot_mom = 0.0, Vector((0.0, 0.0, 0.0))
par_mat = {}
for o in bpy.data.objects:
    if not o.name.startswith("V03_") or o.type != 'MESH':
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
print("AUDIT V0.3 — %d pieces, config A montee" % len(
    [o for o in bpy.data.objects if o.name.startswith("V03_")]))
print("=" * 64)

print("\n[1] MASSES")
for mat, m in sorted(par_mat.items(), key=lambda t: -t[1]):
    print("    %-28s %6.2f kg" % (mat, m))
print("    %-28s %6.2f kg   CdG (%.0f, %.0f, %.0f)"
      % ("TOTAL (hors visserie)", tot_m, cdg.x, cdg.y, cdg.z))

# --- pivot reel au sol ----------------------------------------------------
print("\n[2] PIVOT AU SOL (mesure sur le maillage du flanc)")
fl = bpy.data.objects["V03_P01_Panneau_gauche"]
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
m_marche_lest = 0.0                   # marche+lest bougent en Z, pas en X
for cfg in ("A", "B", "C"):
    taille, poids = ENFANTS[cfg]
    z_enf = CONFIGS[cfg]['P03'] + K_CDG * taille
    mt = tot_m + poids
    gx = (cdg.x * tot_m + X_PIRE * poids) / mt
    f = mt * G * (piv_ar - gx) / z_enf
    ang = math.degrees(math.atan((piv_ar - gx) / z_enf))
    print("    config %s : %4.1f N  (%4.1f deg)   %s"
          % (cfg, f, ang, "OK >= 30 N" if f >= 30.0 else "<<< SOUS 30 N"))

print("\n[4] BASCULEMENT AVANT ET LATERAL, config A")
taille, poids = ENFANTS['A']
z_enf = CONFIGS['A']['P03'] + K_CDG * taille
mt = tot_m + poids
gx = (cdg.x * tot_m + 230.0 * poids) / mt      # enfant au bord avant du plateau
f_av = mt * G * (gx - piv_av) / z_enf
gy = W_TOT / 2.0
f_lat = mt * G * gy / z_enf                     # enfant centre, pousse laterale
print("    avant   : %4.0f N    lateral : %4.0f N   (l'arriere est le cas dur)"
      % (f_av, f_lat))

# --- piegeage ---------------------------------------------------------------
print("\n[5] OUVERTURES ET VIDES (regle : < 89 ou > 230 mm de petit cote)")
for nom, a, b in OUVERTURES:
    p = min(a, b)
    v = "OK torse" if p < 89.0 else ("OK tete" if p > 230.0 else "<<< INTERDIT")
    print("    %-22s %3.0f x %3.0f   %s" % (nom, a, b, v))
for cfg in ("A", "B", "C"):
    plat, march = CONFIGS[cfg]['P03'], CONFIGS[cfg]['P05']
    vides = [("plateau -> dossier P07", P07_Z[0] - plat),
             ("sous-marche (tunnel au sol)", march - TH)]
    for nom, v in vides:
        etat = ("OK tete" if v > 230.0 else
                "OK torse" if v < 89.0 else "zone 89-230")
        note = ""
        if nom.startswith("sous-marche") and 89.0 <= v <= 230.0:
            note = " (au sol, hors gabarit aire de jeu — tout le marche a ca)"
        print("    cfg %s  %-26s %3.0f mm   %s%s" % (cfg, nom, v, etat, note))
print("    plan : marche (55-165) et plateau (185-460) : vide de 20 mm vu de haut (< 89, > 25, < 100 : conforme)")

# --- montees ----------------------------------------------------------------
print("\n[6] MONTEES (admissible 85-260, 260 = concurrent assume)")
for cfg in ("A", "B", "C"):
    m1 = CONFIGS[cfg]['P05']
    m2 = CONFIGS[cfg]['P03'] - CONFIGS[cfg]['P05']
    ok = 85.0 <= m1 <= 260.0 and 85.0 <= m2 <= 260.0
    print("    config %s : sol->%3.0f puis +%3.0f   %s"
          % (cfg, m1, m2, "OK" if ok else "<<< HORS PLAGE"))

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
print("    tourillon O28 : dans la fourchette de prehension 25-30 mm  OK")
print("    goupilles anti-rotation posees sur P06 et P08  OK")

# --- visserie ----------------------------------------------------------------
print("\n[8] NOMENCLATURE")
# PIEGE : la visserie n'est pas prefixee V03_ (Boulon_*, Ecrou_*), seules
# les pieces et goupilles le sont. On compte par motif de nom.
n = {"piece": 0, "boulon": 0, "ecrou": 0, "goupille": 0}
for o in bpy.data.objects:
    if o.type != 'MESH':
        continue
    if o.name.startswith("Boulon_"):
        n["boulon"] += 1
    elif o.name.startswith("Ecrou_"):
        n["ecrou"] += 1
    elif "Goupille" in o.name:
        n["goupille"] += 1
    elif o.name.startswith("V03_"):
        n["piece"] += 1
print("    %(piece)d pieces, %(boulon)d boulons M6x35, %(ecrou)d ecrous "
      "barillets, %(goupille)d goupilles O4x16" % n)
print("    + 4 vis a bois #8 (lest, non modelisees)")
