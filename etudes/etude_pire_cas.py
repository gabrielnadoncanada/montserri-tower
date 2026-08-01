# -*- coding: utf-8 -*-
"""
Basculement : le pire scenario, pas le scenario moyen.

Jusqu'ici l'enfant etait pose au MILIEU du plateau. C'est faux : la tour est
contre un comptoir, l'enfant fait face au plan de travail, donc il est au
fond. Et il peut faire pire que se tenir debout.

Position du centre de gravite en X selon la posture. Le plateau va de 205 a
460, mais le dossier P07 commence a 430 : les pieds ne vont pas au-dela.
Un pied d'enfant fait ~150 mm, la cheville est au tiers arriere du pied.
"""
import bpy, bmesh, math
from mathutils import Vector

RHO = 680e-9
DEPTH, HEIGHT = 460.0, 880.0
P07_X0 = 430.0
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
print("tour : %.2f kg, CdG (%.0f, %.0f)\n" % (masse, cdg.x, cdg.z))


def force(cfg, x_enf, dz=0.0, m_sup=0.0, x_sup=0.0, z_sup=0.0, pousse=0.0):
    taille, poids = ENFANTS[cfg]
    z_enf = PLATEAUX[cfg] + K_CDG * taille + dz
    mt = masse + poids + m_sup
    gx = (cdg.x * masse + x_enf * poids + x_sup * m_sup) / mt
    gz = (cdg.z * masse + z_enf * poids + z_sup * m_sup) / mt
    d = DEPTH - gx
    # une poussee horizontale ajoutee au niveau z_enf s'ajoute au moment
    return (mt * G * d - pousse * z_enf) / z_enf, math.degrees(math.atan(d / gz))


PIED = 150.0
SCEN = [
    ("milieu du plateau (ce que je calculais)", (205.0 + 460.0) / 2.0, 0.0),
    ("au fond, face au comptoir", P07_X0 - PIED + PIED / 3.0, 0.0),
    ("au fond, dos au comptoir", P07_X0 - PIED / 3.0, 0.0),
    ("sur la pointe des pieds contre le dossier", P07_X0 - 30.0, 20.0),
]

print("=== ou se tient l'enfant, config A ===\n")
print("posture                                      x du CdG   force   angle")
ref = None
for nom, x, dz in SCEN:
    f, a = force('A', x, dz)
    if ref is None:
        ref = f
    print("  %-42s %5.0f    %4.0f N  %5.1f deg%s"
          % (nom, x, f, a, "" if f >= ref else "   %+.0f %%" % (100 * (f / ref - 1))))

print("\n=== le pire cas sur les trois configurations ===\n")
x_pire = P07_X0 - PIED / 3.0
print("enfant au fond, dos au comptoir (x = %.0f)\n" % x_pire)
print("cfg   masse enfant   force   angle")
for c in ("A", "B", "C"):
    f, a = force(c, x_pire)
    print("  %s      %2.0f kg       %4.0f N  %5.1f deg" % (c, ENFANTS[c][1], f, a))

print("\n=== usages detournes ===\n")
print("posture                                       force   angle")
for nom, kw in (
        ("l'enfant s'assoit sur le dossier P07",
         dict(x_enf=439.0, dz=380.0)),
        ("il se tient au fond et tire le comptoir (30 N)",
         dict(x_enf=x_pire, pousse=30.0)),
        ("un adulte de 15 kg s'appuie au fond du plateau",
         dict(x_enf=x_pire, m_sup=15.0, x_sup=439.0, z_sup=1000.0))):
    f, a = force('A', **kw)
    print("  %-44s %4.0f N  %5.1f deg" % (nom, f, a))

print("\n=== ce que le pire cas exige comme empattement ===\n")
for cible in (40.0, 50.0, 60.0):
    # F = M g d / z  ->  d = F z / (M g)
    taille, poids = ENFANTS['A']
    z_enf = PLATEAUX['A'] + K_CDG * taille
    mt = masse + poids
    gx = (cdg.x * masse + x_pire * poids) / mt
    d = cible * z_enf / (mt * G)
    print("  pour tenir %2.0f N au pire cas : arete arriere a %.0f mm, "
          "soit %+.0f mm de profondeur" % (cible, gx + d, gx + d - DEPTH))
