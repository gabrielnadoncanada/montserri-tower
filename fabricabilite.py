# -*- coding: utf-8 -*-
"""
Analyse de fabricabilite du module courant.

Ce script est GENERIQUE : il ne connait aucune cote. Il lit `module.py` et
appelle fab_kit. Pour analyser un autre produit, on ne change que module.py.

    python fabricabilite.py
"""
import sys, importlib
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
import fab_kit as F

# `python fabricabilite.py <module>` — par defaut le module du projet.
M = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else "module")

print("=" * 62)
print("%s — %s" % (M.NOM, M.VERSION))
print("=" * 62)

# ------------------------------------------------------------ 1. nesting
print("\n[1] COMBIEN PAR FEUILLE (%s, saignee %.0f mm)\n" % (M.FEUILLE, M.SAIGNEE))
r = F.par_feuille(M.PIECES, M.FEUILLE, M.SAIGNEE)
print("    surface d'un produit : %.3f m2" % r["surface_produit"])
if r["n"]:
    print("    %d produit(s) par feuille" % r["n"])
    print("    densite (rectangles englobants) : %.0f %%" % (100 * r["densite"]))
    print("    %s" % r["detail"])
    px_matiere = F.FEUILLES[M.FEUILLE][2] / r["n"]
else:
    # produit plus grand qu'une feuille : on compte a l'envers
    g = F.feuilles_par_produit(M.PIECES, M.FEUILLE, M.SAIGNEE)
    if g["feuilles"] is None:
        print("    %s" % g["detail"])
        px_matiere = 0.0
    else:
        print("    trop grand pour une feuille -> %d feuilles par produit"
              % g["feuilles"])
        print("    chute : %.0f %%" % (100 * g["chute"]))
        for d in g["detail"]:
            print("      %s" % d)
        px_matiere = g["px_matiere"]

for p in M.PIECES:
    if p.biais > 0 and p.qte >= 2:
        g = F.imbrication_gain(p.larg, p.biais, p.qte)
        print("\n    imbrication tete-beche sur '%s' :" % p.nom)
        print("      %d pieces cote a cote : %.0f mm" % (p.qte, g["sans"]))
        print("      imbriquees            : %.0f mm  -> %.0f mm gagnes"
              % (g["avec"], g["gain"]))

# ---------------------------------------------------------- 2. formats
print("\n[2] SELON LE FORMAT DE FEUILLE DU FOURNISSEUR\n")
print("    format        surface   par feuille   $/feuille   $/produit")
for d in F.balayer_formats(M.PIECES, M.SAIGNEE):
    px = "%9.2f" % d["px_produit"] if d["px_produit"] else "        —"
    print("    %-11s %5.2f m2      %2d        %6.0f   %s"
          % (d["format"], d["surface_feuille"], d["n"], d["px_feuille"], px))

# ------------------------------------------------------------- 3. cout
print("\n[3] OU PART L'ARGENT\n")
c = F.cout_direct(px_matiere, 1, M.MINUTES_MACHINE,
                  quincaillerie=M.QUINCAILLERIE,
                  surface_finition=M.SURFACE_FINITION)
for nom, v in c["postes"]:
    print("    %-16s %6.2f $   %4.1f %%" % (nom, v, 100 * c["parts"][nom]))
print("    %-16s %6.2f $" % ("COUT DIRECT", c["total"]))

# ------------------------------------------------------------ 4. bords
print("\n[4] DISTANCES AU BORD (bois restant autour de chaque lamure)\n")
lignes, alertes = F.controle_bords(M.PERCAGES, M.CONTOUR, M.OUVERTURES,
                                   rayon=M.LAMURE_RAYON)
for l in lignes:
    print("    %-22s contour %6.1f   ouverture %6.1f   bois %6.1f  %s"
          % (l["nom"], l["contour"], l["ouverture"], l["bois"],
             "" if l["ok"] else "<<< TROP PRES"))
print("\n    %d percage(s) sous la limite" % len(alertes))

# -------------------------------------------------------- 5. epaisseur
print("\n[5] EPAISSEURS DE PANNEAU COMPATIBLES (ecrou O%.1f)\n" % M.ECROU_DIA)
print("    epaisseur    paroi ecrou   fond rainure")
for e in F.controle_epaisseur(M.ECROU_DIA, M.RAINURE_PROF):
    print("    %-10s   %6.2f mm     %6.2f mm    %s"
          % (e["epaisseur"], e["paroi_ecrou"], e["fond_rainure"],
             "ok" if e["ok"] else "non"))

print("\n[6] HORS PANNEAU\n")
for a in M.AUTRES_PIECES:
    print("    %s" % a)
print()
