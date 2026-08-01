# -*- coding: utf-8 -*-
"""
fab_kit — fabricabilite d'un produit en panneaux, independamment du produit.

cnc_kit fait la GEOMETRIE (rainures, percages, controle metrologique).
fab_kit repond aux questions qui decident du prix et de la faisabilite :

    combien de produits par feuille ?      par_feuille(), balayer_formats()
    ou part l'argent ?                     cout_direct()
    les percages tiennent-ils au bord ?    controle_bords()
    quelle epaisseur de panneau ?          controle_epaisseur()

Aucune cote de produit en dur. Un module decrit ses pieces, fab_kit calcule.

LECON qui a coute cher (tour Petit Eveil, 28-07-2026) : ne jamais raisonner
sur le rectangle englobant d'une piece trapezoidale. Deux trapezes retournes
s'emboitent, une paire occupe 2*L - biais au lieu de 2*L. Sur cette tour, le
seuil de profondeur passait de 406 a 460 mm — 54 mm rendus gratuitement, et
la moitie de la stabilite avec.
"""
import math

# format : (largeur, longueur, prix indicatif CAD d'une feuille 18 mm bouleau)
FEUILLES = {
    "4x8":       (1220.0, 2440.0, 150.0),
    "5x5":       (1525.0, 1525.0, 120.0),   # bouleau baltique — piege courant
    "4x10":      (1220.0, 3050.0, 185.0),
    "5x10":      (1525.0, 3050.0, 280.0),
    "1250x2500": (1250.0, 2500.0, 155.0),
}


class Piece(object):
    """Une piece a plat.

    larg, haut : encombrement du rectangle englobant, en mm.
    qte        : combien par produit.
    biais      : deport du bord incline, en mm. Si la piece est un trapeze
                 dont un bord va de (0,0) a (biais, haut), deux exemplaires
                 retournes s'emboitent exactement — c'est du gratuit.
    groupe     : 'grande' (placee en grille, structure) ou 'petite' (rangee
                 en bandes dans le reste). Par defaut, deduit de la surface.
    """

    def __init__(self, nom, larg, haut, qte=1, biais=0.0, groupe=None):
        self.nom, self.larg, self.haut = nom, float(larg), float(haut)
        self.qte, self.biais = int(qte), float(biais)
        self.groupe = groupe

    def surface(self):
        return self.larg * self.haut * self.qte / 1e6

    def __repr__(self):
        return "%s %.0fx%.0f x%d" % (self.nom, self.larg, self.haut, self.qte)


def _separer(pieces, seuil=0.55):
    """Grandes pieces (structure) vs petites (accessoires).

    Le seuil est une fraction de la plus grande surface unitaire. A 0,25 il
    etait trop bas : sur la tour, le plateau (26 % du flanc) passait en
    'grande' et monopolisait une rangee entiere, faisant tomber le resultat
    de 3 produits par feuille a 1. En cas de doute, declarer le groupe a la
    main sur la Piece.
    """
    if not pieces:
        return [], []
    ref = max(p.larg * p.haut for p in pieces)
    gr = [p for p in pieces
          if (p.groupe == 'grande') or
             (p.groupe is None and p.larg * p.haut >= ref * seuil)]
    pt = [p for p in pieces if p not in gr]
    return gr, pt


def _max_par_rangee(larg, biais, W, S):
    """Combien de pieces identiques tiennent sur une rangee de largeur W.

    PIEGE trouve a l'usage : raisonner par produit entier sous-estime. La
    bonne rangee melange des paires imbriquees et des pieces seules — sur la
    tour, une paire (741) plus un flanc seul (466) donnent 3 flancs en
    1207 mm, la ou deux paires deborderaient. On enumere donc k paires et
    m pieces seules, et on maximise 2k + m.
    """
    l_paire = 2.0 * larg - biais + S if biais > 0.0 else 2.0 * (larg + S)
    l_seule = larg + S
    best = 0
    for k in range(int(W // l_paire) + 1):
        reste = W - k * l_paire
        m = int(reste // l_seule) if l_seule <= reste else 0
        best = max(best, 2 * k + m)
    return best


def _zones_grandes(pieces, W, S, n_produits):
    """Place les grandes pieces et renvoie (hauteur consommee, zones libres).

    PIEGE : ne pas oublier la place restant A COTE des grandes pieces. Sur
    une etagere a deux montants, les tablettes tiennent dans cette colonne
    laterale ; ne compter que la bande du dessous faisait echouer le
    placement alors que la feuille etait remplie a 77 % seulement.
    """
    total, cotes = 0.0, []
    for p in pieces:
        n = p.qte * n_produits
        par_rangee = _max_par_rangee(p.larg, p.biais, W, S)
        if par_rangee == 0:
            return None, []
        rangees = int(math.ceil(n / float(par_rangee)))
        h = rangees * (p.haut + S)
        total += h
        # largeur reellement occupee : sur le nombre de pieces REELLEMENT
        # posees, pas sur le maximum theorique de la rangee. Deux montants
        # reservaient la place de trois et mangeaient la colonne laterale.
        sur_rangee = min(par_rangee, n)
        l_paire = 2.0 * p.larg - p.biais + S if p.biais > 0.0 else 2.0 * (p.larg + S)
        k = int(sur_rangee // 2)
        m = sur_rangee - 2 * k
        occupe = k * l_paire + m * (p.larg + S)
        if W - occupe > 50.0:
            cotes.append((W - occupe, h))
    return total, cotes


def _placer_petites(pieces, zones, S, n_produits):
    """Range les petites pieces en bandes dans une liste de zones libres.

    Pour chaque type, les DEUX orientations sont evaluees et la moins haute
    gagne — sinon une tablette large occupe une bande par piece au lieu de
    quatre par bande.
    """
    restes = [[p.larg + S, p.haut + S, p.qte * n_produits] for p in pieces]
    for zw, zh in zones:
        y = 0.0
        for lot in restes:
            if lot[2] <= 0:
                continue
            a, b = lot[0], lot[1]
            best = None
            for larg, haut in ((a, b), (b, a)):        # deux orientations
                if larg > zw or haut > zh - y:
                    continue
                par_bande = int(zw // larg)
                if par_bande <= 0:
                    continue
                n_bandes = min(int(math.ceil(lot[2] / float(par_bande))),
                               int((zh - y) // haut))
                if n_bandes <= 0:
                    continue
                cout = n_bandes * haut
                if best is None or cout < best[0]:
                    best = (cout, n_bandes * par_bande, haut * n_bandes)
            if best:
                lot[2] -= best[1]
                y += best[2]
    return all(lot[2] <= 0 for lot in restes)


def _bandes_petites(pieces, W, hauteur_dispo, S, n_produits):
    """Range les petites pieces en bandes horizontales. Chaque piece est
    orientee pour minimiser la hauteur de bande. Renvoie la hauteur
    consommee, ou None si ca deborde."""
    lots = []
    for p in pieces:
        a, b = p.larg + S, p.haut + S
        court, long_ = min(a, b), max(a, b)
        lots.append([court, long_, p.qte * n_produits])
    lots.sort(key=lambda t: -t[0])          # bandes hautes d'abord
    y = 0.0
    for court, long_, n in lots:
        par_bande = max(1, int(W // long_))
        n_bandes = int(math.ceil(n / float(par_bande)))
        y += n_bandes * court
        if y > hauteur_dispo:
            return None
    return y


def par_feuille(pieces, feuille="4x8", saignee=6.0, maxi=8):
    """Combien de produits complets tiennent dans une feuille.

    Methode : les grandes pieces en rangees (avec imbrication tete-beche),
    les petites en bandes dans la hauteur restante. Volontairement
    pessimiste — un vrai logiciel de nesting fera mieux, jamais moins bien.

    Renvoie un dict : n, surface_produit, utilisation, detail.
    """
    W, L, _ = FEUILLES[feuille] if isinstance(feuille, str) else feuille
    S = saignee
    grandes, petites = _separer(pieces)
    s_prod = sum(p.surface() for p in pieces)

    best = {"n": 0, "surface_produit": s_prod, "densite": 0.0,
            "detail": "aucun produit ne tient"}
    for n in range(1, maxi + 1):
        h_grandes, cotes = _zones_grandes(grandes, W, S, n)
        if h_grandes is None or h_grandes > L:
            break
        reste = L - h_grandes
        zones = cotes + [(W, reste)]          # colonnes laterales, puis bande
        if petites and not _placer_petites(petites, zones, S, n):
            break
        h_petites = 0.0
        # NB : cette "densite" peut depasser 100 % — c'est la preuve que
        # l'imbrication tete-beche fonctionne, on place plus de rectangles
        # englobants que la feuille n'a de surface.
        best = {"n": n, "surface_produit": s_prod,
                "densite": n * s_prod / (W * L / 1e6),
                "detail": "grandes pieces sur %.0f mm, accessoires sur %.0f, "
                          "%.0f mm libres" % (h_grandes, h_petites,
                                              reste - h_petites)}
    return best


def feuilles_par_produit(pieces, feuille="4x8", saignee=6.0, maxi=12):
    """Combien de feuilles pour UN produit, quand il n'en tient pas un par
    feuille.

    Trouve en testant un lit d'enfant : `par_feuille()` repondait 0 sans rien
    dire d'utile. Un grand produit se chiffre a l'envers — en feuilles par
    produit, pas en produits par feuille.

    Remplissage glouton : les pieces les plus hautes d'abord, en bandes, sur
    des feuilles successives. Pessimiste, comme le reste.
    """
    W, L, px = FEUILLES[feuille] if isinstance(feuille, str) else feuille
    S = saignee
    restes = []
    for p in pieces:
        restes.append([p.larg + S, p.haut + S, p.qte, p.biais, p.nom])
    restes.sort(key=lambda t: -max(t[0], t[1]))

    feuilles, detail = 0, []
    while any(r[2] > 0 for r in restes) and feuilles < maxi:
        feuilles += 1
        y, pose = 0.0, []
        while True:
            # ouvrir une bande avec la plus grande piece qui tient encore
            ouvre = None
            for r in restes:
                if r[2] <= 0:
                    continue
                a, b, n, biais, nom = r
                for larg, haut in ((a, b), (b, a)):
                    if larg > W or haut > L - y:
                        continue
                    par = int(W // larg)
                    if biais > 0.0 and larg == a:
                        l_paire = 2.0 * (larg - S) - biais + S
                        par = max(par, int(W // l_paire) * 2)
                    if par <= 0:
                        continue
                    if ouvre is None or haut > ouvre[0]:
                        ouvre = (haut, r, larg, par)
            if ouvre is None:
                break
            h_bande, r, larg, par = ouvre
            mis = min(r[2], par)
            r[2] -= mis
            pose.append("%dx %s" % (mis, r[4]))
            libre = W - mis * larg
            # PIEGE corrige : sans ce remplissage, deux tasseaux gaspillaient
            # une feuille entiere. On garnit la largeur restante de la bande.
            for r2 in restes:
                if r2[2] <= 0 or r2 is r:
                    continue
                for l2, h2 in ((r2[0], r2[1]), (r2[1], r2[0])):
                    if h2 > h_bande or l2 > libre:
                        continue
                    k = min(r2[2], int(libre // l2))
                    if k > 0:
                        r2[2] -= k
                        libre -= k * l2
                        pose.append("%dx %s" % (k, r2[4]))
                    break
            y += h_bande
        if not pose:
            return {"feuilles": None, "detail": "une piece ne tient dans "
                    "aucune feuille %s" % feuille}
        detail.append("feuille %d : %s" % (feuilles, ", ".join(pose)))

    s_prod = sum(p.surface() for p in pieces)
    return {"feuilles": feuilles, "surface_produit": s_prod,
            "px_matiere": feuilles * px,
            "chute": 1.0 - s_prod / (feuilles * W * L / 1e6),
            "detail": detail}


def balayer_formats(pieces, saignee=6.0):
    """Le meme produit dans tous les formats de feuille courants.

    Sert a reponder a la question qui commande tout le cout matiere : quel
    format le fournisseur livre-t-il ? Le 5x5 baltique donne souvent moitie
    moins de produits par feuille que le 4x8.
    """
    out = []
    for nom, (W, L, px) in FEUILLES.items():
        r = par_feuille(pieces, (W, L, px), saignee)
        out.append({"format": nom, "surface_feuille": W * L / 1e6,
                    "n": r["n"], "px_feuille": px,
                    "px_produit": px / r["n"] if r["n"] else None,
                    "densite": r["densite"]})
    return sorted(out, key=lambda d: (d["px_produit"] is None,
                                      d["px_produit"] or 0))


def cout_direct(px_feuille, produits_par_feuille, minutes_machine,
                px_heure=75.0, quincaillerie=0.0, surface_finition=0.0,
                px_finition=3.5, autres=0.0):
    """Repartition du cout direct. Renvoie les postes tries.

    PIEGE : ne jamais chiffrer la matiere avec un taux d'imbrication
    forfaitaire. On achete des feuilles ENTIERES — seul un nombre entier de
    produits par feuille compte, et entre 2 et 3 il n'y a rien.
    """
    postes = {
        "matiere": px_feuille / max(1, produits_par_feuille),
        "usinage": minutes_machine / 60.0 * px_heure,
        "quincaillerie": quincaillerie,
        "finition": surface_finition * px_finition,
    }
    if autres:
        postes["autres"] = autres
    total = sum(postes.values())
    return {"postes": sorted(postes.items(), key=lambda t: -t[1]),
            "total": total,
            "parts": {k: (v / total if total else 0.0)
                      for k, v in postes.items()}}


# ---------------------------------------------------------------- bords
def _dist_segment(p, a, b):
    (px, pz), (ax, az), (bx, bz) = p, a, b
    dx, dz = bx - ax, bz - az
    n = dx * dx + dz * dz
    t = 0.0 if n == 0 else max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / n))
    return math.hypot(px - (ax + t * dx), pz - (az + t * dz))


def _dist_ouverture(p, o):
    """Distance au contour d'une ouverture rectangulaire a coins arrondis :
    (x0, x1, z0, z1, rayon)."""
    x0, x1, z0, z1, r = o
    r = min(r, (x1 - x0) / 2.0, (z1 - z0) / 2.0)
    px, pz = p
    cx = min(max(px, x0 + r), x1 - r)
    cz = min(max(pz, z0 + r), z1 - r)
    return abs(math.hypot(px - cx, pz - cz) - r)


def controle_bords(percages, contour, ouvertures=(), rayon=6.0, mini=12.0):
    """Bois restant autour de chaque percage.

    percages  : [(nom, x, z), ...]
    contour   : [(x, z), ...] polygone ferme de la piece
    ouvertures: [(x0, x1, z0, z1, rayon), ...]
    rayon     : rayon du plus GRAND diametre au point (lamure, pas le boulon)
    mini      : bois exige. Regle d'atelier : au moins 1,5 x le diametre du
                trou depuis son centre, soit ~12 mm autour d'une lamure O12.

    Renvoie (lignes, alertes).
    """
    lignes, alertes = [], []
    for nom, x, z in percages:
        dc = min(_dist_segment((x, z), contour[i], contour[(i + 1) % len(contour)])
                 for i in range(len(contour)))
        do = min([_dist_ouverture((x, z), o) for o in ouvertures] or [1e9])
        reste = min(dc, do) - rayon
        ligne = {"nom": nom, "x": x, "z": z, "contour": dc,
                 "ouverture": do, "bois": reste, "ok": reste >= mini}
        lignes.append(ligne)
        if not ligne["ok"]:
            alertes.append(ligne)
    return lignes, alertes


# ----------------------------------------------------------- epaisseur
EPAISSEURS = [("1/2 po", 12.7), ("5/8 po", 15.875), ("15 mm", 15.0),
              ("18 mm", 18.0), ("3/4 po", 19.05), ("21 mm", 21.0)]


def controle_epaisseur(ecrou_dia=10.2, rainure_prof=6.0, mini_paroi=3.5,
                       mini_fond=8.0):
    """Quelles epaisseurs de panneau acceptent la quincaillerie choisie.

    C'est presque toujours l'ECROU BARILLET qui decide, pas la resistance :
    un percage O10,2 dans un panneau de 15,875 ne laisse que 2,84 mm de bois
    de chaque cote. La parade est un ecrou O8, pas un panneau plus epais.
    """
    out = []
    for nom, e in EPAISSEURS:
        paroi = (e - ecrou_dia) / 2.0
        fond = e - rainure_prof
        out.append({"epaisseur": nom, "mm": e, "paroi_ecrou": paroi,
                    "fond_rainure": fond,
                    "ok": paroi >= mini_paroi and fond >= mini_fond})
    return out


def imbrication_gain(larg, biais, n=2):
    """Ce que l'imbrication tete-beche fait gagner sur n pieces identiques.

    Une paire retournee occupe 2*larg - biais. Le gain vaut exactement le
    biais par paire — verifie sur la tour : 185 mm par paire de flancs.
    """
    paires = n // 2
    return {"sans": n * larg, "avec": n * larg - paires * biais,
            "gain": paires * biais}
