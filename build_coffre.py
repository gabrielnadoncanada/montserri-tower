# -*- coding: utf-8 -*-
"""
Coffre a jouets ouvert — generateur parametrique.

Toutes les cotes viennent de module_coffre.py. Le script se controle lui-meme
a la fin : conflits de rainure, puis controle metrologique.

Repere : X = profondeur, Y = LONGUEUR du coffre, Z = hauteur. 1 unite = 1 mm.
Les flancs sont donc les cotes COURTS, aux deux extremites de Y.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\build_coffre.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, bpy
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import materials_kit as MAT
import module_coffre as M

PFX = "CF_"
TH = M.EPAISSEUR
PROF, LONG, H = M.PROF_HORS, M.LONG_HORS, M.HAUTEUR
RP = M.RAINURE_PROF
FZ = M.FOND_Z

# --- nettoyage par PREFIXE, jamais par liste de noms figee -----------------
for c in list(bpy.data.collections):
    if c.name.startswith("CF"):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and not o.users_collection:
        bpy.data.objects.remove(o, do_unlink=True)

racine = K.collection("CF")
c_flanc = K.collection("CF_01_Flancs", racine)
c_corps = K.collection("CF_02_Corps", racine)
c_hw = K.collection("CF_03_Quincaillerie", racine)

MAT_PLY = (bpy.data.materials.get("Contreplaque_bouleau_BB") or
           K.mat("Contreplaque_bouleau_BB", (0.780, 0.640, 0.440), rough=0.55))
MAT_STEEL = (bpy.data.materials.get("Acier_noir") or
             K.mat("Acier_noir", (0.05, 0.05, 0.055), rough=0.35, metal=0.9))

# =====================================================================
# 1. FLANCS — profil dans le plan XZ, extrude selon Y
# =====================================================================
# L'arche de pied FAIT PARTIE DU PROFIL. La decouper au booleen avec une boite
# et deux cylindres donne deux disques poses sous le panneau au lieu d'une
# arche : un contour se dessine, il ne se soustrait pas.
_a0 = (PROF - M.ARCHE_L) / 2.0
_a1 = _a0 + M.ARCHE_L
PROFIL = [
    ((0.0, 0.0), 10.0),                 # pied avant
    ((_a0, 0.0), 22.0),                 # entree de l'arche
    ((_a0, M.ARCHE_H), 24.0),           # angle rentrant, congé large
    ((_a1, M.ARCHE_H), 24.0),
    ((_a1, 0.0), 22.0),
    ((PROF, 0.0), 10.0),                # pied arriere
    ((PROF, H), M.R_COIN),              # coins hauts : le coffre se prend a
    ((0.0, H), M.R_COIN),               # pleines mains, rien de vif en haut
]
pts = K.fillet_polygon(PROFIL)

for i, y0 in enumerate((0.0, LONG - TH)):
    nom = PFX + "P0%d_Flanc_%s" % (i + 1, "gauche" if i == 0 else "droit")
    ob = K.make_prism(nom, pts, y0, y0 + TH, c_flanc, MAT_PLY, axis='Y')
    MAT.etiqueter_contreplaque(ob, 'Y', 'Z', epaisseur=TH)
    cut = K.Cutter()

    # poignee : fente a bouts arrondis
    px = PROF / 2.0
    pz = M.POIGNEE_Z
    r = M.POIGNEE_H / 2.0
    cut.box(px - M.POIGNEE_L / 2.0 + r, px + M.POIGNEE_L / 2.0 - r,
            y0 - 5.0, y0 + TH + 5.0, pz - r, pz + r)
    for cx in (px - M.POIGNEE_L / 2.0 + r, px + M.POIGNEE_L / 2.0 - r):
        cut.cyl((cx, y0 + TH / 2.0, pz), 'Y', r, TH + 10.0, 24)

    # Rainures : les panneaux longs et le fond sont LOGES, ils ne posent pas
    # sur un tasseau. La rainure reprend le cisaillement, les boulons ne font
    # que retenir le panneau dans son logement.
    face = y0 + TH if i == 0 else y0
    prof = RP if i == 0 else -RP
    # les deux longs, sur toute la hauteur utile
    cut.dado(face, prof, -1.0, TH + 0.2, FZ - TH - 0.2, H + 1.0)
    cut.dado(face, prof, PROF - TH - 0.2, PROF + 1.0, FZ - TH - 0.2, H + 1.0)
    # le fond
    cut.dado(face, prof, -1.0, PROF + 1.0, FZ - TH - 0.2, FZ + 0.2)
    cut.apply(ob, "CUT_flanc_%d" % i)
    K.add_bevel(ob, 0.8)

# =====================================================================
# 2. PANNEAUX LONGS ET FOND
# =====================================================================
Y0 = TH - RP
Y1 = LONG - TH + RP

# Panneau avant : encoche de prise ouverte vers le haut. Ouverte, donc jamais
# un piege a doigts — une lumiere fermee dans un bord se referme sur la main.
#
# L'encoche fait partie du PROFIL, elle n'est pas soustraite : ses deux angles
# rentrants doivent etre congés, et un congé rentrant ajoute de la matiere.
# Aucun booleen de soustraction ne peut le produire — c'est le meme piege que
# l'arche de pied.
ey = LONG / 2.0
er = M.ENCOCHE_L / 2.0
PROFIL_AV = [
    ((Y0, FZ - TH), 0.0),
    ((Y1, FZ - TH), 0.0),
    ((Y1, H), M.R_COIN),
    ((ey + er, H), 14.0),                    # entree de l'encoche
    ((ey + er, H - M.ENCOCHE_H), 20.0),      # angle rentrant
    ((ey - er, H - M.ENCOCHE_H), 20.0),
    ((ey - er, H), 14.0),
    ((Y0, H), M.R_COIN),
]
ob = K.make_prism(PFX + "P03_Long_avant", K.fillet_polygon(PROFIL_AV),
                  0.0, TH, c_corps, MAT_PLY, axis='X')
MAT.etiqueter_contreplaque(ob, 'X', 'Y', epaisseur=TH)
K.add_bevel(ob, 0.8)

ob = K.make_box(PFX + "P04_Long_arriere", PROF - TH, PROF, Y0, Y1,
                FZ - TH, H, c_corps, MAT_PLY)
MAT.etiqueter_contreplaque(ob, 'X', 'Y', epaisseur=TH)
K.add_bevel(ob, 0.8)

# Fond : loge dans les flancs, entre les deux longs.
ob = K.make_box(PFX + "P05_Fond", TH - RP, PROF - TH + RP, Y0, Y1,
                FZ - TH, FZ, c_corps, MAT_PLY)
MAT.etiqueter_contreplaque(ob, 'Z', 'Y', epaisseur=TH)

# =====================================================================
# 3. QUINCAILLERIE
# =====================================================================
bolt = K.bolt_mesh("MESH_Boulon_cf", M.BOULON_DIA, 35.0, 10.5, 5.4, MAT_STEEL)
n_bolt = 0
for y in (TH / 2.0, LONG - TH / 2.0):
    rot = K.ROT_PLUS_Y if y < LONG / 2 else K.ROT_MINUS_Y
    cibles = [(TH / 2.0, z) for z in M.PERCAGES_LONG]
    cibles += [(PROF - TH / 2.0, z) for z in M.PERCAGES_LONG]
    cibles += [(PROF / 2.0, M.PERCAGE_FOND)]
    for x, z in cibles:
        K.place(bolt, "Boulon_%02d" % n_bolt, (x, y, z), c_hw, rot)
        n_bolt += 1

# =====================================================================
# 4. VUE 3D — le piege de la scene millimetrique
# =====================================================================
for _a in getattr(bpy.context.screen, "areas", []):
    if _a.type == 'VIEW_3D':
        for _sp in _a.spaces:
            if _sp.type == 'VIEW_3D':
                _sp.clip_start, _sp.clip_end = 1.0, 100000.0
                _sp.shading.type = 'SOLID'
for _cam in bpy.data.cameras:
    _cam.clip_start, _cam.clip_end = 1.0, 100000.0

# =====================================================================
# 5. CONTROLES
# =====================================================================
print("\n--- coffre a jouets %s ---" % M.VERSION)
print("boulons places : %d (attendu %d)" % (n_bolt, M.NB_BOULONS))

rapport = K.check({
    PFX + "P01_Flanc_gauche": [(0.0, PROF), (0.0, TH), (0.0, H)],
    PFX + "P02_Flanc_droit": [(0.0, PROF), (LONG - TH, LONG), (0.0, H)],
    PFX + "P03_Long_avant": [(0.0, TH), (Y0, Y1), (FZ - TH, H)],
    PFX + "P04_Long_arriere": [(PROF - TH, PROF), (Y0, Y1), (FZ - TH, H)],
    PFX + "P05_Fond": [(TH - RP, PROF - TH + RP), (Y0, Y1), (FZ - TH, FZ)],
})

masse = sum(p.surface() for p in M.PIECES) * 0.018 * 680.0
print("bois : %.1f kg" % masse)
print("quincaillerie : %d boulons M6 + %d ecrous barillets"
      % (M.NB_BOULONS, M.NB_BOULONS))
