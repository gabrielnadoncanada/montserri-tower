# Tour Petit Éveil — V0.3 (design gelé le 28 juillet 2026)

Source de vérité : `build_tower_V0-3.py` (paramétrique, contrôle métrologique
intégré) et `petit_eveil_tour_V0-3.blend`. Audit complet : `audit_V0-3.py`.

## Dimensions hors tout

| | |
|---|---|
| Profondeur | **460 mm** (maximum permis par l'imbrication tête-bêche) |
| Largeur | **400 mm** hors tout — 364 utile entre flancs |
| Hauteur | **880 mm** |
| Panneau | contreplaqué bouleau 18 mm (si 5/8" : écrou barillet Ø8 obligatoire) |
| Masse | 11,8 kg (9,2 bois + 2,26 acier + 0,3 hêtre), hors visserie |
| Colis à plat | ~900 × 480 × 110 mm, ~12,3 kg, ≈ 0,05 m³ |

## Configurations (sans démonter le bâti — chaque planche bute au fond de SA rainure)

| config | marche | plateau | montées | enfant cible |
|---|---|---|---|---|
| A | 260 | 440 | 260 puis 180 | ~80 cm (18–24 mois) |
| B | 210 | 380 | 210 puis 170 | ~90 cm |
| C | 160 | 320 | 160 puis 160 | ~100 cm (4 ans +) |

La marche monte AVEC le plateau (même geste de reconfiguration). 6 rainures
par flanc (160/210/260 av., 320/380/440 arr.), écart mini 50 mm, zéro conflit.

## Nomenclature

| rep | pièce | matière | dimensions | fixation |
|---|---|---|---|---|
| P01/P02 | flancs | cp 18 | 460 × 880, trapèze (sommet avant à x=185) | — |
| P03 | plateau | cp 18 | 275 × 376 (x 185–460) | rainure + 1 boulon/côté |
| P05 | marche | cp 18 | 110 × 376 (x 55–165) | rainure + 1 boulon/côté |
| P07 = P09 | dossier (z 758–868) et traverse basse (z 30–140) | cp 18 | **une seule référence × 2** : 110 × 364, perçages à 22 et 88 du bas, chant demi-rond | 2 boulons/côté |
| P06 | barre de préhension | hêtre Ø28 | L 364, axe (210, 854) | 1 boulon axial + goupille Ø4 |
| P08 | cale-pied | hêtre Ø28 | L 364, axe (79, 90) | 1 boulon axial + goupille Ø4 |
| P11 | lest | acier plat 8 mm | 100 × 360, vissé sous P05 | 4 vis à bois #8 |

Visserie : **16 × M6×35 six pans creux + 16 écrous barillets Ø10×12 + 4
goupilles acier Ø4×16 + 4 vis à bois**. Perçages par flanc : 12 (lamure Ø12,
prof. 2) + 2 trous borgnes de goupille Ø4,2×8.

## Décisions et justifications (historique du 28-07-2026)

1. **P06 planche → tourillon Ø28** : préhension (main 2–4 ans = 25–30 mm),
   monté au maximum (210, 854) — le montant avant incliné force le recul.
2. **P07 conservée en planche** : un tourillon monoboulon est une bielle, il
   ne contrevente pas (allongement 0,011 mm pour 3 mm de glissement). Chant
   passé en demi-rond intégral (profil extrudé — `bmesh.ops.bevel` allonge
   les pièces en Y, piège vérifié). Position finale 731–868 : couvre la
   hanche (le seul repère du corps sous 880) dans les 3 configs.
3. **Tourillon arrière supprimé** : personne ne s'y agrippe ; masse en haut
   côté comptoir = pire endroit pour le renversement.
4. **2 planches au lieu de 3** : la marche mobile suit le plateau, plafond
   440 au lieu de 360. Marche 55–165 : affleure le profil incliné dans les
   3 positions (à 40–190 elle sortait de 14,7 mm en porte-à-faux à 260).
5. **Largeur 460 → 400** : le concurrent fait 400 ; les épaules d'un enfant
   font 280. Multiplie toutes les pièces transversales.
6. **Nesting — la découverte clé** : le flanc est un trapèze ; deux flancs
   tête-bêche s'emboîtent (paire = 2D − 185). Seuil des 3 flancs/rangée à
   **460 mm**, pas 406 (erreur du rectangle englobant, corrigée après un
   aller-retour par 400). Hauteur 880 : à 900 les accessoires de 3 tours
   débordaient de 7 mm de la bande libre. **3 tours par feuille 4×8.**
   Marge de rangée : 13 mm — valider la saignée (6 mm supposés) avec l'usine.
7. **Congé arrière-bas R20 → R4** (défaut trouvé par Gabriel) : le coin est
   le pivot du basculement ; R20 le reculait à 440 et coûtait 4,4 N.
8. **Lest 2,26 kg sous la marche** : seul terme ouvert de l'équation de
   renversement (patin refusé, P07 fixe). Invisible, suit la marche, ~2 $.
9. **Goupilles anti-rotation Ø4 sur P06 et P08** : sans elles la barre tourne
   dès que le serrage flue (1,2 N·m retenus contre 1,26 appliqués). Décalées
   de 8 mm sous l'axe, 4 mm de hêtre en couverture.
10. **Un boulon par planche** : la rainure porte (0,08 MPa vs ~8 admissibles),
    le boulon retient. Doubler = 26 trous de la V0.1, refusé.
11. **Fentes avancées à 240–300 / 335–395** : le boulon bas de P07 n'avait
    que 3 mm de bois jusqu'à la fente (lamure Ø12 à 9 mm du bord).
12. **Plateau jusqu'à 460** : les 15 mm de rainure ouverte venaient de la
    version 3 planches, ils ne creusaient qu'un vide contre le comptoir.
13. **Plateau avancé à 185** (275 de profondeur) : vu de haut il restait
    40 mm de vide entre marche et plateau — conforme mais inutile. À 275 la
    bande d'accessoires fait 1191/1220, le nesting tient ; fermer à 165 le
    casserait. Vide résiduel : 20 mm.
14. **Rainures antidérapantes supprimées** de la marche et du plateau :
    ramasse-miettes en cuisine, invendable à l'entretien. Adhérence par la
    finition mate ; −1,9 min machine par tour.
15. **P07 et P09 unifiées** en une seule référence 110 × 364 à perçages
    communs : une pièce de moins à concevoir et fabriquer, confusion au
    montage impossible. 110 et non 130 : couvre la hanche, sort le vide
    P09→plateau de la config B de la zone 89–230 (242 mm), bande de nesting
    à 614/668. Patins de feutre (pas caoutchouc) recommandés : le frottement
    n'agit pas sur la bascule, le feutre garde la soupape du glissement.

## Audit de sécurité (audit_V0-3.py, 28-07-2026 — tout passe)

| contrôle | résultat |
|---|---|
| pivot au sol mesuré | x = 458 (congé R4) ✓ |
| basculement arrière, **pire cas** (dos au comptoir) | **A 36,2 N · B 38,9 · C 41,5** — concurrent V2 avec pattes ≈ 31 N |
| basculement avant / latéral (cfg A) | 53 N / 49 N |
| ouvertures (poignée 240×56, fentes 60×320) | hors zone 89–230 ✓ |
| vide plateau→dossier | 318–438 mm > 230 ✓ |
| sous-marche configs B/C | 192/142 mm — au sol, hors gabarit aire de jeu ; tout le marché a ça |
| montées | 160–260 mm, toutes admissibles |
| dossier vs hanche | couvre la hanche dans les 3 configs ✓ |
| distances perçage–bord | 0 sous la limite de 12 mm (`etude_distances_bord.py`) |
| pièces au contrôle métrologique | 9/9 OK |

Hypothèses : calculs statiques, enfant 11/14/17 kg, CdG à 0,58 h. Un
prototype et un essai de renversement réels restent obligatoires avant
production. Aucune norme canadienne dédiée ; vérifier la spécification ASTM
« learning towers » avant de vendre aux États-Unis. Finition : conformité
plomb (Règlement sur les revêtements) dans tous les cas.

## Coût (estimations)

| poste | Québec, unité | usine (Chine, série) |
|---|---|---|
| matière (3 tours/feuille) | 50 $ | ~11–16 $ |
| usinage | 23 $ | ~5–7 $ |
| quincaillerie + lest | 30 $ | ~3,50 $ |
| finition, MO, emballage | 7 $ | ~7–9 $ |
| **total** | **~110 $** | **~27–35 $ CAD sortie usine** |

Fret : ~1 200 colis/40'HQ (15 t < limite 26 t — le lest ne coûte rien en
fret), 6–10 $/tour rendu Montréal. **Landed ≈ 35–45 $.**

## À valider avec l'usine avant production

1. Format de feuille (tout le nesting suppose 1220 × 2440) et saignée réelle.
2. Épaisseur réelle (18 mm vs 5/8" → écrou Ø8 et rainure 16,3).
3. Gravure des repères de configuration A/B/C près des rainures (CAM, pas
   dans le modèle 3D).
4. Prototype + essai de renversement et de charge (30 kg mini annoncés).
