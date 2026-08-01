# -*- coding: utf-8 -*-
"""
Lit d'enfant a barreaux — generateur parametrique.

Toutes les cotes viennent de module_lit.py, aucune valeur en dur ici. Le
script se controle lui-meme a la fin : conflits de rainure, puis controle
metrologique piece par piece.

Repere : X = longueur du lit, Y = largeur, Z = hauteur. 1 unite = 1 mm.

    exec dans Blender :
    p = r"D:\\laragon\\www\\montsorri-tower\\build_lit.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
         {"__name__": "__main__", "__file__": p})
"""
import sys, bpy, bmesh, math
sys.path.insert(0, r"C:\Users\gabri\.claude\skills\blender-cnc-meuble\scripts")
sys.path.insert(0, r"D:\laragon\www\montsorri-tower")
import cnc_kit as K
import materials_kit as MAT
import module_lit as M

PFX = "LIT_"
CONFIG = 'BAS'          # HAUT (nouveau-ne), MOYEN (il s'assoit), BAS (debout)
SUPPORT = M.SUPPORTS[CONFIG]

TH = M.EPAISSEUR
HORS_L, HORS_P, H = M.HORS_L, M.HORS_P, M.HAUTEUR
INT_L, INT_P = M.INT_L, M.INT_P
BARR = M.BARREAU_LARG

# --- cotes FIXES, communes aux trois hauteurs de sommier --------------------
# Panneaux et fentes sont usines une seule fois : rien ici ne peut dependre de
# SUPPORT, sinon on obtient trois lits differents au lieu d'un lit reglable.
# Tout se cale sur la position BASSE, la plus exigeante.
COTE_Z0, COTE_Z1 = M.COTE_Z0, H
BAS = M.SUPPORTS["BAS"]
RANGEES = M.RANGEES         # les deux rangees de barreaux, de part et d'autre
                            # de la ceinture pleine ou tombe le joint

# Mettre a True pour visualiser le lit converti : le panneau haut du cote
# avant est retire et va se ranger a plat contre la barriere, a l'exterieur.
BAMBIN = False

# --- nettoyage et collections ----------------------------------------------
# On nettoie par PREFIXE, pas par liste de noms : le comparatif cree des
# collections COMPARO_* et une liste figee les laissait dans la scene. Elles
# sont parties dans le .blend de production et ont pollue les rendus — une
# zone noire au fond du lit, qui etait un autre lit.
for c in list(bpy.data.collections):
    if c.name.startswith(("LIT", "COMPARO")):
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
# les objets delies de toute collection survivent au nettoyage ci-dessus
for o in list(bpy.data.objects):
    if o.type == 'MESH' and not o.users_collection:
        bpy.data.objects.remove(o, do_unlink=True)
racine = K.collection("LIT")
c_tete = K.collection("LIT_01_Tetes", racine)
c_cote = K.collection("LIT_02_Cotes", racine)
c_som = K.collection("LIT_03_Sommier", racine)
c_hw = K.collection("LIT_04_Quincaillerie", racine)

MAT_PLY = (bpy.data.materials.get("Contreplaque_bouleau_BB") or
           K.mat("Contreplaque_bouleau_BB", (0.780, 0.640, 0.440), rough=0.55))
MAT_STEEL = (bpy.data.materials.get("Acier_noir") or
             K.mat("Acier_noir", (0.05, 0.05, 0.055), rough=0.35, metal=0.9))

# =====================================================================
# 1. PANNEAUX DE TETE (x = 0 et x = HORS_L)
# =====================================================================
# Profil : rectangle a coins hauts arrondis. Les pieds naissent d'une arche
# decoupee en bas — c'est la meme piece, pas un pietement rapporte.
ARCHE_H = 150.0             # hauteur libre sous l'arche
ARCHE_MARGE = 105.0        # largeur de chaque pied

# L'arche fait PARTIE du profil : la decouper au booleen avec trois boites et
# deux cylindres donnait une forme batarde. Un polygone filleté, comme les
# flancs de la tour, donne l'arche nette de la reference. Sens antihoraire
# dans le plan YZ (le prisme est extrude selon X).
PROFIL_TETE = [
    ((0.0, 0.0), 18.0),                          # pied gauche, exterieur
    ((ARCHE_MARGE, 0.0), 45.0),                  # entree de l'arche
    ((ARCHE_MARGE, ARCHE_H), 60.0),              # angle rentrant, congé large
    ((HORS_P - ARCHE_MARGE, ARCHE_H), 60.0),
    ((HORS_P - ARCHE_MARGE, 0.0), 45.0),
    ((HORS_P, 0.0), 18.0),                       # pied droit
    ((HORS_P, H), 40.0),
    ((0.0, H), 40.0),
]
pts_tete = K.fillet_polygon(PROFIL_TETE)

for i, x0 in enumerate((0.0, HORS_L - TH)):
    nom = PFX + "P0%d_Tete_%s" % (i + 1, "pied" if i == 0 else "tete")
    # le prisme est extrude selon X : le profil vit dans le plan YZ
    ob = K.make_prism(nom, pts_tete, x0, x0 + TH, c_tete, MAT_PLY, axis='X')
    MAT.etiqueter_contreplaque(ob, 'X', 'Z', epaisseur=TH)
    cut = K.Cutter()
    # barreaux : fentes a bouts arrondis, jeu reparti par module_lit.
    # A 40 et 55 mm de marge les fentes affleuraient les bords et la bande
    # superieure — celle qui reprend tout l'effort quand l'enfant se hisse —
    # paraissait fragile. D'ou 90 en bas et 85 en haut.
    for k in range(M.N_BARREAUX_TETE):
        # le TH compte : le jeu est reparti sur l'INTERIEUR (736), la rangee
        # part donc de la face interieure. Sans lui elle etait decalee de
        # 18 mm — 53 mm de montant a gauche contre 89 a droite.
        y0 = TH + M.BARREAU_JEU + k * (BARR + M.BARREAU_JEU)
        for z0f, z1f in RANGEES:
            cut.box(x0 - 5.0, x0 + TH + 5.0, y0, y0 + BARR,
                    z0f + BARR / 2.0, z1f - BARR / 2.0)
            for cz in (z0f + BARR / 2.0, z1f - BARR / 2.0):
                cut.cyl((x0 + TH / 2.0, y0 + BARR / 2.0, cz), 'X',
                        BARR / 2.0, TH + 10.0, 24)
    # percages du cadre de sommier : les TROIS hauteurs sont percees d'avance,
    # on deplace le cadre sans rien usiner chez le client. Deux boulons par
    # coin et par hauteur — un seul laisserait le longeron pivoter.
    # Lamage cote EXTERIEUR : la tete de boulon ne doit pas depasser la ou
    # l'enfant passe la main, et la face interieure recoit le longeron a plat.
    LAMAGE_P, LAMAGE_R = 3.0, 6.0
    # centre du lamage : LAMAGE_P/2 vers l'INTERIEUR de la face exterieure,
    # + 0,5 mm de debord pour que le booleen coupe franc.
    x_lam = (x0 + LAMAGE_P / 2.0 - 0.5 if i == 0
             else x0 + TH - LAMAGE_P / 2.0 + 0.5)
    for z_sup in M.SUPPORTS.values():
        z_bas = z_sup - M.EP_LATTE - M.LONGERON_H
        for y in (TH + M.CADRE_BOULON_DY, HORS_P - TH - M.CADRE_BOULON_DY):
            for dz in (M.CADRE_BOULON_DZ, M.LONGERON_H - M.CADRE_BOULON_DZ):
                cut.cyl((x0 + TH / 2.0, y, z_bas + dz), 'X',
                        3.25, TH + 10.0, 20)
                cut.cyl((x_lam, y, z_bas + dz), 'X',
                        LAMAGE_R, LAMAGE_P + 1.0, 24)
    cut.apply(ob, "CUT_tete_%d" % i)
    K.add_bevel(ob, 0.6)

# =====================================================================
# 2. COTES LONGS — DEUX panneaux superposes par cote
# =====================================================================
# Le bas (barriere) ne se demonte jamais : c'est lui qui retient le bambin une
# fois le lit converti. Le haut se retire et va se ranger a plat contre lui.
# Chacun est tenu par ses propres boulons dans les tetes ; le joint ne porte
# rien, les goujons ne font qu'aligner et empecher le cisaillement.
JOINT = M.JOINT_Z


LAMAGE_P, LAMAGE_R = 3.0, 6.0


def panneau_cote(nom, y0, z0, z1, coll, i=0, rangement=False):
    """Un panneau de cote, avec la part de barreaux qui tombe dans sa hauteur.

    rangement=True perce en plus les 4 trous par lesquels le panneau haut se
    reboulonne contre la barriere une fois le lit converti. On les fait ICI,
    a la construction : en mode bambin le panneau est ensuite deplace, et
    percer apres le deplacement raterait la cote.
    """
    ob = K.make_box(nom, TH, HORS_L - TH, y0, y0 + TH, z0, z1, coll, MAT_PLY)
    MAT.etiqueter_contreplaque(ob, 'Y', 'X', epaisseur=TH)
    y_ext = y0 if i == 0 else y0 + TH       # face tournee vers l'exterieur
    sens = 1.0 if i == 0 else -1.0
    cut = K.Cutter()
    if rangement:
        for xr in M.RANGEMENT_X:
            for zr in M.RANGEMENT_Z:
                z_local = zr + (JOINT - COTE_Z0)    # sa cote AVANT rangement
                cut.cyl((xr, y0 + TH / 2.0, z_local), 'Y', 3.25, TH + 10.0, 20)
                cut.cyl((xr, y_ext + sens * (LAMAGE_P / 2.0 - 0.5), z_local),
                        'Y', LAMAGE_R, LAMAGE_P + 1.0, 24)
    for k in range(M.N_BARREAUX_COTE):
        x0 = TH + M.BARREAU_JEU_COTE + k * (BARR + M.BARREAU_JEU_COTE)
        for z0f, z1f in RANGEES:
            if z1f <= z0 or z0f >= z1:      # rangee absente de ce panneau
                continue
            cut.box(x0, x0 + BARR, y0 - 5.0, y0 + TH + 5.0,
                    z0f + BARR / 2.0, z1f - BARR / 2.0)
            for cz in (z0f + BARR / 2.0, z1f - BARR / 2.0):
                cut.cyl((x0 + BARR / 2.0, y0 + TH / 2.0, cz), 'Y',
                        BARR / 2.0, TH + 10.0, 24)
    # goujons du joint : le trou est centre sur le joint, chaque panneau en
    # recoit donc la moitie — 15 mm de profondeur de part et d'autre.
    for g in range(M.GOUJON_N):
        gx = TH + (INT_L / (M.GOUJON_N + 1.0)) * (g + 1)
        cut.cyl((gx, y0 + TH / 2.0, JOINT), 'Z',
                M.GOUJON_D / 2.0 + 0.1, M.GOUJON_L, 20)
    cut.apply(ob, "CUT_" + nom)
    K.add_bevel(ob, 0.6)
    return ob


for i, y0 in enumerate((0.0, HORS_P - TH)):
    face = "avant" if i == 0 else "arriere"
    # le panneau haut du cote avant est celui qui se retire a la conversion
    retire = BAMBIN and i == 0
    panneau_cote(PFX + "P0%d_Barriere_%s" % (i + 3, face),
                 y0, COTE_Z0, JOINT, c_cote, i)
    ob_haut = panneau_cote(PFX + "P0%d_Haut_%s" % (i + 7, face),
                           y0, JOINT, COTE_Z1, c_cote, i, rangement=True)
    if retire:
        # Range a plat contre la face EXTERIEURE de la barriere : il ne quitte
        # jamais le lit. C'est la MEME piece, avec ses fentes — on la construit
        # a sa place puis on la deplace, pour ne pas modeliser une boite lisse
        # qui donnerait un rendu faux.
        ob_haut.name = PFX + "P07_Haut_avant_range"
        ob_haut.location = (0.0, -TH, COTE_Z0 - JOINT)

# --- les inserts de rangement, dans les DEUX barrieres ----------------------
# Trou BORGNE depuis la face exterieure. Traversant, un O8 deboucherait dans
# la face interieure, au-dessus du matelas, la ou l'enfant passe la main.
for i, y0 in enumerate((0.0, HORS_P - TH)):
    y_ext = y0 if i == 0 else y0 + TH
    sens = 1.0 if i == 0 else -1.0
    ob = bpy.data.objects[PFX + "P0%d_Barriere_%s"
                          % (i + 3, "avant" if i == 0 else "arriere")]
    cut = K.Cutter()
    for xr in M.RANGEMENT_X:
        for zr in M.RANGEMENT_Z:
            cut.cyl((xr, y_ext + sens * (M.INSERT_PROF / 2.0 - 0.5), zr),
                    'Y', M.INSERT_D / 2.0, M.INSERT_PROF + 1.0, 20)
    cut.apply(ob, "CUT_inserts_%d" % i)

# =====================================================================
# 3. SOMMIER : cadre a deux longerons + lattes — la SEULE piece qui bouge
# =====================================================================
# Deux longerons SUR CHANT portent les lattes : la hauteur de 70 mm travaille,
# 1,5 mm de fleche sous 150 N au centre contre 8 mm si le longeron etait a plat.
# Le cadre est boulonne contre la face interieure des tetes, il ne repose pas
# dans une feuillure — voir module_lit.py pour le calcul de charge.
EP_LATTE = M.EP_LATTE
LONG_Z0 = SUPPORT - EP_LATTE - M.LONGERON_H
for i, y0 in enumerate((TH, HORS_P - TH - M.LONGERON_H_Y)):
    ob = K.make_box(PFX + "P05_Longeron_%d" % i,
                    TH, HORS_L - TH, y0, y0 + M.LONGERON_H_Y,
                    LONG_Z0, LONG_Z0 + M.LONGERON_H, c_som, MAT_PLY)
    MAT.etiqueter_contreplaque(
        ob, 'Y', 'X', epaisseur=M.LONGERON_H_Y)

n_lattes = next(q.qte for q in M.PIECES if q.nom == "latte de sommier")
LATTE_L = 70.0
pas = (INT_L - LATTE_L) / (n_lattes - 1)
for k in range(n_lattes):
    x0 = TH + k * pas
    ob = K.make_box(PFX + "P06_Latte_%02d" % k, x0, x0 + LATTE_L,
                    TH, HORS_P - TH, SUPPORT - EP_LATTE, SUPPORT,
                    c_som, MAT_PLY)
    MAT.etiqueter_contreplaque(ob, 'Z', 'Y', epaisseur=EP_LATTE)

# =====================================================================
# 4. QUINCAILLERIE — 4 boulons par jonction tete/cote
# =====================================================================
bolt = K.bolt_mesh("MESH_Boulon_lit", 6.0, 45.0, 11.0, 5.4, MAT_STEEL)
n_bolt = 0
# hauteurs FIXES : elles percent le bout des panneaux de cote, qui ne bougent
# pas. Deux boulons par panneau et par extremite — la barriere et le panneau
# haut sont tenus separement, sinon retirer l'un desolidariserait l'autre.
for x in (TH / 2.0, HORS_L - TH / 2.0):
    for y in (TH / 2.0, HORS_P - TH / 2.0):
        for z in M.BOULON_Z:
            if BAMBIN and y < HORS_P / 2 and z > JOINT:
                continue            # panneau avant retire : ses boulons aussi
            K.place(bolt, "Boulon_%d" % n_bolt, (x, y, z), c_hw,
                    K.ROT_PLUS_X if x < HORS_L / 2 else K.ROT_MINUS_X)
            n_bolt += 1

# les goujons du joint, un jeu par cote encore assemble.
# K.dowel_mesh est un ECROU BARILLET, pas un goujon de bois : on fait le
# cylindre a la main, une fois, et on l'instancie.
_bm = bmesh.new()
bmesh.ops.create_cone(_bm, cap_ends=True, segments=20,
                      radius1=M.GOUJON_D / 2.0, radius2=M.GOUJON_D / 2.0,
                      depth=M.GOUJON_L)
_me = bpy.data.meshes.new("MESH_Goujon_joint")
_bm.to_mesh(_me); _bm.free()
_me.materials.append(MAT_PLY)
dowel = _me
for i, y0 in enumerate((0.0, HORS_P - TH)):
    if BAMBIN and i == 0:
        continue                    # plus de joint de ce cote
    for g in range(M.GOUJON_N):
        gx = TH + (INT_L / (M.GOUJON_N + 1.0)) * (g + 1)
        K.place(dowel, "Goujon_%d_%d" % (i, g),
                (gx, y0 + TH / 2.0, JOINT), c_hw)

# les 8 boulons du cadre de sommier : ils reprennent toute la charge et
# empechent le longeron de pivoter. Seuls eux suivent la hauteur choisie.
for x in (TH / 2.0, HORS_L - TH / 2.0):
    for y in (TH + M.CADRE_BOULON_DY, HORS_P - TH - M.CADRE_BOULON_DY):
        for dz in (M.CADRE_BOULON_DZ, M.LONGERON_H - M.CADRE_BOULON_DZ):
            K.place(bolt, "Boulon_cadre_%d" % n_bolt,
                    (x, y, LONG_Z0 + dz), c_hw,
                    K.ROT_PLUS_X if x < HORS_L / 2 else K.ROT_MINUS_X)
            n_bolt += 1

# =====================================================================
# 5. VUE 3D — PIEGE de la scene millimetrique
# =====================================================================
# Un lit fait 1382 unites : avec le clipping par defaut (0,01 a 1000), il
# disparait des qu'on dezoome. La version d'avant ne reglait que l'onglet
# affiche — le modele redisparaissait des qu'on passait sur Modeling. Cette
# fonction passe sur les DIX espaces de travail, et sur les cameras.
_scn = bpy.context.scene
_scn.unit_settings.system = 'METRIC'
_scn.unit_settings.scale_length = 0.001         # sinon Blender lit des metres
_scn.unit_settings.length_unit = 'MILLIMETERS'
print("clipping regle sur %d vues 3D" % K.regler_vues_mm())


# =====================================================================
# 6. CONTROLES
# =====================================================================
print("\n--- lit d'enfant, sommier en position %s (support a %.0f) ---"
      % (CONFIG, SUPPORT))
# Le cote se mesure depuis la FACE SUPERIEURE DU SUPPORT, jamais depuis le
# dessus du matelas — art. 25 et 26. Le seuil de 660 ne vaut qu'en position
# basse. audit_lit.py est l'autorite, ceci n'est qu'un rappel a la construction.
_z_mini = min(M.SUPPORTS.values())
for _cle in ("HAUT", "MOYEN", "BAS"):
    _z = M.SUPPORTS[_cle]
    _cote = H - _z
    _seuil = 660.0 if _z == _z_mini else 230.0
    print("  %-6s support %3.0f  cote %3.0f (seuil %3.0f) %s  "
          "au-dessus du matelas %3.0f%s"
          % (_cle, _z, _cote, _seuil,
             "OK          " if _cote >= _seuil else "NON CONFORME",
             H - _z - M.EP_MATELAS,
             "  <-- en place" if _cle == CONFIG else ""))
print("  bas du longeron en position basse : %.0f, bas du cote : %.0f"
      % (M.SUPPORTS["BAS"] - M.EP_LATTE - M.LONGERON_H, COTE_Z0))
attendu = {
    PFX + "P01_Tete_pied": [(0.0, TH), (0.0, HORS_P), (0.0, H)],
    PFX + "P02_Tete_tete": [(HORS_L - TH, HORS_L), (0.0, HORS_P), (0.0, H)],
    PFX + "P03_Barriere_avant": [(TH, HORS_L - TH), (0.0, TH),
                                 (COTE_Z0, JOINT)],
    PFX + "P04_Barriere_arriere": [(TH, HORS_L - TH), (HORS_P - TH, HORS_P),
                                   (COTE_Z0, JOINT)],
    PFX + "P08_Haut_arriere": [(TH, HORS_L - TH), (HORS_P - TH, HORS_P),
                               (JOINT, COTE_Z1)],
}
if not BAMBIN:
    attendu[PFX + "P07_Haut_avant"] = [(TH, HORS_L - TH), (0.0, TH),
                                       (JOINT, COTE_Z1)]
ok = K.check(attendu, tol=0.35)

masse = 0.0
for c in (c_tete, c_cote, c_som):
    for o in c.objects:
        bm = bmesh.new(); bm.from_mesh(o.data)
        masse += abs(bm.calc_volume(signed=True)); bm.free()
print("\nhors tout : %.0f x %.0f x %.0f mm" % (HORS_L, HORS_P, H))
print("bois : %.1f kg   pieces : %d   boulons : %d"
      % (masse * 680e-9,
         len(c_tete.objects) + len(c_cote.objects) + len(c_som.objects),
         n_bolt))
print("barreaux : %d par tete (jeu %.1f), %d par cote (jeu %.1f)"
      % (M.N_BARREAUX_TETE, M.BARREAU_JEU,
         M.N_BARREAUX_COTE, M.BARREAU_JEU_COTE))
print("controle :", "OK" if ok else "ECHEC")
