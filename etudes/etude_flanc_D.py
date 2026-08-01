# -*- coding: utf-8 -*-
"""
Variante D, corrigee : appuis courts aux DEUX BOUTS de chaque planche, contre
les chants du panneau — la disposition de la tour de reference.

Meilleur cas trouve : 2 planches seulement (marche basse fixe + plateau de
310 mm sur 3 positions). C'est ce qui libere la plus grande bande verticale.
Le flanc est construit avec le plus grand ajour que la geometrie autorise.
"""
import sys, bpy, bmesh
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

TH, HEIGHT = 18.0, 900.0
DEPTH, TOP_X = 475.0, 185.0
DADO_D, DADO_H = 6.0, TH + 0.4
HOLE_D, CBORE_D, CBORE_DP = 6.5, 12.0, 2.0
Y_ETUDE, DX = -1200.0, 1900.0
RHO = 680e-9
APPUI_L = 60.0

# planche : (x0, x1, [hauteurs de dessus])
PLANCHES = {'P05': (40.0, 175.0, [165.0]),
            'P03': (150.0, 460.0, [315.0, 390.0, 465.0])}
RAILS = [(174.0, [730.0, 760.0]), (454.0, [820.0, 860.0]),
         (79.0, [55.0, 95.0]),    (444.0, [55.0, 95.0])]
AJOUR = (235.0, 380.0, 45.0, 860.0, 55.0)      # x0 x1 z0 z1 rayon

etude = bpy.data.collections["Etude_flancs"]
for o in list(etude.objects):
    if o.name.startswith("D_"):
        bpy.data.objects.remove(o, do_unlink=True)

mat = bpy.data.objects["P01_Panneau_gauche"].data.materials[0]
y_out, y_in = Y_ETUDE, Y_ETUDE + TH
profil = [((DX, 0.0), 25.0), ((DX + DEPTH, 0.0), 20.0),
          ((DX + DEPTH, HEIGHT), 20.0), ((DX + TOP_X, HEIGHT), 30.0)]
ob = K.make_prism("D_appuis_aux_bouts", K.fillet_polygon(profil),
                  y_out, y_in, etude, mat, axis='Y')

cut = K.Cutter()
n_app = n_tr = 0
for x0, x1, tops in PLANCHES.values():
    for top in tops:
        for a in (x0, x1 - APPUI_L):
            cut.dado(y_in, DADO_D, DX + a, DX + a + APPUI_L,
                     top - DADO_H, top, normal='Y')
            n_app += 1
            cut.hole((DX + a + APPUI_L / 2.0, y_out + 9.0, top - 9.0), 'Y',
                     HOLE_D, 60.0, cbore=1, cbore_dia=CBORE_D,
                     cbore_depth=CBORE_DP, from_face=y_out)
            n_tr += 1
for bx, bzs in RAILS:
    for bz in bzs:
        cut.hole((DX + bx, y_out + 9.0, bz), 'Y', HOLE_D, 60.0, cbore=1,
                 cbore_dia=CBORE_D, cbore_depth=CBORE_DP, from_face=y_out)
        n_tr += 1

x0, x1, z0, z1, r = AJOUR
cut.box(DX + x0 + r, DX + x1 - r, y_out - 5, y_in + 5, z0, z1)
cut.box(DX + x0, DX + x1, y_out - 5, y_in + 5, z0 + r, z1 - r)
for cx in (x0 + r, x1 - r):
    for cz in (z0 + r, z1 - r):
        cut.cyl((DX + cx, (y_out + y_in) / 2.0, cz), 'Y', r, TH + 10.0, 24)
cut.apply(ob, "CUT_D")
K.add_bevel(ob)

bm = bmesh.new(); bm.from_mesh(ob.data)
v = abs(bm.calc_volume(signed=True)); bm.free()
print("flanc D : %.2f kg  (V0.1 = 4.94 kg, soit %.0f %%)"
      % (v * RHO, 100.0 * (v * RHO / 4.94 - 1)))
print("ajour   : %.0f x %.0f mm  ->  largeur sous les 230 mm reglementaires"
      % (x1 - x0, z1 - z0))
print("usinage : %d appuis courts, %d percages" % (n_app, n_tr))
