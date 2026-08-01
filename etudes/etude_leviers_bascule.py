# -*- coding: utf-8 -*-
"""
Comment reduire le basculement arriere ? Tous les leviers, chiffres.

L'effort qui renverse vaut  F = M g d / z_enfant   avec
  d = distance horizontale du centre de gravite combine a l'arete arriere
  z = hauteur du point ou on pousse (l'enfant)
Il n'y a donc que trois manieres d'agir : eloigner l'arete (d), alourdir (M),
ou faire descendre l'enfant (z). Rien d'autre.

PIEGE corrige ici : la position de l'enfant etait codee en dur a x = 330, cote
heritee du flanc de 475 mm. Sur 400 de profondeur l'enfant se tient au milieu
du plateau, soit 272 — ce qui change le resultat de 30 %.
"""
import bpy, bmesh, math
from mathutils import Vector

RHO = 680e-9
DEPTH, HEIGHT = 460.0, 880.0
PLATEAU_X = (205.0, 460.0)
PLATEAUX = {'A': 440.0, 'B': 380.0, 'C': 320.0}
ENFANTS = {'A': (800.0, 11.0), 'B': (900.0, 14.0), 'C': (1000.0, 17.0)}
K_CDG, G = 0.58, 9.81

masse, moment = 0.0, Vector((0.0, 0.0, 0.0))
for o in bpy.data.objects:
    if not o.name.startswith("V03_") or o.type != 'MESH':
        continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    v = abs(bm.calc_volume(signed=True))
    c = Vector((0.0, 0.0, 0.0))
    for vert in bm.verts:
        c += vert.co
    c /= len(bm.verts)
    bm.free()
    m = v * RHO
    masse += m
    moment += c * m
cdg = moment / masse
X_ENF = (PLATEAU_X[0] + PLATEAU_X[1]) / 2.0

print("tour : %.2f kg, CdG a x = %.0f, z = %.0f" % (masse, cdg.x, cdg.z))
print("l'enfant se tient au milieu du plateau : x = %.0f\n" % X_ENF)


def bascule(cfg, patin=0.0, lest=(0.0, 0.0, 0.0), plateau=None, prof=DEPTH):
    """lest = (masse kg, x, z). Renvoie (angle, force)."""
    taille, poids = ENFANTS[cfg]
    z_plat = plateau if plateau is not None else PLATEAUX[cfg]
    z_enf = z_plat + K_CDG * taille
    ml, xl, zl = lest
    mt = masse + poids + ml
    gx = (cdg.x * masse + X_ENF * poids + xl * ml) / mt
    gz = (cdg.z * masse + z_enf * poids + zl * ml) / mt
    d = (prof + patin) - gx
    return math.degrees(math.atan(d / gz)), mt * G * d / z_enf


print("=== etat actuel (calcul corrige) ===\n")
print("cfg   angle    force")
for c in ("A", "B", "C"):
    a, f = bascule(c)
    print("  %s   %5.1f deg  %4.0f N" % (c, a, f))
base = bascule('A')[1]

print("\n=== LEVIER 1 : patin qui deborde a l'arriere ===\n")
for p in (30.0, 50.0, 70.0, 90.0, 120.0):
    a, f = bascule('A', patin=p)
    print("  %3.0f mm : %5.1f deg  %4.0f N   %+4.0f %%"
          % (p, a, f, 100 * (f / base - 1)))

print("\n=== LEVIER 2 : lester le pied avant ===\n")
for m in (1.0, 2.0, 3.0, 5.0):
    a, f = bascule('A', lest=(m, 40.0, 40.0))
    print("  %.0f kg a l'avant : %5.1f deg  %4.0f N   %+4.0f %%"
          % (m, a, f, 100 * (f / base - 1)))

print("\n=== LEVIER 3 : rendre de la profondeur au flanc ===\n")
for p in (400.0, 425.0, 450.0, 475.0):
    a, f = bascule('A', prof=p)
    print("  flanc de %3.0f : %5.1f deg  %4.0f N   %+4.0f %%   %s"
          % (p, a, f, 100 * (f / base - 1),
             "3 tours/feuille" if p <= 406 else "2 tours/feuille"))

print("\n=== LEVIER 4 : abaisser le plateau haut ===\n")
for z in (440.0, 400.0, 360.0, 320.0):
    a, f = bascule('A', plateau=z)
    print("  plateau a %3.0f : %5.1f deg  %4.0f N   %+4.0f %%"
          % (z, a, f, 100 * (f / base - 1)))

print("\n=== combinaisons ===\n")
for nom, kw in (("patin 70 seul", dict(patin=70.0)),
                ("lest 2 kg seul", dict(lest=(2.0, 40.0, 40.0))),
                ("patin 70 + lest 2 kg", dict(patin=70.0, lest=(2.0, 40.0, 40.0))),
                ("flanc 475 seul", dict(prof=475.0)),
                ("patin 50 + lest 2 kg", dict(patin=50.0, lest=(2.0, 40.0, 40.0)))):
    a, f = bascule('A', **kw)
    print("  %-24s %5.1f deg  %4.0f N   %+4.0f %%"
          % (nom, a, f, 100 * (f / base - 1)))
