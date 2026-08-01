# -*- coding: utf-8 -*-
"""
Flanc V0.3 — la proposition retenue.

  profondeur 475 mm (plateau ramene a 260)
  5 rainures traversantes, une par planche et par position, chacune s'arretant
  au fond de sa planche : aucune planche ne se retrouve au milieu d'une rainure
  2 configurations, changement sans demontage (on tire la planche par l'avant)
  1 boulon par planche et par cote -> 13 percages au lieu de 26
  3 ouvertures, toutes hors de la plage de piegeage 89-230 mm

  niveaux      165  245  290  335  455        (ecarts 80 / 45 / 45 / 120)
  GRANDE       165 / 290 / 455   montees 165 / 125 / 165
  PETITE       165 / 245 / 335   montees 165 /  80 /  90
"""
import sys, bpy, bmesh
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

TH, HEIGHT = 18.0, 900.0
DEPTH, TOP_X = 475.0, 185.0
DADO_D, DADO_H = 6.0, TH + 0.4
HOLE_D, CBORE_D, CBORE_DP = 6.5, 12.0, 2.0
Y_ETUDE, DX = -1200.0, 700.0
RHO = 680e-9

# planche : (x0, x1 = fond de rainure, x du boulon, [hauteurs de dessus])
PLANCHES = [('P05 marche basse',  40.0, 190.0, 115.0, [165.0]),
            ('P04 marche haute', 130.0, 305.0, 215.0, [245.0, 290.0]),
            ('P03 plateau',      200.0, 460.0, 330.0, [335.0, 455.0])]
RAILS = [('P06 barre securite', 174.0, [730.0, 760.0]),
         ('P07 traverse sup',   454.0, [820.0, 860.0]),
         ('P08 traverse inf',    79.0, [55.0, 95.0]),
         ('P09 traverse inf',   444.0, [55.0, 95.0])]
OUVERTURES = [(120.0, 400.0,  52.0, 108.0, 28.0),      # poignee basse 280 mm
              (240.0, 300.0, 500.0, 845.0, 30.0),      # fente 60 mm
              (360.0, 420.0, 500.0, 845.0, 30.0)]      # fente 60 mm

# ------------------------------------------------------------ controles avant
niveaux = sorted(t for _, _, _, _, tops in PLANCHES for t in tops)
ec = [niveaux[i + 1] - niveaux[i] for i in range(len(niveaux) - 1)]
print("niveaux  %s" % "  ".join("%.0f" % t for t in niveaux))
print("ecarts   %s   -> mini %.0f mm (il faut >= %.1f)"
      % ("  ".join("%.0f" % e for e in ec), min(ec), DADO_H + 20.0))
assert min(ec) >= DADO_H + 20.0, "conflit de rainures"
assert len(set(niveaux)) == len(niveaux), "deux planches partagent un niveau"

# une rainure ne doit servir qu'a UNE planche : verifie par les fonds distincts
fonds = {}
for nom, x0, x1, bx, tops in PLANCHES:
    for t in tops:
        assert t not in fonds, "niveau %.0f partage" % t
        fonds[t] = x1
print("chaque niveau a un fond unique : %s"
      % ", ".join("%.0f->X%.0f" % (t, fonds[t]) for t in niveaux))

# ------------------------------------------------------------ construction
etude = bpy.data.collections["Etude_flancs"]
for o in list(etude.objects):
    if not o.name.startswith("A_"):
        bpy.data.objects.remove(o, do_unlink=True)

mat = bpy.data.objects["P01_Panneau_gauche"].data.materials[0]
y_out, y_in = Y_ETUDE, Y_ETUDE + TH
profil = [((DX, 0.0), 25.0), ((DX + DEPTH, 0.0), 20.0),
          ((DX + DEPTH, HEIGHT), 20.0), ((DX + TOP_X, HEIGHT), 30.0)]
ob = K.make_prism("F_V0-3_retenu", K.fillet_polygon(profil),
                  y_out, y_in, etude, mat, axis='Y')

cut = K.Cutter()
n_rain = n_trou = 0
for nom, x0, x1, bx, tops in PLANCHES:
    for top in tops:
        cut.dado(y_in, DADO_D, DX - 20.0, DX + x1, top - DADO_H, top, normal='Y')
        cut.hole((DX + bx, y_out + 9.0, top - 9.0), 'Y', HOLE_D, 60.0, cbore=1,
                 cbore_dia=CBORE_D, cbore_depth=CBORE_DP, from_face=y_out)
        n_rain += 1; n_trou += 1
for nom, bx, bzs in RAILS:
    for bz in bzs:
        cut.hole((DX + bx, y_out + 9.0, bz), 'Y', HOLE_D, 60.0, cbore=1,
                 cbore_dia=CBORE_D, cbore_depth=CBORE_DP, from_face=y_out)
        n_trou += 1
for x0, x1, z0, z1, r in OUVERTURES:
    r = min(r, (x1 - x0) / 2.0, (z1 - z0) / 2.0)
    cut.box(DX + x0 + r, DX + x1 - r, y_out - 5, y_in + 5, z0, z1)
    cut.box(DX + x0, DX + x1, y_out - 5, y_in + 5, z0 + r, z1 - r)
    for cx in (x0 + r, x1 - r):
        for cz in (z0 + r, z1 - r):
            cut.cyl((DX + cx, (y_out + y_in) / 2.0, cz), 'Y', r, TH + 10.0, 24)
cut.apply(ob, "CUT_F")
K.add_bevel(ob)

bm = bmesh.new(); bm.from_mesh(ob.data)
m = abs(bm.calc_volume(signed=True)) * RHO; bm.free()
print("\nflanc V0.3 : %.2f kg   (V0.1 : 4.94 kg, soit %+.0f %%)" % (m, 100 * (m / 4.94 - 1)))
print("usinage    : %d rainures, %d percages (V0.1 : 9 et 26)" % (n_rain, n_trou))
print("bois du produit : %.1f kg  (V0.1 : 15.2 kg)" % (2 * m + 15.2 - 2 * 4.94))
