# -*- coding: utf-8 -*-
"""
Chaque percage du flanc est-il assez loin du bord ?

Regle d'atelier : autour d'un percage il faut au moins 1,5 fois son diametre
de bois, mesure du CENTRE au bord — donc 12 mm de matiere restante pour un
trou de 12 (ici la lamure, pas le boulon : c'est elle le grand diametre).

On mesure la distance au contour exterieur ET aux trois ouvertures.
A lancer dans Blender.
"""
import sys, math
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import cnc_kit as K

DEPTH, HEIGHT, TOP_X = 460.0, 880.0, 185.0
CBORE_D = 12.0
R = CBORE_D / 2.0
MINI = 12.0                       # bois exige autour de la lamure

PROFIL = [((0.0, 0.0), 25.0), ((DEPTH, 0.0), 20.0),
          ((DEPTH, HEIGHT), 20.0), ((TOP_X, HEIGHT), 30.0)]
OUVERTURES = [(130.0, 400.0, 52.0, 108.0, 28.0),
              (240.0, 300.0, 500.0, 820.0, 30.0),
              (335.0, 395.0, 500.0, 820.0, 30.0)]

PERCAGES = []
for z in (160.0, 210.0, 260.0):
    PERCAGES.append(("marche %.0f" % z, 110.0, z - 9.0))
for z in (320.0, 380.0, 440.0):
    PERCAGES.append(("plateau %.0f" % z, 330.0, z - 9.0))
PERCAGES.append(("tourillon haut", 210.0, 854.0))
PERCAGES.append(("tourillon cale-pied", 79.0, 90.0))
for z in (753.0, 846.0):
    PERCAGES.append(("P07 arriere %.0f" % z, DEPTH - 21.0, z))
for z in (55.0, 95.0):
    PERCAGES.append(("P09 basse %.0f" % z, DEPTH - 31.0, z))

pts = K.fillet_polygon(PROFIL)


def dist_segment(p, a, b):
    ax, az = a
    bx, bz = b
    px, pz = p
    dx, dz = bx - ax, bz - az
    n = dx * dx + dz * dz
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / n))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def dist_contour(p, poly):
    return min(dist_segment(p, poly[i], poly[(i + 1) % len(poly)])
               for i in range(len(poly)))


def dist_ouverture(p, o):
    """Distance au contour d'une ouverture a coins arrondis."""
    x0, x1, z0, z1, r = o
    r = min(r, (x1 - x0) / 2.0, (z1 - z0) / 2.0)
    px, pz = p
    # rectangle retreci de r, plus le rayon
    cx = min(max(px, x0 + r), x1 - r)
    cz = min(max(pz, z0 + r), z1 - r)
    d = math.hypot(px - cx, pz - cz) - r
    return abs(d)


print("=== distance de chaque lamure O%.0f au bois le plus proche ===\n" % CBORE_D)
print("percage                     x      z    contour   ouverture   bois restant")
alertes = []
for nom, x, z in PERCAGES:
    dc = dist_contour((x, z), [(a, b) for a, b in pts])
    do = min(dist_ouverture((x, z), o) for o in OUVERTURES)
    d = min(dc, do)
    reste = d - R
    flag = "" if reste >= MINI else "  <-- SOUS %g mm" % MINI
    print("  %-24s %5.0f  %5.0f   %6.1f     %6.1f      %6.1f%s"
          % (nom, x, z, dc, do, reste, flag))
    if reste < MINI:
        alertes.append((nom, reste))

print("\n%d percage(s) sous la limite" % len(alertes))
for nom, r in sorted(alertes, key=lambda t: t[1]):
    print("   %-24s %.1f mm de bois" % (nom, r))
