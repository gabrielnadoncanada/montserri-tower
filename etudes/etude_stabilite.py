# -*- coding: utf-8 -*-
"""
Qu'est-ce qui rend cette tour dangereuse ?

Sur une tour d'apprentissage le risque grave n'est pas la chute par-dessus la
barriere : c'est le RENVERSEMENT de l'ensemble. On calcule donc le centre de
gravite reel des pieces (volume et centroide mesures sur les maillages), on y
ajoute un enfant, et on cherche l'effort horizontal qui fait basculer.

A lancer dans Blender, la V0.3 montee.
"""
import bpy, bmesh, math
from mathutils import Vector

RHO = 680e-9                       # kg/mm3, contreplaque bouleau
DEPTH, W_TOT, HEIGHT = 400.0, 400.0, 880.0
PLATEAUX = {'A': 440.0, 'B': 380.0, 'C': 320.0}
# le plateau haut sert au plus petit enfant
ENFANTS = {'A': (800.0, 11.0), 'B': (900.0, 14.0), 'C': (1000.0, 17.0)}
K_CDG = 0.58                       # centre de gravite d'un enfant debout
G = 9.81

masse, moment = 0.0, Vector((0.0, 0.0, 0.0))
for o in bpy.data.objects:
    if not o.name.startswith("V03_") or o.type != 'MESH':
        continue
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    v = abs(bm.calc_volume(signed=True))
    c = Vector((0.0, 0.0, 0.0))
    for vert in bm.verts:
        c += vert.co
    c /= len(bm.verts)             # approximation : centroide des sommets
    bm.free()
    m = v * RHO
    masse += m
    moment += c * m
cdg = moment / masse

print("=== la tour seule ===")
print("masse %.2f kg   centre de gravite (%.0f, %.0f, %.0f)"
      % (masse, cdg.x, cdg.y, cdg.z))
print("empattement : %.0f mm en profondeur, %.0f mm en largeur\n"
      % (DEPTH, W_TOT))


def bascule(cfg, patin_av, patin_ar):
    """Angle et effort de renversement, tour + enfant debout sur le plateau."""
    taille, poids = ENFANTS[cfg]
    z_enf = PLATEAUX[cfg] + K_CDG * taille
    x_enf = 330.0                                   # milieu du plateau
    mt = masse + poids
    gx = (cdg.x * masse + x_enf * poids) / mt
    gz = (cdg.z * masse + z_enf * poids) / mt
    res = {}
    for sens, bord in (("avant", -patin_av), ("arriere", DEPTH + patin_ar)):
        d = abs(gx - bord)
        res[sens] = (math.degrees(math.atan(d / gz)),   # angle a franchir
                     mt * G * d / z_enf)                # poussee sur l'enfant
    return mt, gz, res


print("=== renversement, sans patin ===")
print("cfg   masse   CdG z    avant : angle / poussee    arriere : angle / poussee")
for cfg in ("A", "B", "C"):
    mt, gz, r = bascule(cfg, 0.0, 0.0)
    print("  %s   %5.1f kg  %5.0f    %5.1f deg / %5.0f N       %5.1f deg / %5.0f N"
          % (cfg, mt, gz, r['avant'][0], r['avant'][1],
             r['arriere'][0], r['arriere'][1]))

print("\n=== effet d'un patin qui deborde (la solution du concurrent) ===")
print("debord   cfg A arriere        cfg C arriere")
for p in (0.0, 30.0, 50.0, 70.0, 90.0):
    _, _, ra = bascule('A', p, p)
    _, _, rc = bascule('C', p, p)
    print("  %2.0f mm   %5.1f deg / %5.0f N    %5.1f deg / %5.0f N"
          % (p, ra['arriere'][0], ra['arriere'][1],
             rc['arriere'][0], rc['arriere'][1]))

print("\n=== reference : la tour concurrente ===")
print("base 387 x 400 mm pour 902 de haut ; la notre : %.0f x %.0f pour %.0f"
      % (DEPTH, W_TOT, HEIGHT))
print("notre empattement est deja %.0f %% plus profond."
      % (100.0 * (DEPTH / 387.0 - 1.0)))
