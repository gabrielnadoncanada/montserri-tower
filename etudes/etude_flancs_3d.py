# -*- coding: utf-8 -*-
"""
Ajoute dans la scene trois flancs cote a cote, pour comparaison a l'oeil :

    A  V0.1 actuel              560 mm, 9 rainures, 26 percages
    B  V0.2 fenetre basse       475 mm, 5 rainures, 14 percages, ajour bas
    C  V0.2 fentes hautes       475 mm, 5 rainures, 14 percages, 2 fentes

Tout part dans la collection "Etude_flancs", a l'ecart de la tour (Y = -1200),
donc rien de la tour d'origine n'est touche. Supprimer la collection annule.
"""
import sys, bpy, math
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

TH, HEIGHT = 18.0, 900.0
DADO_D, DADO_H = 6.0, TH + 0.4
HOLE_D, CBORE_D, CBORE_DP = 6.5, 12.0, 2.0
Y_ETUDE = -1200.0                     # a l'ecart de la tour
RHO = 680e-9

# --------------------------------------------------------------- V0.2
DEPTH2, TOP_X = 475.0, 185.0
# (code, x1 de la rainure, x du boulon, [hauteurs de dessus])
NIVEAUX_V02 = [('P05', 190.0, 115.0, [165.0]),
               ('P04', 305.0, 215.0, [265.0, 315.0]),
               ('P03', 460.0, 330.0, [315.0, 390.0, 465.0])]
RAILS_V02 = [(174.0, [730.0, 760.0]),   # P06 barre de securite
             (454.0, [820.0, 860.0]),   # P07 traverse sup. comptoir
             (79.0,  [55.0,  95.0]),    # P08 traverse inf. entree
             (444.0, [55.0,  95.0])]    # P09 traverse inf. comptoir

AJOUR_BAS   = (230.0, 410.0,  50.0, 215.0, 30.0)      # x0 x1 z0 z1 rayon
FENTES      = [(237.5, 297.5, 500.0, 855.0, 30.0),
               (342.5, 402.5, 500.0, 855.0, 30.0)]


def rounded_slot(cut, x0, x1, z0, z1, r, y0, y1):
    """Rectangle a coins arrondis traversant, ajoute au Cutter."""
    r = min(r, (x1 - x0) / 2.0, (z1 - z0) / 2.0)
    cut.box(x0 + r, x1 - r, y0, y1, z0, z1)
    cut.box(x0, x1, y0, y1, z0 + r, z1 - r)
    yc, d = (y0 + y1) / 2.0, (y1 - y0)
    for cx in (x0 + r, x1 - r):
        for cz in (z0 + r, z1 - r):
            cut.cyl((cx, yc, cz), 'Y', r, d, 24)


def flanc_v02(nom, dx, ajours, coll, material):
    """Flanc V0.2 gauche : face exterieure en Y=Y_ETUDE, interieure +18."""
    y_out, y_in = Y_ETUDE, Y_ETUDE + TH
    profil = [((dx,          0.0),    25.0),
              ((dx + DEPTH2, 0.0),    20.0),
              ((dx + DEPTH2, HEIGHT), 20.0),
              ((dx + TOP_X,  HEIGHT), 30.0)]
    ob = K.make_prism(nom, K.fillet_polygon(profil), y_out, y_in,
                      coll, material, axis='Y')

    cut = K.Cutter()
    for code, x1, bx, tops in NIVEAUX_V02:
        for top in tops:
            # rainure debouchante cote entree, creusee depuis la face interieure
            cut.dado(y_in, DADO_D, dx - 20.0, dx + x1, top - DADO_H, top, normal='Y')
            # 1 seul boulon par piece et par cote
            cut.hole((dx + bx, y_out + 9.0, top - 9.0), 'Y', HOLE_D, 60.0,
                     cbore=1, cbore_dia=CBORE_D, cbore_depth=CBORE_DP,
                     from_face=y_out)
    for bx, bzs in RAILS_V02:
        for bz in bzs:
            cut.hole((dx + bx, y_out + 9.0, bz), 'Y', HOLE_D, 60.0,
                     cbore=1, cbore_dia=CBORE_D, cbore_depth=CBORE_DP,
                     from_face=y_out)
    for x0, x1, z0, z1, r in ajours:
        rounded_slot(cut, dx + x0, dx + x1, z0, z1, r, y_out - 5.0, y_in + 5.0)
    cut.apply(ob, "CUT_" + nom)
    K.add_bevel(ob)
    return ob


# --------------------------------------------------------------- montage
for c in list(bpy.data.collections):
    if c.name == "Etude_flancs":
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
etude = K.collection("Etude_flancs")

mat = bpy.data.objects["P01_Panneau_gauche"].data.materials[0]

# A : copie exacte du flanc V0.1 actuel
src = bpy.data.objects["P01_Panneau_gauche"]
a = src.copy(); a.data = src.data.copy(); a.name = "A_V0-1_actuel"
etude.objects.link(a)
a.location = (0.0, Y_ETUDE - src.matrix_world.translation.y, 0.0)

# B et C : les deux V0.2
b = flanc_v02("B_V0-2_fenetre_basse", 700.0, [AJOUR_BAS], etude, mat)
c = flanc_v02("C_V0-2_fentes_hautes", 1300.0, FENTES, etude, mat)

# --------------------------------------------------------------- controle
import bmesh


def masse(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    v = abs(bm.calc_volume(signed=True)); bm.free()
    return v * RHO, v


print("%-24s %-9s %-12s %-9s %s" % ("flanc", "prof.", "volume", "masse", "vs V0.1"))
m_ref = masse(a)[0]
for ob in (a, b, c):
    m, v = masse(ob)
    print("%-24s %-9.0f %-12.0f %-9.2f %+.2f kg  (%+.0f %%)"
          % (ob.name, ob.dimensions.x, v / 1000.0, m, m - m_ref,
             100.0 * (m / m_ref - 1.0)))
print("\nsur le produit (2 flancs) : B %+.2f kg, C %+.2f kg"
      % (2 * (masse(b)[0] - m_ref), 2 * (masse(c)[0] - m_ref)))
