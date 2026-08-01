# -*- coding: utf-8 -*-
"""
Tour d'apprentissage "Petit Eveil" - Plan de fabrication V0.1
Modele parametrique Blender - 1 unite Blender = 1 mm (scale_length = 0.001)

Repere du plan :
    X  -> vers le comptoir (profondeur 560)
    Y  -> hauteur          (dans Blender : Z)
    Z  -> largeur          (dans Blender : Y, 0 = face exterieure panneau gauche)
"""

import bpy, bmesh, math
from mathutils import Vector, Matrix

# =====================================================================
# 1. PARAMETRES GENERAUX
# =====================================================================
TH        = 18.0            # epaisseur contreplaque
W_IN      = 424.0           # largeur interieure libre
W_TOT     = W_IN + 2 * TH   # 460
DEPTH     = 560.0           # profondeur totale
HEIGHT    = 900.0           # hauteur totale
TOP_X     = 185.0           # largeur du dessus (point D)
DADO_D    = 6.0             # profondeur rainure
DADO_H    = TH + 0.4        # hauteur rainure = 18.4
PIECE_W   = W_IN + 2 * DADO_D   # 436 : largeur des pieces ajustables

HOLE_D    = 6.5             # diametre traversant
CBORE_D   = 12.0            # lamure exterieure
CBORE_DP  = 2.0
DOWEL_D   = 10.2            # logement ecrou cylindrique
DOWEL_DP  = 13.0            # profondeur max
DOWEL_OFF = 15.0            # distance centre / bord lateral
DOWEL_LEN = 12.0            # longueur reelle de l'ecrou barillet

GRIP_W, GRIP_DP, GRIP_STEP, GRIP_MARGIN = 3.0, 1.0, 15.0, 20.0

CONFIG    = 'A'             # configuration assemblee

# Hauteur de la surface superieure par configuration
CONFIGS = {
    'A': {'P05': 165.0, 'P04': 315.0, 'P03': 465.0},   # petit enfant
    'B': {'P05': 130.0, 'P04': 255.0, 'P03': 385.0},   # intermediaire
    'C': {'P05':  95.0, 'P04': 200.0, 'P03': 305.0},   # enfant plus grand
}

# Pieces ajustables : emprise en X, largeur (profondeur d'assise), centres de fixation
PIECES = {
    'P05': dict(x0= 40.0, x1=190.0, bolts=[ 75.0, 155.0], label="P05_Marche_inferieure"),
    'P04': dict(x0=130.0, x1=305.0, bolts=[170.0, 265.0], label="P04_Marche_superieure"),
    'P03': dict(x0=200.0, x1=545.0, bolts=[250.0, 495.0], label="P03_Plateforme_debout"),
}

# Traverses fixes : emprise X, emprise Z(hauteur), fixations, face de percage du barillet
RAILS = {
    'P06': dict(x0=165.0, x1=183.0, z0=710.0, z1=780.0, bx=174.0, bz=[730.0, 760.0],
                dowel_from='max', label="P06_Barre_securite_arriere"),
    'P07': dict(x0=530.0, x1=548.0, z0=795.0, z1=885.0, bx=539.0, bz=[820.0, 860.0],
                dowel_from='min', label="P07_Traverse_sup_comptoir"),
    'P08': dict(x0= 70.0, x1= 88.0, z0= 30.0, z1=120.0, bx= 79.0, bz=[ 55.0,  95.0],
                dowel_from='max', label="P08_Traverse_inf_entree"),
    'P09': dict(x0=520.0, x1=538.0, z0= 30.0, z1=120.0, bx=529.0, bz=[ 55.0,  95.0],
                dowel_from='min', label="P09_Traverse_inf_comptoir"),
}

# Profil exterieur des panneaux : (X, hauteur) + rayon de coin
PANEL_PROFILE = [((0.0,   0.0), 25.0),    # A coin inf. cote entree
                 ((DEPTH, 0.0), 20.0),    # B coin inf. cote comptoir
                 ((DEPTH, HEIGHT), 20.0), # C coin sup. cote comptoir
                 ((TOP_X, HEIGHT), 30.0)] # D coin sup. cote entree

# Cote gauche : y 0..18 (exterieur y=0) / cote droit : y 442..460 (exterieur y=460)
SIDES = {'L': dict(out=0.0,     inn=TH,           sgn= 1.0),
         'R': dict(out=W_TOT,   inn=W_TOT - TH,   sgn=-1.0)}

AXIS_ROT = {'X': Matrix.Rotation(math.radians(90.0), 4, 'Y'),
            'Y': Matrix.Rotation(math.radians(-90.0), 4, 'X'),
            'Z': Matrix.Identity(4)}

# =====================================================================
# 2. UTILITAIRES
# =====================================================================
def clear_all():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)
    for db in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
               bpy.data.cameras, bpy.data.lights):
        for blk in list(db):
            if blk.users == 0:
                db.remove(blk)


def new_collection(name, parent=None):
    coll = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(coll)
    return coll


def fillet_polygon(profile, seg_angle=6.0):
    """profile = [((x, y), rayon), ...] en CCW -> liste de points arrondis."""
    n = len(profile)
    out = []
    for i in range(n):
        p = Vector(profile[i][0]); r = profile[i][1]
        prv = Vector(profile[i - 1][0]); nxt = Vector(profile[(i + 1) % n][0])
        if r <= 0.0:
            out.append((p.x, p.y)); continue
        v1, v2 = prv - p, nxt - p
        u1, u2 = v1.normalized(), v2.normalized()
        ang = u1.angle(u2)
        t = min(r / math.tan(ang / 2.0), v1.length * 0.49, v2.length * 0.49)
        r_eff = t * math.tan(ang / 2.0)
        p1, p2 = p + u1 * t, p + u2 * t
        c = p + (u1 + u2).normalized() * (r_eff / math.sin(ang / 2.0))
        a1 = math.atan2((p1 - c).y, (p1 - c).x)
        a2 = math.atan2((p2 - c).y, (p2 - c).x)
        da = (a2 - a1 + math.pi) % (2.0 * math.pi) - math.pi
        steps = max(2, int(abs(math.degrees(da)) / seg_angle) + 1)
        # parcours : on arrive du sommet precedent (p1) et on repart vers le suivant (p2)
        for k in range(steps + 1):
            a = a1 + da * (k / steps)
            out.append((c.x + r_eff * math.cos(a), c.y + r_eff * math.sin(a)))
    return out


def bm_box(bm, x0, x1, y0, y1, z0, z1):
    m = (Matrix.Translation(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)) @
         Matrix.Diagonal(Vector((x1 - x0, y1 - y0, z1 - z0, 1.0))))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def bm_cyl(bm, center, axis, radius, depth, seg=32):
    m = Matrix.Translation(Vector(center)) @ AXIS_ROT[axis]
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=radius, radius2=radius, depth=depth, matrix=m)


def bm_to_object(bm, name, coll, mat=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.validate()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    return ob


def make_prism(name, pts_xz, y0, y1, coll, mat=None):
    """Polygone dans le plan (X, Z) extrude selon Y."""
    bm = bmesh.new()
    verts = [bm.verts.new((p[0], y0, p[1])) for p in pts_xz]
    face = bm.faces.new(verts)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    moved = [e for e in res['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=moved, vec=(0.0, y1 - y0, 0.0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0.0:            # solide retourne -> booleens inverses
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm_to_object(bm, name, coll, mat)


def apply_cutter(target, cutter_bm, name="CUT"):
    """Booleen DIFFERENCE applique sans bpy.ops."""
    cutter = bm_to_object(cutter_bm, name, bpy.context.scene.collection)
    mod = target.modifiers.new("bool", 'BOOLEAN')
    mod.object = cutter
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    # indispensable : le cutter contient des primitives qui s'auto-intersectent
    # (lamures coaxiales aux trous, rainures A/C qui se croisent)
    mod.use_self = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    new_me = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    old_me = target.data
    target.data = new_me
    target.modifiers.remove(mod)
    bpy.data.meshes.remove(old_me)
    bpy.data.objects.remove(cutter, do_unlink=True)


def add_bevel(ob, width=0.6, segments=2):
    """Casse-arete cosmetique (non applique : les cotes du mesh restent nominales)."""
    m = ob.modifiers.new("Casse_arete", 'BEVEL')
    m.width = width
    m.segments = segments
    m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(35.0)
    m.harden_normals = False


def make_material(name, color, rough=0.5, metal=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return mat


# =====================================================================
# 3. CONSTRUCTION
# =====================================================================
clear_all()

scn = bpy.context.scene
scn.unit_settings.system = 'METRIC'
scn.unit_settings.scale_length = 0.001
scn.unit_settings.length_unit = 'MILLIMETERS'

root      = new_collection("Tour_Petit_Eveil")
c_panels  = new_collection("01_Panneaux_lateraux", root)
c_adj     = new_collection("02_Pieces_ajustables", root)
c_rails   = new_collection("03_Traverses_fixes", root)
c_hw      = new_collection("04_Quincaillerie", root)
c_mark    = new_collection("05_Marquage_A_B_C", root)

MAT_PLY   = make_material("Contreplaque_bouleau_BB", (0.780, 0.640, 0.440), 0.55)
MAT_EDGE  = make_material("Chant_contreplaque",      (0.720, 0.580, 0.400), 0.65)
MAT_STEEL = make_material("Acier_8_8",               (0.560, 0.570, 0.590), 0.32, 1.0)
MAT_TPE   = make_material("Patin_TPE",               (0.045, 0.045, 0.050), 0.85)
MAT_MARK  = make_material("Marquage_grave",          (0.180, 0.140, 0.100), 0.70)

profile_pts = fillet_polygon(PANEL_PROFILE)

report = []

# ---------------------------------------------------------------------
# 3.1 Panneaux lateraux P01 / P02
# ---------------------------------------------------------------------
panels = {}
for side, code in (('L', 'P01'), ('R', 'P02')):
    s   = SIDES[side]
    y0  = min(s['out'], s['inn'])
    y1  = max(s['out'], s['inn'])
    name = "%s_Panneau_lateral_%s" % (code, "gauche" if side == 'L' else "droit")
    ob = make_prism(name, profile_pts, y0, y1, c_panels, MAT_PLY)

    cut = bmesh.new()

    # --- rainures des 3 configurations (ouvertes jusqu'au bord incline)
    dy0 = s['inn'] - DADO_D if side == 'L' else s['inn']
    dy1 = s['inn'] + 2.0    if side == 'L' else s['inn'] + DADO_D
    if side == 'R':
        dy0 = s['inn'] - 2.0
        dy1 = s['inn'] + DADO_D
    for cfg, tops in CONFIGS.items():
        for code_p, top in tops.items():
            x_end = PIECES[code_p]['x1']
            bm_box(cut, -20.0, x_end, dy0, dy1, top - DADO_H, top)

    def drill(x, z):
        """Trou traversant Ø6,5 + lamure exterieure Ø12 x 2 mm."""
        bm_cyl(cut, (x, s['out'] + s['sgn'] * 9.0, z), 'Y', HOLE_D / 2.0, 60.0)
        # lamure : de (exterieur - 5) a (exterieur + 2) en profondeur matiere
        bm_cyl(cut, (x, s['out'] + s['sgn'] * (CBORE_DP - 5.0) / 2.0, z),
               'Y', CBORE_D / 2.0, 5.0 + CBORE_DP)

    # --- percages des pieces ajustables (les 3 configurations)
    for cfg, tops in CONFIGS.items():
        for code_p, top in tops.items():
            for bx in PIECES[code_p]['bolts']:
                drill(bx, top - 9.0)

    # --- percages des traverses fixes
    for code_r, r in RAILS.items():
        for bz in r['bz']:
            drill(r['bx'], bz)

    apply_cutter(ob, cut, "CUT_" + code)
    add_bevel(ob)
    panels[side] = ob
    report.append("%s : %s" % (code, tuple(round(d, 2) for d in ob.dimensions)))

# ---------------------------------------------------------------------
# 3.2 Pieces ajustables P03 / P04 / P05 (configuration assemblee)
# ---------------------------------------------------------------------
py0, py1 = TH - DADO_D, W_TOT - TH + DADO_D          # 12 .. 448
for code_p in ('P03', 'P04', 'P05'):
    p   = PIECES[code_p]
    top = CONFIGS[CONFIG][code_p]
    z0, z1 = top - TH, top
    name = "%s_config_%s" % (p['label'], CONFIG)

    bm = bmesh.new()
    bm_box(bm, p['x0'], p['x1'], py0, py1, z0, z1)
    ob = bm_to_object(bm, name, c_adj, MAT_PLY)

    cut = bmesh.new()
    # rainures antiderapantes (perpendiculaires au sens de montee)
    gx0, gx1 = p['x0'] + GRIP_MARGIN, p['x1'] - GRIP_MARGIN
    n_gr = int((gx1 - gx0) // GRIP_STEP)
    start = (gx0 + gx1) / 2.0 - (n_gr * GRIP_STEP) / 2.0
    for i in range(n_gr + 1):
        gx = start + i * GRIP_STEP
        bm_box(cut, gx - GRIP_W / 2.0, gx + GRIP_W / 2.0,
               py0 + GRIP_MARGIN, py1 - GRIP_MARGIN, z1 - GRIP_DP, z1 + 1.0)
    # logements d'ecrous barillets + percages de chant
    for bx in p['bolts']:
        for y_edge, sgn in ((py0, 1.0), (py1, -1.0)):
            yc = y_edge + sgn * DOWEL_OFF
            bm_cyl(cut, (bx, yc, z0 - 1.0 + DOWEL_DP / 2.0 + 0.5), 'Z',
                   DOWEL_D / 2.0, DOWEL_DP + 1.0)
            y_start = y_edge - sgn * 2.0
            bm_cyl(cut, (bx, y_start + sgn * 11.0, top - 9.0), 'Y', HOLE_D / 2.0, 22.0)
    apply_cutter(ob, cut, "CUT_" + code_p)
    add_bevel(ob, 0.5)
    report.append("%s : %s" % (code_p, tuple(round(d, 2) for d in ob.dimensions)))

# ---------------------------------------------------------------------
# 3.3 Traverses fixes P06 -> P09
# ---------------------------------------------------------------------
ry0, ry1 = TH, W_TOT - TH                            # 18 .. 442
for code_r in ('P06', 'P07', 'P08', 'P09'):
    r = RAILS[code_r]
    bm = bmesh.new()
    bm_box(bm, r['x0'], r['x1'], ry0, ry1, r['z0'], r['z1'])
    ob = bm_to_object(bm, r['label'], c_rails, MAT_PLY)

    cut = bmesh.new()
    x_face = r['x1'] if r['dowel_from'] == 'max' else r['x0']
    sgn_x  = -1.0 if r['dowel_from'] == 'max' else 1.0
    for bz in r['bz']:
        for y_edge, sgn in ((ry0, 1.0), (ry1, -1.0)):
            yc = y_edge + sgn * DOWEL_OFF
            bm_cyl(cut, (x_face + sgn_x * (DOWEL_DP / 2.0 - 0.5), yc, bz), 'X',
                   DOWEL_D / 2.0, DOWEL_DP + 1.0)
            bm_cyl(cut, (r['bx'], y_edge - sgn * 2.0 + sgn * 11.0, bz), 'Y',
                   HOLE_D / 2.0, 22.0)
    apply_cutter(ob, cut, "CUT_" + code_r)
    add_bevel(ob, 0.5)
    report.append("%s : %s" % (code_r, tuple(round(d, 2) for d in ob.dimensions)))

# ---------------------------------------------------------------------
# 3.4 Quincaillerie : boulons M6x35 + ecrous barillets M6
# ---------------------------------------------------------------------
# --- maillage partage du boulon (local +Z = sens d'enfoncement, z=0 = fond de lamure)
bm = bmesh.new()
bm_cyl(bm, (0.0, 0.0, -2.7), 'Z', 10.5 / 2.0, 5.4, 32)          # tete bombee
bm_cyl(bm, (0.0, 0.0, -5.4), 'Z', 8.6 / 2.0, 1.2, 32)           # arrondi de tete
bm_cyl(bm, (0.0, 0.0, 17.5), 'Z', 6.0 / 2.0, 35.0, 24)          # tige M6 x 35
bolt_me = bpy.data.meshes.new("MESH_Boulon_M6x35")
bm.to_mesh(bolt_me); bm.free()
bolt_me.materials.append(MAT_STEEL)

bm = bmesh.new()
bm_cyl(bm, (0.0, 0.0, 0.0), 'Z', 10.0 / 2.0, DOWEL_LEN, 32)     # ecrou barillet
bm_cyl(bm, (0.0, 0.0, 0.0), 'Y', 3.4 / 2.0, 12.0, 16)           # taraudage (axe du boulon)
dowel_me = bpy.data.meshes.new("MESH_Ecrou_barillet_M6")
bm.to_mesh(dowel_me); bm.free()
dowel_me.materials.append(MAT_STEEL)

ROT_L = Matrix.Rotation(math.radians(-90.0), 4, 'X')   # +Z local -> +Y global
ROT_R = Matrix.Rotation(math.radians(90.0), 4, 'X')    # +Z local -> -Y global

def place_bolt(name, x, z, side):
    ob = bpy.data.objects.new(name, bolt_me)
    c_hw.objects.link(ob)
    y = CBORE_DP if side == 'L' else W_TOT - CBORE_DP
    ob.matrix_world = Matrix.Translation((x, y, z)) @ (ROT_L if side == 'L' else ROT_R)
    return ob

def place_dowel(name, loc, axis):
    ob = bpy.data.objects.new(name, dowel_me)
    c_hw.objects.link(ob)
    rot = {'Z': Matrix.Identity(4),
           'X': Matrix.Rotation(math.radians(90.0), 4, 'Y')}[axis]
    ob.matrix_world = Matrix.Translation(loc) @ rot
    return ob

n_bolt = 0
# pieces ajustables (configuration assemblee uniquement)
for code_p in ('P03', 'P04', 'P05'):
    p, top = PIECES[code_p], CONFIGS[CONFIG][code_p]
    for bx in p['bolts']:
        for side in ('L', 'R'):
            place_bolt("Boulon_%s_%s_x%d" % (code_p, side, int(bx)), bx, top - 9.0, side)
            n_bolt += 1
        for y_edge, sgn in ((py0, 1.0), (py1, -1.0)):
            place_dowel("Ecrou_%s_x%d" % (code_p, int(bx)),
                        (bx, y_edge + sgn * DOWEL_OFF, top - TH - 0.5 + DOWEL_LEN / 2.0 + 0.5), 'Z')
# traverses fixes
for code_r in ('P06', 'P07', 'P08', 'P09'):
    r = RAILS[code_r]
    x_face = r['x1'] if r['dowel_from'] == 'max' else r['x0']
    sgn_x  = -1.0 if r['dowel_from'] == 'max' else 1.0
    for bz in r['bz']:
        for side in ('L', 'R'):
            place_bolt("Boulon_%s_%s_z%d" % (code_r, side, int(bz)), r['bx'], bz, side)
            n_bolt += 1
        for y_edge, sgn in ((ry0, 1.0), (ry1, -1.0)):
            place_dowel("Ecrou_%s_z%d" % (code_r, int(bz)),
                        (x_face + sgn_x * (DOWEL_LEN / 2.0 + 0.5), y_edge + sgn * DOWEL_OFF, bz), 'X')

# --- patins TPE antiderapants (oblongs : le chant ne fait que 18 mm)
bm = bmesh.new()
for x in (70.0, 500.0):
    for y in (TH / 2.0, W_TOT - TH / 2.0):
        bm_box(bm, x - 30.0, x + 30.0, y - 8.0, y + 8.0, -4.0, 0.0)
pads = bm_to_object(bm, "Patins_TPE_antiderapants", c_hw, MAT_TPE)

# ---------------------------------------------------------------------
# 3.5 Marquage A / B / C a cote des rainures de plateforme
# ---------------------------------------------------------------------
for cfg, tops in CONFIGS.items():
    for side in ('L', 'R'):
        s = SIDES[side]
        cu = bpy.data.curves.new("TXT_%s_%s" % (cfg, side), type='FONT')
        cu.body = cfg
        cu.size = 22.0
        cu.extrude = 0.4
        cu.align_x = 'CENTER'
        cu.align_y = 'CENTER'
        ob = bpy.data.objects.new("Marquage_%s_%s" % (cfg, side), cu)
        ob.data.materials.append(MAT_MARK)
        c_mark.objects.link(ob)
        y = -0.4 if side == 'L' else W_TOT + 0.4
        rot = (Matrix.Rotation(math.radians(90.0), 4, 'X') if side == 'L'
               else Matrix.Rotation(math.radians(90.0), 4, 'X') @ Matrix.Rotation(math.radians(180.0), 4, 'Y'))
        ob.matrix_world = Matrix.Translation((215.0, y, tops['P03'] + 16.0)) @ rot

# =====================================================================
# 4. SCENE : sol, eclairage, camera
# =====================================================================
bm = bmesh.new()
bm_box(bm, -900.0, 1600.0, -900.0, 1400.0, -8.0, -4.0)
floor = bm_to_object(bm, "Sol", root, make_material("Sol_atelier", (0.62, 0.60, 0.57), 0.75))

def add_light(name, loc, energy, size):
    ld = bpy.data.lights.new(name, type='AREA')
    ld.energy = energy
    ld.size = size
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    root.objects.link(ob)
    dirv = Vector((280.0, 230.0, 450.0)) - Vector(loc)
    ob.rotation_euler = dirv.to_track_quat('-Z', 'Y').to_euler()
    return ob

add_light("Key",  (-700.0, -900.0, 1600.0), 4.0e6, 1200.0)
add_light("Fill", (1500.0,  900.0,  900.0), 1.2e6, 1500.0)
add_light("Rim",  ( 200.0, 1600.0, 1400.0), 1.5e6, 1000.0)

cam_data = bpy.data.cameras.new("Camera")
cam_data.lens = 50.0
cam_data.clip_start = 10.0
cam_data.clip_end = 20000.0
cam = bpy.data.objects.new("Camera", cam_data)
cam.location = (-1250.0, -1500.0, 1250.0)
cam.rotation_euler = (Vector((280.0, 230.0, 430.0)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
root.objects.link(cam)
scn.camera = cam

world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
scn.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.9

# clipping des viewports (unites = mm)
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        for sp in area.spaces:
            if sp.type == 'VIEW_3D':
                sp.clip_start = 5.0
                sp.clip_end = 50000.0
                sp.shading.type = 'MATERIAL'

# =====================================================================
# 5. RAPPORT
# =====================================================================
tot = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in ('Sol',)]
mn = [1e9] * 3; mx = [-1e9] * 3
for o in tot:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            mn[i] = min(mn[i], w[i]); mx[i] = max(mx[i], w[i])

print("=" * 62)
print("TOUR D'APPRENTISSAGE PETIT EVEIL - configuration assemblee :", CONFIG)
print("=" * 62)
for line in report:
    print("  ", line)
print("   Encombrement (X profondeur, Y largeur, Z hauteur) : %.1f x %.1f x %.1f mm"
      % (mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]))
print("   Boulons M6x35 poses :", n_bolt)
print("   Objets mesh :", len(tot))
