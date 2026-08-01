# -*- coding: utf-8 -*-
"""
cnc_kit — boite a outils Blender pour meubles CNC en panneaux
(contreplaque, MDF, melamine). Convention : 1 unite Blender = 1 mm.

Chargement depuis Blender (via le MCP) :

    import sys, importlib
    sys.path.insert(0, r"C:\\Users\\gabri\\.claude\\skills\\blender-cnc-meuble\\scripts")
    import cnc_kit as K; importlib.reload(K)

Toutes les fonctions evitent bpy.ops (sauf rendu / sauvegarde) : elles marchent
donc sans contexte de fenetre, ce qui est indispensable via le MCP.
"""

import bpy, bmesh, math, os
from mathutils import Vector, Matrix

__all__ = [
    "setup_scene_mm", "collection", "mat",
    "fillet_polygon", "make_prism", "make_box", "bm_box", "bm_cyl", "bm_to_object",
    "Cutter", "add_bevel",
    "bolt_mesh", "dowel_mesh", "place",
    "bbox", "check", "check_dado_conflicts",
    "studio", "render_views", "save_blend",
    "regler_vues_mm",
]

AXIS_ROT = {'X': Matrix.Rotation(math.radians(90.0), 4, 'Y'),
            'Y': Matrix.Rotation(math.radians(-90.0), 4, 'X'),
            'Z': Matrix.Identity(4)}


# =====================================================================
# SCENE
# =====================================================================
def setup_scene_mm(clear=True, viewport_clip=True):
    """Scene en millimetres. 1 unite = 1 mm, affichage metrique correct."""
    if clear:
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        for c in list(bpy.data.collections):
            bpy.data.collections.remove(c)
        for db in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                   bpy.data.cameras, bpy.data.lights):
            for blk in list(db):
                if blk.users == 0:
                    db.remove(blk)
    scn = bpy.context.scene
    scn.unit_settings.system = 'METRIC'
    scn.unit_settings.scale_length = 0.001
    scn.unit_settings.length_unit = 'MILLIMETERS'
    if viewport_clip:
        regler_vues_mm()
    return scn


def regler_vues_mm(clip_start=1.0, clip_end=200000.0):
    """
    Rend la scene navigable : en unites millimetre, le clipping par defaut de
    Blender (0,01 a 1000) fait disparaitre le modele des qu'on dezoome au-dela
    d'un metre — soit tout de suite, un lit faisant 1382 unites.

    Passe sur TOUS les espaces de travail, pas seulement celui qui est affiche.
    C'est le piege : regler bpy.context.screen ne corrige que l'onglet courant,
    et le modele redisparait des qu'on bascule sur Modeling ou Shading. Les
    dix onglets par defaut de Blender sont dix VIEW_3D independantes.

    Regle aussi les cameras, dont le clipping est un reglage separe : a 2 m de
    recul, un clip_end de 100 donne un rendu entierement vide, sans message.
    """
    n = 0
    for scr in bpy.data.screens:
        for area in scr.areas:
            if area.type != 'VIEW_3D':
                continue
            for sp in area.spaces:
                if sp.type == 'VIEW_3D':
                    sp.clip_start, sp.clip_end = clip_start, clip_end
                    n += 1
    for cam in bpy.data.cameras:
        cam.clip_start = min(cam.clip_start, clip_start)
        cam.clip_end = max(cam.clip_end, clip_end)
    return n


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def mat(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


# Materiaux courants : mat(*MAT_PLY)
MAT_PLY   = ("Contreplaque_bouleau", (0.780, 0.640, 0.440), 0.55, 0.0)
MAT_MDF   = ("MDF_brut",             (0.520, 0.420, 0.330), 0.75, 0.0)
MAT_STEEL = ("Acier",                (0.560, 0.570, 0.590), 0.32, 1.0)
MAT_TPE   = ("TPE_noir",             (0.045, 0.045, 0.050), 0.85, 0.0)


# =====================================================================
# PROFILS 2D
# =====================================================================
def fillet_polygon(profile, seg_angle=6.0):
    """
    Arrondit les coins d'un polygone.
      profile = [((x, y), rayon), ...] parcouru en SENS ANTIHORAIRE
      retour  = [(x, y), ...] pret pour make_prism()

    Un coin de rayon R ne passe plus par le sommet : le contour est tangent.
    Un profil 0..560 avec R25 au coin commence donc a x = 5.66, pas a 0.
    C'est correct, ne pas "corriger".
    """
    n, out = len(profile), []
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
        # on arrive du sommet precedent (p1) et on repart vers le suivant (p2)
        for k in range(steps + 1):
            a = a1 + da * (k / steps)
            out.append((c.x + r_eff * math.cos(a), c.y + r_eff * math.sin(a)))
    return out


# =====================================================================
# PRIMITIVES
# =====================================================================
def _pt3(p, s, axis):
    return {'Y': (p[0], s, p[1]),
            'Z': (p[0], p[1], s),
            'X': (s, p[0], p[1])}[axis]


def bm_box(bm, x0, x1, y0, y1, z0, z1):
    m = (Matrix.Translation(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)) @
         Matrix.Diagonal(Vector((x1 - x0, y1 - y0, z1 - z0, 1.0))))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def bm_cyl(bm, center, axis, radius, depth, seg=32):
    """Cylindre centre sur `center`, axe 'X' | 'Y' | 'Z', longueur `depth`."""
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=radius, radius2=radius, depth=depth,
                          matrix=Matrix.Translation(Vector(center)) @ AXIS_ROT[axis])


def bm_to_object(bm, name, coll, material=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free(); me.validate()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    if material:
        ob.data.materials.append(material)
    return ob


def make_prism(name, pts, s0, s1, coll, material=None, axis='Y'):
    """
    Polygone 2D extrude le long de `axis` de s0 a s1.
      axis='Y' : pts = (x, z)   axis='Z' : pts = (x, y)   axis='X' : pts = (y, z)
    """
    bm = bmesh.new()
    verts = [bm.verts.new(_pt3(p, s0, axis)) for p in pts]
    face = bm.faces.new(verts)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    moved = [e for e in res['geom'] if isinstance(e, bmesh.types.BMVert)]
    vec = {'Y': (0.0, s1 - s0, 0.0), 'Z': (0.0, 0.0, s1 - s0), 'X': (s1 - s0, 0.0, 0.0)}[axis]
    bmesh.ops.translate(bm, verts=moved, vec=vec)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # PIEGE : sans ce test, le solide sort retourne et tous les booleens s'inversent
    if bm.calc_volume(signed=True) < 0.0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm_to_object(bm, name, coll, material)


def make_box(name, x0, x1, y0, y1, z0, z1, coll, material=None):
    bm = bmesh.new()
    bm_box(bm, x0, x1, y0, y1, z0, z1)
    return bm_to_object(bm, name, coll, material)


def add_bevel(ob, width=0.6, segments=2, angle=35.0):
    """
    Casse-arete COSMETIQUE, laisse non applique : les cotes du maillage
    restent nominales et donc mesurables. Ne jamais l'appliquer avant un
    controle metrologique.
    """
    m = ob.modifiers.new("Casse_arete", 'BEVEL')
    m.width, m.segments = width, segments
    m.limit_method, m.angle_limit = 'ANGLE', math.radians(angle)
    m.harden_normals = False
    return m


# =====================================================================
# USINAGE
# =====================================================================
class Cutter:
    """
    Accumule toutes les coupes d'une piece dans UN seul maillage, puis les
    applique en un unique booleen (bien plus rapide qu'un booleen par trou).
    """

    def __init__(self):
        self.bm = bmesh.new()
        self.n = 0

    # -- primitives brutes -------------------------------------------------
    def box(self, x0, x1, y0, y1, z0, z1):
        bm_box(self.bm, x0, x1, y0, y1, z0, z1); self.n += 1; return self

    def cyl(self, center, axis, radius, depth, seg=32):
        bm_cyl(self.bm, center, axis, radius, depth, seg); self.n += 1; return self

    # -- usinages types ----------------------------------------------------
    def dado(self, face, depth, x0, x1, z0, z1, normal='Y', over=2.0):
        """
        Rainure sur une face. `face` = coordonnee de la face usinee sur l'axe
        `normal`, `depth` = profondeur, positive vers l'interieur de la piece.
        depth > 0 : on creuse vers les valeurs decroissantes de l'axe normal.
        Pour une rainure DEBOUCHANTE, donner un x0 tres negatif (ex. -20).
        """
        a = face - depth                                   # fond de la rainure
        b = face + over if depth > 0 else face - over       # debordement cote vide
        lo, hi = min(a, b), max(a, b)
        if normal == 'Y':
            self.box(x0, x1, lo, hi, z0, z1)
        elif normal == 'X':
            self.box(lo, hi, x0, x1, z0, z1)
        else:
            self.box(x0, x1, z0, z1, lo, hi)
        return self

    def hole(self, pos, axis, dia, length=60.0, cbore=None, cbore_dia=None,
             cbore_depth=2.0, from_face=None):
        """
        Trou traversant + lamure optionnelle.
          pos       : (x, y, z) d'un point sur l'axe du trou
          from_face : coordonnee de la face exterieure sur `axis`
          cbore     : +1 si la matiere s'etend vers les valeurs croissantes de
                      l'axe depuis from_face, -1 sinon.
        """
        self.cyl(pos, axis, dia / 2.0, length)
        if cbore and from_face is not None:
            c = list(pos)
            i = "XYZ".index(axis)
            c[i] = from_face + cbore * (cbore_depth - 5.0) / 2.0
            self.cyl(tuple(c), axis, (cbore_dia or 12.0) / 2.0, 5.0 + cbore_depth)
        return self

    def pocket(self, center, axis, dia, depth, from_face, direction=1):
        """Logement borgne (ex. ecrou barillet) partant de `from_face`."""
        c = list(center)
        i = "XYZ".index(axis)
        c[i] = from_face + direction * (depth / 2.0 - 0.5)
        self.cyl(tuple(c), axis, dia / 2.0, depth + 1.0)
        return self

    def grip_grooves(self, x0, x1, y0, y1, top, width=3.0, depth=1.0,
                     step=15.0, margin=20.0, along='Y'):
        """Rainures antiderapantes sur une face superieure horizontale."""
        gx0, gx1 = (x0 + margin, x1 - margin) if along == 'Y' else (y0 + margin, y1 - margin)
        n = int((gx1 - gx0) // step)
        start = (gx0 + gx1) / 2.0 - (n * step) / 2.0
        for i in range(n + 1):
            g = start + i * step
            if along == 'Y':
                self.box(g - width / 2.0, g + width / 2.0,
                         y0 + margin, y1 - margin, top - depth, top + 1.0)
            else:
                self.box(x0 + margin, x1 - margin,
                         g - width / 2.0, g + width / 2.0, top - depth, top + 1.0)
        return self

    # -- application -------------------------------------------------------
    def apply(self, target, name="CUT"):
        """
        Booleen DIFFERENCE applique sans bpy.ops.
        use_self=True est OBLIGATOIRE : le cutter contient presque toujours des
        volumes qui s'auto-intersectent (lamure coaxiale a son trou, rainures
        qui se croisent). Sans lui, le solveur renvoie n'importe quoi — souvent
        le complement, parfois un objet vide, SANS message d'erreur.
        """
        cutter = bm_to_object(self.bm, name, bpy.context.scene.collection)
        mod = target.modifiers.new("bool", 'BOOLEAN')
        mod.object, mod.operation, mod.solver = cutter, 'DIFFERENCE', 'EXACT'
        mod.use_self = True
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        new_me = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
        old_me = target.data
        target.data = new_me
        target.modifiers.remove(mod)
        bpy.data.meshes.remove(old_me)
        bpy.data.objects.remove(cutter, do_unlink=True)
        return target


# =====================================================================
# QUINCAILLERIE
# =====================================================================
def bolt_mesh(name="MESH_Boulon", dia=6.0, length=35.0, head_dia=10.5,
              head_h=5.4, material=None):
    """
    Boulon oriente +Z local = sens d'enfoncement, z=0 = face d'appui de la tete.
    Poser avec place(..., rot=Matrix.Rotation(-90 deg, 4, 'X')) pour un axe +Y.
    """
    bm = bmesh.new()
    bm_cyl(bm, (0.0, 0.0, -head_h / 2.0), 'Z', head_dia / 2.0, head_h, 32)
    bm_cyl(bm, (0.0, 0.0, -head_h - 0.6), 'Z', head_dia * 0.82 / 2.0, 1.2, 32)
    bm_cyl(bm, (0.0, 0.0, length / 2.0), 'Z', dia / 2.0, length, 24)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if material:
        me.materials.append(material)
    return me


def dowel_mesh(name="MESH_Ecrou_barillet", dia=10.0, length=12.0,
               thread=3.4, material=None):
    """
    Ecrou barillet : corps sur +Z local, taraudage sur +Y local (= axe du
    boulon). Cette convention fait que la meme rotation oriente correctement
    le corps ET le taraudage.
    Attention : un cross-dowel du commerce fait 20 mm ; dans un panneau de
    18 mm il faut un modele court (10-13 mm).
    """
    bm = bmesh.new()
    bm_cyl(bm, (0.0, 0.0, 0.0), 'Z', dia / 2.0, length, 32)
    bm_cyl(bm, (0.0, 0.0, 0.0), 'Y', thread / 2.0, length, 16)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    if material:
        me.materials.append(material)
    return me


def place(mesh, name, loc, coll, rot=None):
    """Instancie un maillage partage (quincaillerie) sans le dupliquer."""
    ob = bpy.data.objects.new(name, mesh)
    coll.objects.link(ob)
    ob.matrix_world = Matrix.Translation(Vector(loc)) @ (rot or Matrix.Identity(4))
    return ob


ROT_PLUS_Y  = Matrix.Rotation(math.radians(-90.0), 4, 'X')   # +Z local -> +Y global
ROT_MINUS_Y = Matrix.Rotation(math.radians(90.0), 4, 'X')    # +Z local -> -Y global
ROT_PLUS_X  = Matrix.Rotation(math.radians(90.0), 4, 'Y')    # +Z local -> +X global
ROT_MINUS_X = Matrix.Rotation(math.radians(-90.0), 4, 'Y')   # +Z local -> -X global


# =====================================================================
# CONTROLE
# =====================================================================
def bbox(ob):
    """[(xmin,xmax), (ymin,ymax), (zmin,zmax)] en coordonnees monde, arrondi."""
    if isinstance(ob, str):
        ob = bpy.data.objects[ob]
    cs = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return [(round(min(c[i] for c in cs), 2), round(max(c[i] for c in cs), 2))
            for i in range(3)]


def check(expected, tol=0.05):
    """
    Controle metrologique. `expected` = {nom_objet: [(x0,x1),(y0,y1),(z0,z1)]}.
    Met None a la place d'un couple pour l'ignorer. Retourne True si tout passe.
    A LANCER SYSTEMATIQUEMENT : un booleen rate ne leve aucune exception.
    """
    ok = True
    print("%-38s %-34s %s" % ("PIECE", "ATTENDU", "MESURE"))
    for name, exp in expected.items():
        if name not in bpy.data.objects:
            print("  %-36s ABSENT DE LA SCENE" % name); ok = False; continue
        got = bbox(name)
        bad = [i for i in range(3) if exp[i] is not None and
               (abs(got[i][0] - exp[i][0]) > tol or abs(got[i][1] - exp[i][1]) > tol)]
        flag = "OK " if not bad else "ECART sur " + "".join("XYZ"[i] for i in bad)
        ok = ok and not bad
        print("  %-36s %-32s %s  %s" % (name[:36], exp, got, flag))
    print("=> " + ("CONTROLE OK" if ok else "CONTROLE EN ECHEC"))
    return ok


def check_dado_conflicts(dados, clearance=0.0):
    """
    Detecte les rainures qui se croisent dans une meme piece — defaut classique
    des plans multi-configurations (une rainure en mange une autre et la piece
    perd son appui).
      dados = [{"nom":..., "z0":..., "z1":..., "x0":..., "x1":...}, ...]
    Retourne la liste des paires en conflit.
    """
    conflicts = []
    for i in range(len(dados)):
        for j in range(i + 1, len(dados)):
            a, b = dados[i], dados[j]
            dz = min(a["z1"], b["z1"]) - max(a["z0"], b["z0"]) - clearance
            dx = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
            if dz > 0 and dx > 0:
                conflicts.append((a["nom"], b["nom"], round(dz, 2), round(dx, 2)))
                print("  CONFLIT %s / %s : recouvrement %.1f mm de hauteur sur %.1f mm"
                      % (a["nom"], b["nom"], dz, dx))
    if not conflicts:
        print("  aucune collision de rainure")
    return conflicts


# =====================================================================
# PRESENTATION
# =====================================================================
def studio(coll, target=(0.0, 0.0, 400.0), floor=None, lens=45.0):
    """Sol, trois lampes et une camera. `floor` = (x0,x1,y0,y1,z_top)."""
    if floor:
        x0, x1, y0, y1, zt = floor
        make_box("Sol", x0, x1, y0, y1, zt - 4.0, zt, coll,
                 mat("Sol_atelier", (0.62, 0.60, 0.57), 0.75))
    t = Vector(target)
    for name, loc, energy, size in (
            ("Key",  (-700.0, -900.0, 1600.0), 4.0e6, 1200.0),
            ("Fill", (1500.0,  900.0,  900.0), 1.2e6, 1500.0),
            ("Rim",  (200.0,  1600.0, 1400.0), 1.5e6, 1000.0)):
        ld = bpy.data.lights.new(name, type='AREA')
        ld.energy, ld.size = energy, size
        ob = bpy.data.objects.new(name, ld)
        ob.location = loc
        ob.rotation_euler = (t - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        coll.objects.link(ob)
    cd = bpy.data.cameras.new("Camera")
    cd.lens, cd.clip_start, cd.clip_end = lens, 10.0, 20000.0
    cam = bpy.data.objects.new("Camera", cd)
    coll.objects.link(cam)
    bpy.context.scene.camera = cam
    w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.58, 0.62, 1.0)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    return cam


def render_views(views, out_dir, res=(1500, 1150), samples=64):
    """
    views = {"nom": ((cam_x, cam_y, cam_z), (cible_x, cible_y, cible_z)), ...}
    PIEGE : to_track_quat('-Z', 'Y') — un 'Z' en second argument est degenere
    et sort une image basculee.
    """
    scn = bpy.context.scene
    engines = [i.identifier for i in
               bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
    scn.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    try:
        scn.eevee.taa_render_samples = samples
    except Exception:
        pass
    scn.render.resolution_x, scn.render.resolution_y = res
    cam = scn.camera
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for name, (loc, tgt) in views.items():
        cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scn.render.filepath = os.path.join(out_dir, name + ".png")
        bpy.ops.render.render(write_still=True)
        paths.append(scn.render.filepath)
        print("rendu:", scn.render.filepath)
    return paths


def plywood_material(name, thickness_axis='Y', maps=None, thickness=18.0,
                     plies=13, face_color=(0.88, 0.74, 0.52),
                     edge_color=(0.82, 0.67, 0.45), scale=0.0035,
                     texture_size_mm=None, grain_axis=None,
                     grain_offset=(0.0, 0.0, 0.0),
                     grain_range=(0.05, 0.35), grain_strength=(0.62, 1.05),
                     rough_range=(0.32, 0.58), normal_strength=0.45,
                     height_strength=0.0, height_distance=0.10,
                     ply_contrast=1.0, face_style='image',
                     figure_scale_mm=520.0, figure_strength=(0.91, 1.035),
                     figure_cross_ratio=0.42, figure_length_ratio=2.15,
                     figure_distortion=0.24,
                     photo_grain_strength=(0.965, 1.025),
                     face_tone_dark=None, face_tone_light=None,
                     edge_ply_dark=None, edge_ply_light=None,
                     edge_glue_color=None,
                     shadow_lift=0.0,
                     edge_style='soft', glue_width=0.055,
                     edge_phase_jitter=0.0,
                     edge_jitter_scale_mm=45.0,
                     edge_transition=(0.45, 0.65)):
    """
    Contreplaque realiste a partir d'un jeu de cartes PBR.

      maps = {"diffuse": Image, "normal": Image, "rough": Image}   (tous optionnels)

    Le veinage vient de la carte diffuse, ECLAIRCIE vers le bouleau par un
    Hue/Saturation/Value (value ~3, saturation ~0.45) : une texture de bois du
    commerce est brune et sombre, la multiplier par une couleur claire donne un
    aplat sans grain. On garde ainsi le veinage relatif tout en changeant
    l'essence. La carte de normales donne le relief, celle de rugosite les
    variations de brillance — sans elles le rendu fait carton.

    Les chants portent des strates de plis, melangees aux faces larges selon
    |normale . axe d'epaisseur|.
    """
    maps = maps or {}
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n.get("Principled BSDF")
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.4

    coord = n.new('ShaderNodeTexCoord')
    mapping = n.new('ShaderNodeMapping')
    idx = "XYZ".index(thickness_axis.upper())
    echelle = (1.0 / max(texture_size_mm, 0.001)
               if texture_size_mm is not None else scale)
    mapping.inputs['Scale'].default_value = (echelle,) * 3
    mapping.inputs['Location'].default_value = grain_offset
    # La carte source est orientee sur son axe horizontal. Une rotation autour
    # de l'axe d'epaisseur permet d'aligner ce fil sur l'axe de fabrication de
    # la piece, sans UV manuels et sans valeur liee a un produit particulier.
    if grain_axis is not None:
        ep = thickness_axis.upper()
        fil = grain_axis.upper()
        if fil == ep or fil not in "XYZ":
            raise ValueError("grain_axis doit etre un axe dans le plan du panneau")
        fil_defaut = {'X': 'Y', 'Y': 'X', 'Z': 'X'}[ep]
        if fil != fil_defaut:
            rotation = [0.0, 0.0, 0.0]
            rotation["XYZ".index(ep)] = math.pi / 2.0
            mapping.inputs['Rotation'].default_value = rotation
    l.new(coord.outputs['Object'], mapping.inputs['Vector'])

    def tex(image, non_color):
        t = n.new('ShaderNodeTexImage')
        t.image = image
        t.projection = 'BOX'
        t.projection_blend = 0.35
        if non_color:
            t.image.colorspace_settings.name = 'Non-Color'
        l.new(mapping.outputs['Vector'], t.inputs['Vector'])
        return t

    # --- couleur des faces
    # Le mode birch_figure est procedural et a grande echelle. Il evite le
    # defaut "velours raye" produit par une carte diffuse trop repetee : le
    # bouleau montre surtout de larges veines calmes, avec tres peu de detail
    # haute frequence. Le mode historique image reste le defaut pour ne pas
    # changer silencieusement les autres produits.
    if face_style == 'birch_figure':
        figmap = n.new('ShaderNodeMapping')
        axes = [
            1.0 / max(figure_scale_mm * figure_cross_ratio, 0.001)
        ] * 3
        if grain_axis is not None and grain_axis.upper() in "XYZ":
            axes["XYZ".index(grain_axis.upper())] = 1.0 / max(
                figure_scale_mm * figure_length_ratio, 0.001)
        axes[idx] = 1.0 / max(figure_scale_mm, 0.001)
        figmap.inputs['Scale'].default_value = axes
        figmap.inputs['Location'].default_value = grain_offset
        l.new(coord.outputs['Object'], figmap.inputs['Vector'])

        large = n.new('ShaderNodeTexNoise')
        large.noise_dimensions = '3D'
        large.inputs['Scale'].default_value = 1.0
        large.inputs['Detail'].default_value = 3.2
        large.inputs['Roughness'].default_value = 0.58
        large.inputs['Distortion'].default_value = figure_distortion
        l.new(figmap.outputs['Vector'], large.inputs['Vector'])
        plage = n.new('ShaderNodeMapRange')
        plage.clamp = True
        plage.inputs['From Min'].default_value = 0.24
        plage.inputs['From Max'].default_value = 0.76
        plage.inputs['To Min'].default_value = figure_strength[0]
        plage.inputs['To Max'].default_value = figure_strength[1]
        l.new(large.outputs['Fac'], plage.inputs['Value'])

        pores = n.new('ShaderNodeTexNoise')
        pores.noise_dimensions = '3D'
        pores.inputs['Scale'].default_value = 8.0
        pores.inputs['Detail'].default_value = 2.0
        pores.inputs['Roughness'].default_value = 0.45
        l.new(figmap.outputs['Vector'], pores.inputs['Vector'])
        pores_rng = n.new('ShaderNodeMapRange')
        pores_rng.clamp = True
        pores_rng.inputs['From Min'].default_value = 0.22
        pores_rng.inputs['From Max'].default_value = 0.78
        pores_rng.inputs['To Min'].default_value = 0.985
        pores_rng.inputs['To Max'].default_value = 1.012
        l.new(pores.outputs['Fac'], pores_rng.inputs['Value'])
        relief = n.new('ShaderNodeMath')
        relief.operation = 'MULTIPLY'
        l.new(plage.outputs['Result'], relief.inputs[0])
        l.new(pores_rng.outputs['Result'], relief.inputs[1])
        face_mod = relief.outputs[0]
        tone_min = figure_strength[0] * 0.985
        tone_max = figure_strength[1] * 1.012

        # Une trace tres faible de la carte photographique redonne les longues
        # fibres propres au bois. Sa taille physique est volontairement grande
        # et son amplitude etroite : elle ne doit jamais redevenir une serie
        # de rayures regulieres.
        if maps.get("diffuse") is not None:
            photo = tex(maps["diffuse"], False)
            photo_bw = n.new('ShaderNodeRGBToBW')
            l.new(photo.outputs['Color'], photo_bw.inputs['Color'])
            photo_rng = n.new('ShaderNodeMapRange')
            photo_rng.clamp = True
            photo_rng.inputs['From Min'].default_value = grain_range[0]
            photo_rng.inputs['From Max'].default_value = grain_range[1]
            photo_rng.inputs['To Min'].default_value = photo_grain_strength[0]
            photo_rng.inputs['To Max'].default_value = photo_grain_strength[1]
            l.new(photo_bw.outputs['Val'], photo_rng.inputs['Value'])
            combine = n.new('ShaderNodeMath')
            combine.operation = 'MULTIPLY'
            l.new(face_mod, combine.inputs[0])
            l.new(photo_rng.outputs['Result'], combine.inputs[1])
            face_mod = combine.outputs[0]
            tone_min *= photo_grain_strength[0]
            tone_max *= photo_grain_strength[1]

        if face_tone_dark is not None and face_tone_light is not None:
            # Une palette conserve la chaleur du bois dans les veines sombres.
            # Multiplier la base par un scalaire gris rendait les ombres taupe
            # et obligeait l'exposition a blanchir les grandes faces.
            tonalite = n.new('ShaderNodeMapRange')
            tonalite.clamp = True
            tonalite.inputs['From Min'].default_value = tone_min
            tonalite.inputs['From Max'].default_value = tone_max
            l.new(face_mod, tonalite.inputs['Value'])
            grade = n.new('ShaderNodeMixRGB')
            grade.inputs['Color1'].default_value = (*face_tone_dark, 1.0)
            grade.inputs['Color2'].default_value = (*face_tone_light, 1.0)
            l.new(tonalite.outputs['Result'], grade.inputs['Fac'])
            face_out = grade.outputs['Color']
        else:
            grade = n.new('ShaderNodeMixRGB')
            grade.blend_type = 'MULTIPLY'
            grade.inputs['Fac'].default_value = 1.0
            grade.inputs['Color1'].default_value = (*face_color, 1.0)
            l.new(face_mod, grade.inputs['Color2'])
            face_out = grade.outputs['Color']
    elif maps.get("diffuse") is not None:
        # La carte diffuse ne sert qu'a MODULER la clarte de l'essence choisie.
        # Deux pieges evites ici :
        #  - un Hue/Sat/Value suivi d'un MULTIPLY rassombrit toujours (multiplier
        #    par une couleur < 1), on retombe sur du brun ;
        #  - une amplitude trop faible (0,9-1,1) ecrase le veinage en aplat.
        # grain_range doit couvrir la luminance REELLE de la carte (bois type :
        # 0,05-0,35), et l'amplitude doit etre large pour que le veinage se voie.
        d = tex(maps["diffuse"], False)
        bw = n.new('ShaderNodeRGBToBW')
        l.new(d.outputs['Color'], bw.inputs['Color'])
        rng = n.new('ShaderNodeMapRange')
        rng.clamp = True
        rng.inputs['From Min'].default_value = grain_range[0]
        rng.inputs['From Max'].default_value = grain_range[1]
        rng.inputs['To Min'].default_value = grain_strength[0]
        rng.inputs['To Max'].default_value = grain_strength[1]
        l.new(bw.outputs['Val'], rng.inputs['Value'])
        grade = n.new('ShaderNodeMixRGB')
        grade.blend_type = 'MULTIPLY'
        grade.inputs['Fac'].default_value = 1.0
        grade.inputs['Color1'].default_value = (*face_color, 1.0)
        l.new(rng.outputs['Result'], grade.inputs['Color2'])
        face_out = grade.outputs['Color']
    else:
        rgb = n.new('ShaderNodeRGB')
        rgb.outputs[0].default_value = (*face_color, 1.0)
        face_out = rgb.outputs[0]

    # --- relief
    if maps.get("normal") is not None and normal_strength > 0.0:
        nrm = tex(maps["normal"], True)
        nmap = n.new('ShaderNodeNormalMap')
        nmap.inputs['Strength'].default_value = normal_strength
        l.new(nrm.outputs['Color'], nmap.inputs['Color'])
        l.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])

    # --- rugosite variable : sans elle, la surface est uniformement mate
    if maps.get("rough") is not None:
        rg = tex(maps["rough"], True)
        rr = n.new('ShaderNodeMapRange')
        rr.clamp = True
        rr.inputs['To Min'].default_value = rough_range[0]
        rr.inputs['To Max'].default_value = rough_range[1]
        l.new(rg.outputs['Color'], rr.inputs['Value'])
        l.new(rr.outputs['Result'], bsdf.inputs['Roughness'])
        if height_strength > 0.0:
            # Une carte de hauteur scalaire supporte la projection BOX. Une
            # normal map tangentielle, elle, exige des UV et ne peut pas etre
            # projetee sur trois axes sans reorienter chaque normale.
            bump = n.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value = height_strength
            bump.inputs['Distance'].default_value = height_distance
            l.new(rg.outputs['Color'], bump.inputs['Height'])
            l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        bsdf.inputs['Roughness'].default_value = sum(rough_range) / 2.0

    # --- strates du chant
    sep = n.new('ShaderNodeSeparateXYZ')
    l.new(coord.outputs['Object'], sep.inputs['Vector'])
    sc = n.new('ShaderNodeMath')
    sc.operation = 'MULTIPLY'
    sc.inputs[1].default_value = plies / max(thickness, 0.001)
    l.new(sep.outputs[idx], sc.inputs[0])
    sc_sortie = sc.outputs[0]
    if edge_phase_jitter > 0.0:
        # Les plis reels ne sont pas des bandes mathematiques parfaites.
        # Un bruit a grande echelle decale tres legerement leur phase sans
        # changer le nombre nominal de couches ni leur epaisseur moyenne.
        jitter_map = n.new('ShaderNodeMapping')
        jitter_scale = 1.0 / max(edge_jitter_scale_mm, 0.001)
        jitter_map.inputs['Scale'].default_value = (jitter_scale,) * 3
        jitter_map.inputs['Location'].default_value = grain_offset
        l.new(coord.outputs['Object'], jitter_map.inputs['Vector'])
        jitter_tex = n.new('ShaderNodeTexNoise')
        jitter_tex.noise_dimensions = '3D'
        jitter_tex.inputs['Scale'].default_value = 1.0
        jitter_tex.inputs['Detail'].default_value = 2.2
        jitter_tex.inputs['Roughness'].default_value = 0.55
        l.new(jitter_map.outputs['Vector'], jitter_tex.inputs['Vector'])
        jitter_rng = n.new('ShaderNodeMapRange')
        jitter_rng.clamp = True
        jitter_rng.inputs['To Min'].default_value = -edge_phase_jitter
        jitter_rng.inputs['To Max'].default_value = edge_phase_jitter
        l.new(jitter_tex.outputs['Fac'], jitter_rng.inputs['Value'])
        sc_jitter = n.new('ShaderNodeMath')
        sc_jitter.operation = 'ADD'
        l.new(sc.outputs[0], sc_jitter.inputs[0])
        l.new(jitter_rng.outputs['Result'], sc_jitter.inputs[1])
        sc_sortie = sc_jitter.outputs[0]
    fr = n.new('ShaderNodeMath')
    fr.operation = 'FRACT'
    l.new(sc_sortie, fr.inputs[0])
    # ply_contrast : amplitude des strates autour de edge_color. A 1.0 les plis
    # sont justes en macro mais se fondent en gris uni sur un packshot — 13
    # plis dans 18 mm ne font que 2 a 3 pixels chacun a cette distance. Monter
    # a 1.6-2.0 les fait tenir jusqu'a la taille d'une fiche produit, ce que
    # font aussi les photos de catalogue.
    k = max(0.0, ply_contrast)
    if edge_ply_dark is not None and edge_ply_light is not None:
        centre_plis = [
            (edge_ply_dark[i] + edge_ply_light[i]) * 0.5
            for i in range(3)
        ]
        bas = [
            max(0.0, min(1.0, centre_plis[i] +
                         (edge_ply_dark[i] - centre_plis[i]) * k))
            for i in range(3)
        ]
        haut = [
            max(0.0, min(1.0, centre_plis[i] +
                         (edge_ply_light[i] - centre_plis[i]) * k))
            for i in range(3)
        ]
    else:
        bas = [max(0.0, c * (1.0 - 0.28 * k)) for c in edge_color]
        haut = [min(1.0, c * (1.0 + 0.18 * k)) for c in edge_color]
    if edge_style == 'layered':
        # Une couleur par pli, avec une ligne de colle mince a la jonction.
        # Contrairement a une rampe sinusoidale, les couches restent lisibles
        # sur les arrondis et dans une macro de catalogue.
        entier = n.new('ShaderNodeMath')
        entier.operation = 'FLOOR'
        l.new(sc_sortie, entier.inputs[0])
        alterne = n.new('ShaderNodeMath')
        alterne.operation = 'MODULO'
        alterne.inputs[1].default_value = 2.0
        l.new(entier.outputs[0], alterne.inputs[0])
        plis = n.new('ShaderNodeMixRGB')
        plis.inputs['Color1'].default_value = (*bas, 1.0)
        plis.inputs['Color2'].default_value = (*haut, 1.0)
        l.new(alterne.outputs[0], plis.inputs['Fac'])

        oppose = n.new('ShaderNodeMath')
        oppose.operation = 'SUBTRACT'
        oppose.inputs[0].default_value = 1.0
        l.new(fr.outputs[0], oppose.inputs[1])
        distance_joint = n.new('ShaderNodeMath')
        distance_joint.operation = 'MINIMUM'
        l.new(fr.outputs[0], distance_joint.inputs[0])
        l.new(oppose.outputs[0], distance_joint.inputs[1])
        colle = n.new('ShaderNodeMapRange')
        colle.clamp = True
        colle.interpolation_type = 'SMOOTHERSTEP'
        colle.inputs['From Min'].default_value = 0.0
        colle.inputs['From Max'].default_value = max(glue_width, 0.0001)
        colle.inputs['To Min'].default_value = 1.0
        colle.inputs['To Max'].default_value = 0.0
        l.new(distance_joint.outputs[0], colle.inputs['Value'])
        chant = n.new('ShaderNodeMixRGB')
        if edge_glue_color is not None:
            colle_couleur = list(edge_glue_color)
            if edge_ply_dark is not None and edge_ply_light is not None:
                colle_couleur = [
                    max(0.0, min(1.0, centre_plis[i] +
                                 (colle_couleur[i] - centre_plis[i]) * k))
                    for i in range(3)
                ]
        else:
            colle_couleur = tuple(
                max(0.0, c * 0.58) for c in edge_color)
        chant.inputs['Color2'].default_value = (*colle_couleur, 1.0)
        l.new(plis.outputs['Color'], chant.inputs['Color1'])
        l.new(colle.outputs['Result'], chant.inputs['Fac'])
        edge_out = chant.outputs['Color']
    else:
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.interpolation = 'B_SPLINE'
        ramp.color_ramp.elements[0].position = 0.28
        ramp.color_ramp.elements[0].color = (*bas, 1.0)
        ramp.color_ramp.elements[1].position = 0.60
        ramp.color_ramp.elements[1].color = (*haut, 1.0)
        l.new(fr.outputs[0], ramp.inputs['Fac'])
        edge_out = ramp.outputs['Color']

    # --- masque face / chant
    geo = n.new('ShaderNodeNewGeometry')
    nsep = n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Normal'], nsep.inputs['Vector'])
    absn = n.new('ShaderNodeMath')
    absn.operation = 'ABSOLUTE'
    l.new(nsep.outputs[idx], absn.inputs[0])
    step = n.new('ShaderNodeValToRGB')
    step.color_ramp.elements[0].position = edge_transition[0]
    step.color_ramp.elements[1].position = edge_transition[1]
    l.new(absn.outputs[0], step.inputs['Fac'])

    mix = n.new('ShaderNodeMixRGB')
    l.new(step.outputs['Color'], mix.inputs['Fac'])
    l.new(edge_out, mix.inputs['Color1'])
    l.new(face_out, mix.inputs['Color2'])
    l.new(mix.outputs['Color'], bsdf.inputs['Base Color'])
    emission = bsdf.inputs.get("Emission Color")
    emission_force = bsdf.inputs.get("Emission Strength")
    if shadow_lift > 0.0 and emission is not None and emission_force is not None:
        l.new(mix.outputs['Color'], emission)
        emission_force.default_value = shadow_lift
    return mat


def solid_wood_material(name, grain_axis='Y',
                        base_color=(0.64, 0.45, 0.27),
                        grain_color=None, pore_color=None,
                        grain_color_mix=0.28, pore_color_mix=0.08,
                        shadow_lift=0.0,
                        grain_scale_mm=420.0, grain_strength=(0.90, 1.06),
                        grain_mask_range=(0.22, 0.78),
                        grain_cross_ratio=0.28, grain_length_ratio=2.4,
                        grain_distortion=0.0,
                        roughness=0.44, pore_strength=0.055,
                        pore_scale=13.0, pore_mask_range=(0.20, 0.80),
                        pore_color_strength=(0.96, 1.02),
                        pore_roughness_variation=0.0,
                        specular_level=0.38,
                        grain_offset=(0.0, 0.0, 0.0)):
    """Bois massif procedural discret, adapte aux tourillons et traverses.

    Le motif 3D suit l'axe du fil et ne demande pas d'UV. Les pores restent
    assez faibles pour ne pas transformer une macro produit en bois brut.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    bsdf = n.get("Principled BSDF")
    bsdf.inputs['Roughness'].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = specular_level

    coord = n.new('ShaderNodeTexCoord')
    mapping = n.new('ShaderNodeMapping')
    axes = [
        1.0 / max(grain_scale_mm * grain_cross_ratio, 0.001)
    ] * 3
    axes["XYZ".index(grain_axis)] = 1.0 / max(
        grain_scale_mm * grain_length_ratio, 0.001)
    mapping.inputs['Scale'].default_value = axes
    mapping.inputs['Location'].default_value = grain_offset
    l.new(coord.outputs['Object'], mapping.inputs['Vector'])

    figure = n.new('ShaderNodeTexNoise')
    figure.noise_dimensions = '3D'
    figure.inputs['Scale'].default_value = 1.0
    figure.inputs['Detail'].default_value = 3.0
    figure.inputs['Roughness'].default_value = 0.55
    figure.inputs['Distortion'].default_value = grain_distortion
    l.new(mapping.outputs['Vector'], figure.inputs['Vector'])
    grade = n.new('ShaderNodeMapRange')
    grade.clamp = True
    grade.inputs['From Min'].default_value = 0.22
    grade.inputs['From Max'].default_value = 0.78
    grade.inputs['To Min'].default_value = grain_strength[0]
    grade.inputs['To Max'].default_value = grain_strength[1]
    l.new(figure.outputs['Fac'], grade.inputs['Value'])
    if grain_color is not None:
        grain_masque = n.new('ShaderNodeMapRange')
        grain_masque.clamp = True
        grain_masque.interpolation_type = 'SMOOTHERSTEP'
        grain_masque.inputs['From Min'].default_value = grain_mask_range[0]
        grain_masque.inputs['From Max'].default_value = grain_mask_range[1]
        grain_masque.inputs['To Min'].default_value = 0.0
        grain_masque.inputs['To Max'].default_value = 1.0
        l.new(figure.outputs['Fac'], grain_masque.inputs['Value'])
        grain_fac = n.new('ShaderNodeMath')
        grain_fac.operation = 'MULTIPLY'
        grain_fac.inputs[1].default_value = grain_color_mix
        l.new(grain_masque.outputs['Result'], grain_fac.inputs[0])
        couleur = n.new('ShaderNodeMixRGB')
        couleur.inputs['Color1'].default_value = (*base_color, 1.0)
        couleur.inputs['Color2'].default_value = (*grain_color, 1.0)
        l.new(grain_fac.outputs[0], couleur.inputs['Fac'])
    else:
        couleur = n.new('ShaderNodeMixRGB')
        couleur.blend_type = 'MULTIPLY'
        couleur.inputs['Fac'].default_value = 1.0
        couleur.inputs['Color1'].default_value = (*base_color, 1.0)
        l.new(grade.outputs['Result'], couleur.inputs['Color2'])

    pores = n.new('ShaderNodeTexNoise')
    pores.noise_dimensions = '3D'
    pores.inputs['Scale'].default_value = pore_scale
    pores.inputs['Detail'].default_value = 2.0
    pores.inputs['Roughness'].default_value = 0.48
    l.new(mapping.outputs['Vector'], pores.inputs['Vector'])
    pores_masque = n.new('ShaderNodeMapRange')
    pores_masque.clamp = True
    pores_masque.interpolation_type = 'SMOOTHERSTEP'
    pores_masque.inputs['From Min'].default_value = pore_mask_range[0]
    pores_masque.inputs['From Max'].default_value = pore_mask_range[1]
    pores_masque.inputs['To Min'].default_value = 0.0
    pores_masque.inputs['To Max'].default_value = 1.0
    l.new(pores.outputs['Fac'], pores_masque.inputs['Value'])
    pores_couleur = n.new('ShaderNodeMapRange')
    pores_couleur.clamp = True
    pores_couleur.inputs['From Min'].default_value = 0.20
    pores_couleur.inputs['From Max'].default_value = 0.80
    pores_couleur.inputs['To Min'].default_value = pore_color_strength[0]
    pores_couleur.inputs['To Max'].default_value = pore_color_strength[1]
    l.new(pores.outputs['Fac'], pores_couleur.inputs['Value'])
    couleur_finale = n.new('ShaderNodeMixRGB')
    if pore_color is not None:
        pore_fac = n.new('ShaderNodeMath')
        pore_fac.operation = 'MULTIPLY'
        pore_fac.inputs[1].default_value = pore_color_mix
        l.new(pores_masque.outputs['Result'], pore_fac.inputs[0])
        l.new(couleur.outputs['Color'], couleur_finale.inputs['Color1'])
        couleur_finale.inputs['Color2'].default_value = (*pore_color, 1.0)
        l.new(pore_fac.outputs[0], couleur_finale.inputs['Fac'])
    else:
        couleur_finale.blend_type = 'MULTIPLY'
        couleur_finale.inputs['Fac'].default_value = 1.0
        l.new(couleur.outputs['Color'], couleur_finale.inputs['Color1'])
        l.new(pores_couleur.outputs['Result'], couleur_finale.inputs['Color2'])
    l.new(couleur_finale.outputs['Color'], bsdf.inputs['Base Color'])
    emission = bsdf.inputs.get("Emission Color")
    emission_force = bsdf.inputs.get("Emission Strength")
    if shadow_lift > 0.0 and emission is not None and emission_force is not None:
        l.new(couleur_finale.outputs['Color'], emission)
        emission_force.default_value = shadow_lift

    if pore_roughness_variation != 0.0:
        rough_pores = n.new('ShaderNodeMath')
        rough_pores.operation = 'MULTIPLY'
        rough_pores.inputs[1].default_value = pore_roughness_variation
        l.new(pores_masque.outputs['Result'], rough_pores.inputs[0])
        rough_finale = n.new('ShaderNodeMath')
        rough_finale.operation = 'ADD'
        rough_finale.use_clamp = True
        rough_finale.inputs[0].default_value = roughness
        l.new(rough_pores.outputs[0], rough_finale.inputs[1])
        l.new(rough_finale.outputs[0], bsdf.inputs['Roughness'])

    bump = n.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = pore_strength
    bump.inputs['Distance'].default_value = 0.12
    l.new(pores_masque.outputs['Result'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    return mat


def studio_photo(bg_color=(0.968, 0.957, 0.933), floor_z=0.0, size=8000.0,
                 samples=128, use_gpu=True):
    """
    Studio packshot : ombre de contact reelle via shadow catcher, fond uni
    compose dans le compositeur. L'eclairage vient de l'HDRI, donc le fond
    reste propre quel que soit l'angle de camera — un cyclorama modelise, lui,
    ne fonctionne que pour une seule direction de vue.
    """
    scn = bpy.context.scene
    try:
        scn.render.engine = 'CYCLES'
        scn.cycles.device = 'GPU' if use_gpu else 'CPU'
        scn.cycles.samples = samples
        scn.cycles.use_denoising = True
        prefs = bpy.context.preferences.addons.get("cycles")
        if prefs and use_gpu:
            cp = prefs.preferences
            if cp.compute_device_type == 'NONE':
                cp.compute_device_type = 'OPTIX'
            for d in cp.get_devices_for_type(cp.compute_device_type):
                d.use = 'CPU' not in d.name.upper()
    except Exception as exc:
        print("Cycles indisponible :", exc)

    # sol capteur d'ombres
    old = bpy.data.objects.get("Sol_ombre")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    bm = bmesh.new()
    bm_box(bm, -size / 2, size / 2, -size / 2, size / 2, floor_z - 2.0, floor_z)
    catcher = bm_to_object(bm, "Sol_ombre", bpy.context.scene.collection)
    catcher.is_shadow_catcher = True

    scn.render.film_transparent = True
    scn.view_settings.view_transform = 'AgX' if 'AgX' in [
        i.name for i in scn.view_settings.bl_rna.properties['view_transform'].enum_items
    ] else scn.view_settings.view_transform

    # PAS de compositeur : en Blender 5.x, un node group assigne a
    # scene.compositing_node_group ne recoit pas l'image rendue sur son socket
    # d'entree comme on pourrait le croire — le rendu ressort en aplat de la
    # couleur de fond, sans erreur. On rend donc en alpha et on pose le fond
    # apres coup avec flatten_on_color() / composite_over(), ce qui est de
    # toute facon necessaire pour composer sur un decor.
    scn.render.use_compositing = False

    return catcher


def minimal_set(coll, counter_x=590.0, counter_top=900.0, counter_depth=650.0,
                wall_x=None, floor_z=0.0, span=4000.0,
                counter_color=(0.80, 0.74, 0.62), top_color=(0.86, 0.84, 0.80),
                wall_color=(0.90, 0.88, 0.84), floor_color=(0.72, 0.62, 0.48)):
    """
    Decor 3D minimal : sol, plan de travail, mur. Uniquement ce qui TOUCHE le
    produit — le reste sera peint par le modele d'image.

    Pourquoi : si le comptoir est genere par l'IA autour d'un produit deja
    rendu, ses lignes de fuite ne coincident jamais avec celles du produit, et
    l'ombre ne tombe sur rien. En 3D, la perspective est exacte par
    construction, l'ombre du produit se pose vraiment sur le sol et le
    comptoir, et tout partage le meme eclairage.

    counter_x : face avant du meuble, cote comptoir du produit.
    """
    mats = {}
    for key, color, rough in (("Set_sol", floor_color, 0.55),
                              ("Set_meuble", counter_color, 0.50),
                              ("Set_plan", top_color, 0.35),
                              ("Set_mur", wall_color, 0.85)):
        mats[key] = mat(key, color, rough)

    made = []
    made.append(make_box("Set_sol", -span, span, -span, span,
                         floor_z - 20.0, floor_z, coll, mats["Set_sol"]))
    # caisson + plan de travail deborda,t
    made.append(make_box("Set_meuble", counter_x, counter_x + counter_depth,
                         -span / 2, span / 2, floor_z + 90.0, counter_top - 40.0,
                         coll, mats["Set_meuble"]))
    made.append(make_box("Set_plan_travail", counter_x - 25.0, counter_x + counter_depth,
                         -span / 2, span / 2, counter_top - 40.0, counter_top,
                         coll, mats["Set_plan"]))
    if wall_x is None:
        wall_x = counter_x + counter_depth
    made.append(make_box("Set_mur", wall_x, wall_x + 60.0, -span / 2, span / 2,
                         floor_z, floor_z + 2800.0, coll, mats["Set_mur"]))
    print("minimal_set :", [o.name for o in made])
    return made


def world_hdri(strength=1.0, rotation_z=0.0, image_name=None):
    """
    Regle le monde sur un HDRI deja charge dans le fichier.
    Le telechargement se fait par le MCP :
        mcp__blender__download_polyhaven_asset(asset_id="brown_photostudio_02",
                                               asset_type="hdris", resolution="4k")
    qui importe l'image ET la pose en environnement. Cette fonction sert ensuite
    a doser l'intensite et l'orientation.
    """
    w = bpy.context.scene.world
    w.use_nodes = True
    nt = w.node_tree
    env = next((n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT'), None)
    if env is None:
        img = bpy.data.images.get(image_name) if image_name else next(
            (i for i in bpy.data.images if i.name.lower().endswith(('.hdr', '.exr'))), None)
        if img is None:
            print("world_hdri : aucun HDRI charge, rien a faire"); return None
        env = nt.nodes.new('ShaderNodeTexEnvironment')
        env.image = img
        bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None)
        nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'), None)
    if bg:
        bg.inputs[1].default_value = strength
    if rotation_z:
        mapping = next((n for n in nt.nodes if n.type == 'MAPPING'), None)
        if mapping is None:
            mapping = nt.nodes.new('ShaderNodeMapping')
            coord = nt.nodes.new('ShaderNodeTexCoord')
            nt.links.new(coord.outputs['Generated'], mapping.inputs['Vector'])
            nt.links.new(mapping.outputs['Vector'], env.inputs['Vector'])
        mapping.inputs['Rotation'].default_value[2] = math.radians(rotation_z)
    return env


def _aim(cam, loc, target):
    """Oriente une camera. Gere le cas degenere de la vue plongeante."""
    d = Vector(target) - Vector(loc)
    if abs(d.normalized().z) > 0.999:                 # vue de dessus / dessous
        cam.rotation_euler = (0.0, 0.0, 0.0) if d.z < 0 else (math.pi, 0.0, 0.0)
    else:
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.location = loc


# Angles standard, alignes sur les shot_id de physical-product-studio.
# (dx, dy, dz) en fraction de la distance ; lens en mm.
SHOTS_REFERENCE = {
    "front-view":          ((-1.00,  0.00, 0.00), 135.0),
    "rear-view":           (( 1.00,  0.00, 0.00), 135.0),
    "left-view":           (( 0.00, -1.00, 0.00), 135.0),
    "right-view":          (( 0.00,  1.00, 0.00), 135.0),
    "top-view":            (( 0.00,  0.00, 1.00), 135.0),
    # Les trois-quarts doivent etre franchement ECARTES. A 6 deg d'ecart, deux
    # vues se ressemblent trop pour justifier deux images, et comme chacune est
    # generee independamment, ce sont les variations du modele (veinage,
    # lumiere) qui dominent : on obtient "la meme photo, mais pas tout a fait".
    # Repartition retenue, azimut mesure depuis le cote comptoir (+X) :
    #   front 180 | avant-gauche -135 | gauche -90 | arriere-droit +45
    #   arriere 0 | avant-droit  +135 | droite +90 | dessus
    "front-three-quarter": ((-0.75, -0.75, 0.45),  50.0),   # avant-gauche
    "rear-three-quarter":  (( 0.75,  0.75, 0.45),  50.0),   # arriere-droit
    "master-product":      ((-0.72,  0.72, 0.38),  50.0),   # avant-droit, hero
}


def bounds_of(objects=None, exclude=()):
    """Centre et rayon englobant des objets mesh visibles. -> (centre, rayon)"""
    # Les capteurs d'ombre et les sols font plusieurs metres : les inclure
    # ferait reculer la camera jusqu'a rendre le produit invisible.
    obs = objects or [o for o in bpy.data.objects
                      if o.type == 'MESH' and o.name not in exclude
                      and not o.hide_render
                      and not getattr(o, "is_shadow_catcher", False)
                      and not o.name.startswith("Sol")]
    lo = [1e12] * 3; hi = [-1e12] * 3
    for o in obs:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            for i in range(3):
                lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
    center = tuple((lo[i] + hi[i]) / 2.0 for i in range(3))
    radius = max(math.dist(center, lo), math.dist(center, hi))
    return center, radius


def frame_distance(radius, lens, fill=0.9, sensor=36.0):
    """Distance camera pour qu'une sphere de `radius` occupe `fill` du cadre."""
    return (2.0 * radius / fill) * (lens / sensor)


# Angles pour un produit DANS un decor 3D : positions absolues en mm, adaptees
# a un set ou le comptoir est du cote +X. La camera reste a hauteur d'adulte ou
# d'enfant, jamais au ras du sol, pour rester credible en photo d'interieur.
#   nom : (position camera, point vise, focale)
SHOTS_SET = {
    "situation-01-trois-quarts-gauche": ((-2100.0, -1750.0, 1150.0), (350.0, 220.0, 480.0), 50.0),
    # toutes les cameras restent du cote piece (X negatif) : le comptoir est un
    # bloc continu cote +X, s'y placer revient a filmer le plan de travail.
    "situation-02-trois-quarts-droit":  ((-1900.0,  1750.0, 1200.0), (330.0, 230.0, 500.0), 50.0),
    "situation-03-face-entree":         ((-2600.0,  -300.0, 1000.0), (300.0, 230.0, 470.0), 55.0),
    "situation-04-plan-large":          ((-2900.0, -2500.0, 1500.0), (500.0, 230.0, 600.0), 35.0),
    "situation-05-rapproche-marches":   ((-1250.0, -1150.0,  760.0), (250.0, 230.0, 330.0), 65.0),
}


def aim_camera(cam, loc, target, lens=None):
    """Place et oriente une camera. Gere le cas degenere de la vue plongeante."""
    if lens:
        cam.data.lens = lens
    _aim(cam, loc, target)
    return cam


def render_references(out_dir, center=None, distance=None, shots=None, size=1024,
                      transparent=True, samples=64, hide=(), fill=0.9, engine='auto'):
    """
    Rend le jeu de vues de reference destine a un modele d'image (gpt-image-1
    en mode edit accepte plusieurs images d'entree). Plusieurs angles du MEME
    modele 3D reduisent fortement l'hallucination de geometrie.

    - fond transparent par defaut : le produit est isole, le modele compose la
      scene lui-meme sans etre influence par un decor de rendu ;
    - focale longue sur les vues droites : pas de distorsion a auditer ;
    - `hide` : noms d'objets a masquer (sol, marquages de fabrication...).
    """
    scn = bpy.context.scene
    # engine='auto' : ne jamais ecraser un Cycles deja configure par
    # studio_photo(). Sinon on retombe en EEVEE sans s'en apercevoir — le rendu
    # prend 0,1 s au lieu de plusieurs secondes, seul indice du probleme.
    if engine and engine != 'auto':
        scn.render.engine = engine
    elif scn.render.engine != 'CYCLES':
        engines = [i.identifier for i in
                   bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]
        scn.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in engines else 'BLENDER_EEVEE'
    if scn.render.engine != 'CYCLES':
        try:
            scn.eevee.taa_render_samples = samples
        except Exception:
            pass
    scn.render.resolution_x = scn.render.resolution_y = size
    was_transparent = scn.render.film_transparent
    scn.render.film_transparent = transparent
    hidden = []
    for n in hide:
        ob = bpy.data.objects.get(n)
        if ob and not ob.hide_render:
            ob.hide_render = True; hidden.append(ob)
    # cadrage automatique : le produit occupe la meme part du cadre a chaque
    # focale, et n'est jamais rogne. Une reference mal cadree gaspille des
    # pixels que le modele d'image utilisera pour halluciner.
    auto_center, radius = bounds_of(exclude=set(hide))
    center = center or auto_center
    cam = scn.camera
    os.makedirs(out_dir, exist_ok=True)
    paths = {}
    for shot, (vec, lens) in (shots or SHOTS_REFERENCE).items():
        cam.data.lens = lens
        d = distance or frame_distance(radius, lens, fill)
        _aim(cam, tuple(center[i] + vec[i] * d for i in range(3)), center)
        scn.render.filepath = os.path.join(out_dir, shot + ".png")
        bpy.ops.render.render(write_still=True)
        paths[shot] = scn.render.filepath
        print("  %-22s %s" % (shot, scn.render.filepath))
    for ob in hidden:
        ob.hide_render = False
    scn.render.film_transparent = was_transparent
    return paths


def composite_over(background_path, product_path, out_path,
                   scale=1.0, offset=(0, 0), shadow=0.0, shadow_offset=(0, 0),
                   tint=(1.0, 1.0, 1.0), exposure=1.0):
    """
    LE vrai masque : recolle le produit rendu par Blender sur un decor, en
    utilisant son canal alpha. Les pixels du produit viennent de Blender, donc
    la geometrie et la matiere sont exactes par construction — contrairement au
    parametre `mask` de l'API, qui laisse le modele tout repeindre (mesure :
    0 % de pixels preserves).

      scale / offset : mise a l'echelle et position du produit dans le decor,
                       offset en pixels depuis le coin haut-gauche.
      shadow         : opacite d'une ombre portee simple (0 = aucune).

    N'utilise aucun moteur de rendu : fonctionne meme si le rendu est casse.
    """
    import numpy as np

    bg = bpy.data.images.load(background_path, check_existing=False)
    fg = bpy.data.images.load(product_path, check_existing=False)
    bw, bh = bg.size
    fw, fh = fg.size
    b = np.empty(bw * bh * 4, dtype=np.float32); bg.pixels.foreach_get(b)
    f = np.empty(fw * fh * 4, dtype=np.float32); fg.pixels.foreach_get(f)
    b = b.reshape(bh, bw, 4)
    f = f.reshape(fh, fw, 4)

    # echantillonnage nearest du produit dans le repere du decor
    tw, th = max(1, int(fw * scale)), max(1, int(fh * scale))
    ys = (np.arange(th) * (fh / th)).astype(np.int32).clip(0, fh - 1)
    xs = (np.arange(tw) * (fw / tw)).astype(np.int32).clip(0, fw - 1)
    sprite = f[ys][:, xs]

    ox, oy = int(offset[0]), int(offset[1])
    oy = bh - th - oy                                  # offset donne depuis le HAUT
    x0, y0 = max(0, ox), max(0, oy)
    x1, y1 = min(bw, ox + tw), min(bh, oy + th)
    if x1 <= x0 or y1 <= y0:
        print("composite_over : le produit tombe hors du cadre"); return None
    sub = sprite[y0 - oy:y1 - oy, x0 - ox:x1 - ox].copy()
    # accord colorimetrique : un rendu neutre colle mal dans une scene chaude.
    # tint / exposure rapprochent le produit de la lumiere du decor.
    if tint != (1.0, 1.0, 1.0) or exposure != 1.0:
        sub[:, :, :3] = np.clip(
            sub[:, :, :3] * np.array(tint, dtype=np.float32) * exposure, 0.0, 1.0)
    a = sub[:, :, 3:4]

    out = b.copy()
    if shadow > 0.0:
        sx, sy = int(shadow_offset[0]), int(shadow_offset[1])
        sx0, sy0 = max(0, x0 + sx), max(0, y0 - sy)
        sx1, sy1 = min(bw, x1 + sx), min(bh, y1 - sy)
        if sx1 > sx0 and sy1 > sy0:
            sa = a[:sy1 - sy0, :sx1 - sx0] * shadow
            out[sy0:sy1, sx0:sx1, :3] *= (1.0 - sa)
    out[y0:y1, x0:x1, :3] = sub[:, :, :3] * a + out[y0:y1, x0:x1, :3] * (1.0 - a)
    out[y0:y1, x0:x1, 3:4] = np.maximum(out[y0:y1, x0:x1, 3:4], a)

    res = bpy.data.images.new("composite", bw, bh, alpha=True)
    res.pixels.foreach_set(out.reshape(-1))
    res.filepath_raw = out_path
    res.file_format = 'PNG'
    res.save()
    bpy.data.images.remove(bg); bpy.data.images.remove(fg); bpy.data.images.remove(res)
    print("composite:", out_path)
    return out_path


def place_on_canvas(product_path, out_path, size=1024, target_height=0.55,
                    anchor=(0.5, 0.92)):
    """
    Pose le rendu du produit dans un canevas transparent, a une position et une
    taille CHOISIES. C'est la base de l'outpainting : le modele d'image remplit
    la zone transparente autour, et comme on connait exactement ou se trouve le
    produit, la recomposition finale est alignee au pixel — sans avoir a
    retrouver ou le modele a decide de le placer.

      target_height : hauteur du produit en fraction du canevas.
      anchor        : (x, y) du POINT BAS du produit, en fraction du canevas,
                      y mesure depuis le haut. (0.5, 0.92) = centre, pose bas.

    Retourne (chemin, placement) ou placement sert ensuite a composite_over().
    """
    import numpy as np
    box = alpha_bbox(product_path)
    if box is None:
        print("place_on_canvas : aucun sujet dans", product_path); return None, None
    img = bpy.data.images.load(product_path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(a)
    src = a.reshape(h, w, 4)
    bpy.data.images.remove(img)

    scale = (target_height * size) / box["h"]
    tw, th = max(1, int(w * scale)), max(1, int(h * scale))
    ys = (np.arange(th) * (h / th)).astype(np.int32).clip(0, h - 1)
    xs = (np.arange(tw) * (w / tw)).astype(np.int32).clip(0, w - 1)
    sprite = src[ys][:, xs]

    # position voulue du sujet dans le canevas
    subj_x = int(anchor[0] * size - box["w"] * scale / 2.0)
    subj_y = int(anchor[1] * size - box["h"] * scale)          # depuis le haut
    ox = subj_x - int(box["x0"] * scale)
    oy = subj_y - int(box["y0"] * scale)

    canvas = np.zeros((size, size, 4), dtype=np.float32)
    cy = size - th - oy                                        # repere bas-gauche
    x0, y0 = max(0, ox), max(0, cy)
    x1, y1 = min(size, ox + tw), min(size, cy + th)
    if x1 > x0 and y1 > y0:
        canvas[y0:y1, x0:x1] = sprite[y0 - cy:y1 - cy, x0 - ox:x1 - ox]

    res = bpy.data.images.new("canvas", size, size, alpha=True)
    res.pixels.foreach_set(canvas.reshape(-1))
    res.filepath_raw = out_path
    res.file_format = 'PNG'
    res.save()
    bpy.data.images.remove(res)
    placement = dict(scale=scale, offset=(ox, oy), size=size)
    print("place_on_canvas:", out_path, placement)
    return out_path, placement


def flatten_on_color(image_path, color=(0.968, 0.957, 0.933), out_path=None):
    """Pose un fond uni sous un rendu a canal alpha. Remplace le compositeur."""
    import numpy as np
    img = bpy.data.images.load(image_path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    al = a[:, :, 3:4]
    out = a.copy()
    out[:, :, :3] = a[:, :, :3] * al + np.array(color, dtype=np.float32) * (1.0 - al)
    out[:, :, 3] = 1.0
    dst = out_path or image_path
    res = bpy.data.images.new("flat", w, h, alpha=True)
    res.pixels.foreach_set(out.reshape(-1))
    res.filepath_raw = dst
    res.file_format = 'PNG'
    res.save()
    bpy.data.images.remove(img); bpy.data.images.remove(res)
    return dst


def alpha_bbox(image_path, threshold=0.5):
    """Boite englobante du sujet (alpha > seuil), en pixels depuis le coin haut-gauche."""
    import numpy as np
    img = bpy.data.images.load(image_path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32); img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[:, :, 3]
    ys, xs = np.where(a > threshold)
    bpy.data.images.remove(img)
    if len(xs) == 0:
        return None
    # repere image : y=0 en haut
    return dict(x0=int(xs.min()), x1=int(xs.max()),
                y0=int(h - 1 - ys.max()), y1=int(h - 1 - ys.min()),
                w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1))


def save_blend(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=path)
    print("sauvegarde:", path, os.path.getsize(path), "octets")
    return path
