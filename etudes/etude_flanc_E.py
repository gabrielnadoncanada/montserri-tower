# -*- coding: utf-8 -*-
"""
Variante E — la synthese recommandee.

  escalier conserve      : 3 planches, 3 configurations, montee max 165 mm
  construction de D      : appuis COURTS aux deux bouts, aucune rainure traversante
  allegement de C        : fentes etroites, toutes hors plage de piegeage

Deux familles d'ouverture :
  - poignee basse 280 mm de large  -> au-dessus de 230 mm, la tete passe
  - deux fentes hautes de 60 mm    -> sous 89 mm, le tronc ne passe pas
Aucune n'est dans la plage 89-230 mm.
"""
import sys, bpy, bmesh
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

TH, HEIGHT = 18.0, 900.0
DEPTH, TOP_X = 475.0, 185.0
DADO_D, DADO_H = 6.0, TH + 0.4
HOLE_D, CBORE_D, CBORE_DP = 6.5, 12.0, 2.0
Y_ETUDE, DX = -1200.0, 2500.0
RHO = 680e-9
APPUI_L = 60.0

# planche : (x0, x1, [hauteurs de dessus])  -- le niveau 315 est partage
PLANCHES = {'P05': (40.0, 190.0, [165.0]),
            'P04': (130.0, 305.0, [265.0, 315.0]),
            'P03': (200.0, 460.0, [315.0, 390.0, 465.0])}
RAILS = [(174.0, [730.0, 760.0]), (454.0, [820.0, 860.0]),
         (79.0, [55.0, 95.0]),    (444.0, [55.0, 95.0])]
# (x0, x1, z0, z1, rayon)
OUVERTURES = [(120.0, 400.0,  52.0, 108.0, 28.0),      # poignee basse, 280 mm
              (240.0, 300.0, 500.0, 845.0, 30.0),      # fente haute, 60 mm
              (360.0, 420.0, 500.0, 845.0, 30.0)]      # fente haute, 60 mm

etude = bpy.data.collections["Etude_flancs"]
for o in list(etude.objects):
    if o.name.startswith("E_"):
        bpy.data.objects.remove(o, do_unlink=True)

mat = bpy.data.objects["P01_Panneau_gauche"].data.materials[0]
y_out, y_in = Y_ETUDE, Y_ETUDE + TH
profil = [((DX, 0.0), 25.0), ((DX + DEPTH, 0.0), 20.0),
          ((DX + DEPTH, HEIGHT), 20.0), ((DX + TOP_X, HEIGHT), 30.0)]
ob = K.make_prism("E_synthese_recommandee", K.fillet_polygon(profil),
                  y_out, y_in, etude, mat, axis='Y')

cut = K.Cutter()
appuis = trous = 0
for x0, x1, tops in PLANCHES.values():
    for top in tops:
        for a in (x0, x1 - APPUI_L):
            cut.dado(y_in, DADO_D, DX + a, DX + a + APPUI_L,
                     top - DADO_H, top, normal='Y')
            cut.hole((DX + a + APPUI_L / 2.0, y_out + 9.0, top - 9.0), 'Y',
                     HOLE_D, 60.0, cbore=1, cbore_dia=CBORE_D,
                     cbore_depth=CBORE_DP, from_face=y_out)
            appuis += 1; trous += 1
for bx, bzs in RAILS:
    for bz in bzs:
        cut.hole((DX + bx, y_out + 9.0, bz), 'Y', HOLE_D, 60.0, cbore=1,
                 cbore_dia=CBORE_D, cbore_depth=CBORE_DP, from_face=y_out)
        trous += 1

for x0, x1, z0, z1, r in OUVERTURES:
    r = min(r, (x1 - x0) / 2.0, (z1 - z0) / 2.0)
    cut.box(DX + x0 + r, DX + x1 - r, y_out - 5, y_in + 5, z0, z1)
    cut.box(DX + x0, DX + x1, y_out - 5, y_in + 5, z0 + r, z1 - r)
    for cx in (x0 + r, x1 - r):
        for cz in (z0 + r, z1 - r):
            cut.cyl((DX + cx, (y_out + y_in) / 2.0, cz), 'Y', r, TH + 10.0, 24)
cut.apply(ob, "CUT_E")
K.add_bevel(ob)

bm = bmesh.new(); bm.from_mesh(ob.data)
v = abs(bm.calc_volume(signed=True)); bm.free()
m = v * RHO
print("flanc E  : %.2f kg   (V0.1 4.94 kg, soit %+.0f %%)" % (m, 100 * (m / 4.94 - 1)))
print("usinage  : %d appuis courts de %.0f mm, %d percages, 0 rainure traversante"
      % (appuis, APPUI_L, trous))
for x0, x1, z0, z1, r in OUVERTURES:
    w = x1 - x0
    print("ouverture %3.0f x %3.0f mm  ->  %s"
          % (w, z1 - z0, "hors piegeage (> 230)" if w > 230 else
             "hors piegeage (< 89)" if w < 89 else "DANS LA PLAGE 89-230 !"))

# bois du produit : 2 flancs + les 7 autres pieces (P04 conserve)
autres = 15.2 - 2 * 4.94
print("\nbois du produit : %.1f kg  (V0.1 : 15.2 kg)" % (2 * m + autres))
