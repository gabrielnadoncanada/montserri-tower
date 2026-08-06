# Tour Petit Éveil — V0.4 — **DESIGN GELÉ le 5 août 2026**

Source de vérité : `build_tower_V0-4.py` (paramétrique, contrôle métrologique
intégré) et `petit_eveil_tour_V0-4.blend`. Audit complet : `audit_V0-4.py`.
Étude de la décision : `etudes/etude_marche_fixe.py`.

**La V0.3 reste valide et n'est pas détruite** (`SPECS_V0-3.md`,
`build_tower_V0-3.py`) : la V0.4 en dérive par **deux** décisions prises le
même jour — la marche fixe, puis le redessin du flanc.

## Décision 1 — le tourillon bas devient une marche fixe

Le tourillon bas avant **P08 est supprimé** et remplacé par une **marche
fixe en panneau**. C'était un rond de hêtre Ø28 à z = 90, vendu comme
cale-pied et utilisé comme première marche — au point qu'il avait fallu lui
poser une goupille anti-rotation *parce qu'on marche dessus*. 28 mm de giron,
rond, sous le pied d'un enfant de 18 mois : la goupille était l'aveu que la
pièce était mal choisie.

Quatre conséquences, toutes chiffrées et vérifiées :

1. **La marche mobile remonte** de 160/210/260 à **180/230/280**. À 160 elle
   ne serait plus qu'à 70 mm au-dessus de la marche fixe, sous le minimum de
   85. Le pas de 50 mm entre rainures interdit les positions intermédiaires.
   → **la montée maximale tombe de 260 à 190 mm.** C'est le vrai gain de la
   V0.4 : 260 mm était assumé comme « le concurrent le fait », pas comme un
   bon chiffre pour un enfant de 18 mois.
2. **La poignée basse entrait en collision** avec la rainure de la marche
   fixe, qui s'arrête à x = 130 : la poignée est un stade de rayon 28 dont le
   bord le plus avancé tombait exactement là, et la rainure débouchait dans le
   trou de main. Corrigé d'abord en la reculant à 150, puis rendu sans objet
   par la décision 2 — elle est supprimée.
3. **Le lest passe sous la marche fixe.** Son centre recule de x = 110 à 78
   (plus loin du pivot arrière), il n'est plus jamais manipulé, et la marche
   à déplacer perd 2,26 kg.
4. **Le nesting à 3 tours par feuille tombe.** Les accessoires de 3 tours
   demandent 735 mm de bande libre, il y en a 668. Voir plus bas.

## Décision 2 — le flanc est redessiné

**Deux dangers, deux règles.** Elles ne se remplacent pas, il faut les deux.
Études : `etudes/etude_flanc_ouvertures.py` et `etudes/etude_passage_membre.py`.

**Règle 1 — la jambe qui sort.** Photo d'un concurrent (05-08-2026) : l'enfant
est debout sur le plateau et passe la jambe à travers la grande ouverture
latérale. C'est le danger le plus grave, il vient de **l'intérieur**, et seule
la **dimension** le corrige : plus petite cote **≤ 45 mm**. Un pied de
tout-petit fait 55 de large et 45 d'épaisseur ; s'il n'entre pas, la jambe ne
suit pas.

**Règle 2 — l'échelle extérieure.** Le panneau ne fait que 18 mm : toute
ouverture à bord bas est un barreau. Ce qui protège n'est pas la forme mais
**l'absence de première prise** — sans rien sous 400 mm, la montée ne démarre
pas.

### Ce que ça change

| ouverture | V0.3 | V0.4 |
|---|---|---|
| poignée basse | 250 × 56, z 52–108 | **supprimée** — 56 > 48, la jambe passait, et c'était la prise de départ |
| 2 fentes | 60 × 320, z 500–820 | **3 fentes de 32 × 230**, z 490–720 |
| arche | — | **240 × 85** dans le chant bas, x 150–390 |
| poignée haute | — | **220 × 40**, x 195–415, z 780–820 |

**L'arche est la pièce maîtresse.** Ouverte sur le sol, elle n'a pas de bord
bas : on ne peut pas s'y tenir. Elle donne des pieds à la tour, casse la masse
du panneau, et **supprime la seule prise de démarrage** — ce qui autorise
ensuite des ouvertures en haut. 85 mm et non 110 : au-delà, le vide sol/arche
entrerait dans la zone de piégeage 89–230.

**Ce n'était pas la fente qui était fautive, c'était sa largeur.** À 32 mm :
le pied n'entre pas (avant-pied 52–65), la jambe ne passe pas (cheville
48–58), le bras s'arrête au poignet (avant-bras 42–50).

**Ce qu'il ne faut jamais « embellir »** : les bouts des fentes sont des
**demi-ronds R16**. Une pointe — goutte, feuille, losange — balaierait toutes
les largeurs de 32 à 0 et traverserait la bande de coincement de doigt
9,5–25,4 mm. Un doigt s'arrête au contact d'un arc et ressort ; il se coince
dans un coin.

**Risque résiduel assumé** : à 32 mm le poignet d'un petit (26–32 mm) passe de
justesse et peut se coincer s'il tourne. La poignée haute de 40 mm fait de
même — c'est sa fonction. Il n'existe aucune largeur sans risque : bloquer la
jambe demande < 48 mm, empêcher la main d'entrer demande < 18 mm, rester hors
de la bande doigt demande > 25,4 mm. Les deux dernières sont incompatibles.
C'est un danger de pleurs, pas de chute.

### Contraintes de position

| | |
|---|---|
| arche x 150–390 | fond de rainure de la marche fixe à 130 (20 mm de bois) ; lamure Ø12 du boulon bas de P09 de 423 à 435 |
| fentes x 222–388 | 70 mm du montant avant à leur sommet, 72 mm du chant arrière, 35 mm de bois entre fentes |
| fentes z 490–720 | rien en dessous une fois la poignée basse partie : la montée extérieure ne peut pas démarrer |
| poignée x 195–415, z 780–820 | 18 mm de la lamure du boulon bas de P07, 22 mm du montant avant, 60 mm du chant supérieur |

**La composition tient sur trois égalités**, et c'est ce qui la rend lisible
plutôt que subie : fentes et poignée partagent le même axe (x = 305) et la
même emprise centrée ; l'écart fentes→poignée égale la marge poignée→chant
supérieur (60 mm).

**Erreur corrigée avant le gel** — une première version traitait les lamures
de boulon comme des zones d'exclusion sur *toute la hauteur* du flanc. Une
lamure Ø12 profondeur 2 est un **point** : celle de P06 est à (210, 854),
celles de P07 à (439, 780) et (439, 846). Entre z 490 et 780, x = 210 est
libre. Le dessin était comprimé dans un terrain qui n'était pas occupé :
fentes poussées à l'arrière (centre 325) et poignée coincée à 28 mm du chant.

La poignée haute sert à porter : mains au sommet, la tour pend sous les mains
au lieu de basculer comme avec la seule poignée basse.

## Décision 3 — le dos reste ouvert (étudiée puis écartée)

Un panneau de dos amovible a été chiffré et modélisé (`etudes/etude_dos_ferme.py`,
`OVERRIDE={"dos_ferme": True}` dans le build, inactif). **Écarté.**

Le vide plateau→dossier (318 à 438 mm) n'est pas un dos ouvert par lequel on
sort : **P07 est déjà un garde-corps à hauteur de hanche** (758–868, hanche à
840–856). Un enfant qui recule s'arrête sur la planche. Utiliser le vide
demande de s'accroupir délibérément, et la chute est de 320 à 440 mm sur les
pieds.

Le prix, lui, était réel : +15 % de matière, +1,7 kg, plateau ramené de 275 à
245 mm, 4 boulons et une étape de notice — sans toucher au risque n°1 du
produit, le basculement.

**Ce qui renverserait la décision** : vouloir vendre la tour comme utilisable
**loin du comptoir** (plateau de jeu, théâtre). C'est une décision de
positionnement, pas un calcul de sécurité.

Deux pièges relevés au passage et consignés dans l'étude :
1. Une fermeture **partielle** (une barre) passe l'audit **sans rien fermer** :
   elle n'est conforme que grâce au grand vide qu'elle laisse.
2. Un panneau descendu à 320 créait un vide de 180 mm avec P09 — en pleine
   zone 89–230. La bonne cote était 375.

## Dimensions hors tout

| | |
|---|---|
| Profondeur | **460 mm** |
| Largeur | **400 mm** hors tout — 364 utile entre flancs |
| Hauteur | **880 mm** |
| Panneau | contreplaqué bouleau 18 mm (si 5/8" : écrou barillet Ø8 obligatoire) |
| Masse | **12,1 kg** (9,64 contreplaqué + 2,26 acier + 0,16 hêtre), hors visserie |
| Colis à plat | ~900 × 480 × 115 mm, ~12,6 kg |

## Configurations

| config | marche fixe | marche mobile | plateau | montées | enfant cible |
|---|---|---|---|---|---|
| A | 90 | 280 | 440 | **90 + 190 + 160** | ~80 cm (18–24 mois) |
| B | 90 | 230 | 380 | **90 + 140 + 150** | ~90 cm |
| C | 90 | 180 | 320 | **90 + 90 + 140** | ~100 cm (4 ans +) |

La marche mobile monte AVEC le plateau (même geste). **7 rainures par flanc** :
colonne avant 90 / 180 / 230 / 280 (écart mini 50 mm), colonne arrière
320 / 380 / 440 (écart mini 60 mm). Les deux colonnes ne partagent aucun x,
elles peuvent se croiser en hauteur — le contrôle d'écart se fait **par
colonne**, pas sur les 7 niveaux mélangés (sinon il lit 40 mm et croit à une
règle violée).

## Nomenclature

| rep | pièce | matière | dimensions | fixation |
|---|---|---|---|---|
| P01/P02 | flancs | cp 18 | 460 × 880, trapèze (sommet avant à x=185) | — |
| P03 | plateau | cp 18 | 275 × 376 (x 185–460) | rainure + 1 boulon/côté |
| P05 | marche | cp 18 | **une seule référence × 2** : 105 × 376, boulon au centre (52,5 du nez) | rainure + 1 boulon/côté |
| P05 (fixe) | — | — | montée à 90, x 25–130 | une seule rainure existe |
| P05 (mobile) | — | — | montée à 180/230/280, x 60–165 | trois rainures |
| P07 = P09 | dossier (z 758–868) et traverse basse (z 30–140) | cp 18 | **une seule référence × 2** : 110 × 364, perçages à 22 et 88 du bas, chant demi-rond | 2 boulons/côté |
| P06 | barre de préhension | hêtre Ø28 | L 364, axe (210, 854) | 1 boulon axial + goupille Ø4 |
| P11 | lest | acier plat 8 mm | 100 × 360, vissé sous la marche fixe (x 28–128) | 4 vis à bois #8 |

**4 références de panneau pour 6 panneaux.** Les deux marches sont
rigoureusement la même pièce — le script le contrôle au lieu de l'affirmer :
même profondeur (105,0), même position de boulon (52,5 du nez). C'est la
rainure du flanc qui est décalée de 35 mm, pas la pièce, et c'est ce décalage
qui donne le giron entre les deux marches.

Visserie : **16 × M6×35 six pans creux + 16 écrous barillets Ø10×12 +
2 goupilles acier Ø4×16 + 4 vis à bois** (V0.3 : 4 goupilles). Perçages par
flanc : **12** (lamure Ø12, prof. 2) + **1** trou borgne de goupille Ø4,2×8 —
identiques à la V0.3 en nombre.

## Finition des chants — R2

Inchangée (voir `SPECS_V0-3.md`). La marche fixe est un panneau : elle suit la
règle R2 comme les autres, et son nez est une arête que l'enfant touche du
pied — à contrôler à la réception.

Le lest acier (P11) et le tourillon hêtre (P06) restent hors de cette règle :
casse d'arête 0,5 mm pour le lest, 0,4 mm en bout de tourillon.

## Géométrie de l'escalier

Le montant avant est incliné à 78,1° : le nez d'une marche qui affleure le
profil recule de 0,21 mm par mm de montée. **Un escalier n'est pas possible
ici, c'est une échelle** — comme sur tout le marché. On ne peut donc pas
demander un giron de gabarit ; on peut seulement le mesurer.

| de → à | montée (cfg A) | giron |
|---|---|---|
| marche fixe → marche mobile | 190 | 35 mm |
| marche mobile → plateau | 160 | 125 mm |

Le nez de la marche fixe est à x = 25 alors que le bord avant du flanc y est à
18,9 : **retrait de 6,1 mm, elle ne déborde jamais du profil**. Le nez de la
marche mobile est à 60 pour la même raison, à sa position haute (280) le bord
du flanc est à 58,9.

## Audit de sécurité (audit_V0-4.py, 05-08-2026 — tout passe)

| contrôle | résultat | V0.3 |
|---|---|---|
| pivot au sol mesuré | x = 458 (congé R4) ✓ | 458 |
| basculement arrière, **pire cas** | **A 37,7 N · B 40,3 · C 43,0** | 36,2 / 38,9 / 41,5 (**+1,5 N**) |
| basculement avant / latéral contre un flanc (cfg A) | 53 N / **36,9 N** | 53 / 49 (latéral faux, enfant centré) |
| ouvertures (arche 240×85, 3 fentes 32×260, poignée 160×40) | hors zone 89–230 ✓, aucune ne passe le pied ✓ | ✓ |
| vide plateau→dossier | 318–438 mm > 230 ✓ | ✓ |
| sol → sous marche fixe | **72 mm** — hors zone dans les 3 configs ✓ | n'existait pas |
| marche fixe → marche mobile | 172 / 122 / 72 mm | 242 / 192 / 142 |
| montées | **90–190 mm**, toutes admissibles | 160–260 |
| dossier vs hanche | couvre la hanche dans les 3 configs ✓ | ✓ |
| pièces au contrôle métrologique | 9/9 OK (configs A et C vérifiées) | 9/9 |

**Le vide entre les deux marches reste dans la zone 89–230 en configs A et B**
(172 et 122 mm). C'est le même constat qu'en V0.3, où le vide sol→marche
faisait 242/192/142 mm : un tunnel traversant d'avant en arrière, au sol, donc
pas une ouverture bornée au sens du critère de piégeage. La V0.4 ne dégrade
rien — elle ramène le pire cas de 242 à 172 mm et sort la config C de la zone.

Le gain de +3,3 N au basculement vient de trois choses : le recul du lest
(x 110 → 78), les 0,48 kg de contreplaqué de la marche fixe ajoutés bas et à
l'avant, et surtout les **0,75 kg rendus par la suppression des deux fentes**.
Les flancs pleins sont du lest gratuit — c'était déjà la conclusion de
`etude_espace_solutions.py` en V0.3.

Hypothèses inchangées : calculs statiques, enfant 11/14/17 kg, CdG à 0,58 h.
**Un prototype et un essai de renversement réels restent obligatoires avant
production.** Aucune norme canadienne dédiée ; vérifier la spécification ASTM
« learning towers » avant de vendre aux États-Unis.

## Charge admissible et basculement (etudes/etude_charge_tour.py, 05-08-2026)

### Ce que le bois encaisse

Poutre sur 364 mm de portée, charge ponctuelle au milieu (un seul pied),
rainures supposées simplement appuyées — l'encastrement partiel qu'elles
donnent réellement est de la marge non comptée.

| planche | largeur participante | rupture | admissible (÷4) | flèche 1,8 mm |
|---|---|---|---|---|
| plateau 275 × 376 | pied seul (100 mm) | 284 kg | 71 kg | 74 kg |
| plateau 275 × 376 | pleine | 782 kg | 195 kg | 205 kg |
| marche 105 × 376 | pied seul (100 mm) | 284 kg | 71 kg | 74 kg |
| marche 105 × 376 | pleine | 299 kg | 75 kg | 78 kg |

**Charge à annoncer : 70 kg.** La pièce critique est la **marche**, pas le
plateau — c'est la section la plus faible. Le cisaillement roulant (≥ 734 kg)
et le matage au fond de rainure (≥ 1 284 kg) ne sont jamais atteints : la
flexion gouverne partout.

**Ces chiffres supposent le fil de face parallèle à la portée** — dans le plan
de découpe, la cote 376 est posée le long des 2440 mm de la feuille. Si l'usine
tourne les planches de 90° pour gagner de la matière, **retirer ~30 %**. À
écrire dans le dossier de fabrication, pas seulement ici.

### Renversement sous poids seul : impossible

Aucune position atteignable ne renverse la tour par le poids seul, quelle que
soit la masse — même 80 kg au bord arrière du plateau laissent 27 mm de marge
sur l'arête d'appui. **Le renversement demande toujours une composante
horizontale** : se pencher, tirer sur le comptoir, être poussé.

### Force horizontale de basculement (N, à hauteur du CdG de l'occupant)

Positions les plus défavorables : talons au dossier (x=380) pour l'arrière,
orteils au nez du plateau (x=230) pour l'avant, **corps contre un flanc
(y=90)** pour le latéral.

| occupant | direction | cfg A | cfg B | cfg C |
|---|---|---|---|---|
| enfant 11 kg | arrière | 39,5 | 42,3 | 45,5 |
| | avant | 54,3 | 58,2 | 62,6 |
| | **côté** | **38,5** | 41,3 | 44,4 |
| enfant 17 kg | arrière | 39,5 | 42,0 | 44,8 |
| | avant | 59,9 | 63,7 | 67,9 |
| | côté | 39,4 | 41,8 | 44,6 |
| adulte 80 kg | arrière | 60,8 | 63,4 | 66,3 |
| | avant | 128,8 | 134,4 | 140,4 |
| | côté | 65,8 | 68,6 | 71,7 |

**La configuration A est le pire cas dans toutes les directions** (plateau le
plus haut). Plus l'occupant est lourd, plus la force nécessaire monte — son
poids devient du lest — mais moins il a besoin de se déplacer loin :

| occupant | déplacement du CdG au-delà de l'arête, arrière | sur le côté |
|---|---|---|
| enfant 11 kg | 253 mm | 232 mm |
| enfant 17 kg | 164 mm | 151 mm |
| adulte 80 kg | 35 mm | 32 mm |

### Défaut trouvé dans l'audit V0.3, corrigé le 05-08

L'audit calculait le basculement latéral avec **l'enfant centré** (bras de
levier 200 mm), c'est-à-dire la position la plus *favorable* — il annonçait
50 N et concluait « l'arrière est le cas dur ». Debout contre un flanc, le
levier tombe à ~150 mm et le latéral descend à **38,5 N** : c'est le cas le
plus dur pour un enfant léger, pas l'arrière. `audit_V0-4.py` est corrigé et
affiche désormais les deux positions.

L'écart reste modeste (38,5 contre 39,5 N) et rien ne passe sous le seuil de 30 N,
mais la conclusion affichée était fausse.

## Sens du fil — à imposer au dossier de fabrication

Le contreplaqué n'est pas isotrope : les plis extérieurs (le « fil de face »)
donnent une direction forte et une direction faible. Sur une feuille
1220 × 2440, le fil de face suit les 2440.

| | fil ∥ à la portée | fil ⟂ |
|---|---|---|
| résistance en flexion | 47 MPa | ~34 MPa |
| module d'élasticité | 8300 MPa | ~5700 MPa |

**La marche et le plateau portent sur les 364 mm entre flancs.** Leur cote de
376 mm est celle qui travaille, et dans le plan de découpe elle est posée le
long des 2440 — donc **fil parallèle à la portée, direction forte**. C'est
l'hypothèse de tous les chiffres de charge ci-dessus.

**Le risque est industriel, pas géométrique.** L'optimiseur de nesting de
l'usine pivotera les pièces de 90° pour gagner de la matière : elles font
toujours 105 × 376, elles rentrent, rien dans un DXF ne l'interdit. Mais la
portée passe alors en travers du fil :

| | fil imposé | pièce pivotée |
|---|---|---|
| charge admissible | 70 kg | **~50 kg** |
| flèche perceptible | 78 kg | **~54 kg** |

Environ **−30 % sans qu'aucune cote n'ait changé**. Ça ne se voit pas sur un
plan ; ça se découvre sur un prototype qui plie.

**À écrire au dossier** : flèche de sens du fil sur chaque pièce, et la mention
**« sens du fil imposé sur P03 et P05 — ne pas pivoter au nesting »**. C'est
aussi une exigence d'aspect : deux marches identiques dont le fil ne court pas
dans le même sens, ça se voit sur une photo produit.

## Nesting — ce que coûte la pièce en plus

Feuille 1220 × 2440, saignée 6 mm. Les flancs sont inchangés : 2 rangées de
886 mm, 3 flancs par rangée (paire tête-bêche 741 + 1 seul 466 = 1207/1220,
marge 13 mm) → 6 flancs = 3 tours, et **668 mm de bande libre**.

| | bande demandée par les accessoires de 3 tours |
|---|---|
| V0.3 | 629 mm — **tient**, marge +39 |
| V0.4 | **735 mm — ne tient pas**, manque 67 |

La 6ᵉ planche ajoute une bande de 111 mm et il n'y avait que 39 mm de marge.
**Ce n'est pas la perte de la 3ᵉ tour** : sur un lot, on mélange les feuilles —
une feuille d'accessoires seuls (9,96 tours) pour 36 feuilles à 2 rangées de
flancs. Rendement : **2,92 tour/feuille au lieu de 3,00, soit +2,7 % de
matière**, ≈ +0,36 $ sortie usine. Le tourillon de hêtre supprimé (~0,60 $) et
les 2 goupilles (~0,10 $) le paient. **Coût net proche de zéro.**

À valider avec l'usine : ce mélange de plans de découpe suppose une CN qui
accepte plusieurs schémas dans un même lot. C'est standard, mais c'est une
contrainte de planification qui n'existait pas en V0.3.

## Coût (estimations, inchangées à ±1 $)

| poste | Québec, unité | usine (Chine, série) |
|---|---|---|
| matière (2,92 tours/feuille) | 51 $ | ~11–17 $ |
| usinage (1 rainure de plus, ~0,4 min) | 23 $ | ~5–7 $ |
| quincaillerie + lest (−1 tourillon, −2 goupilles) | 29 $ | ~3,20 $ |
| finition, MO, emballage | 7 $ | ~7–9 $ |
| **total** | **~110 $** | **~27–36 $ CAD sortie usine** |

## À faire avant de geler la V0.4

1. **Prototype et essai de renversement réels** (comme en V0.3).
2. Valider avec l'usine le mélange de plans de découpe et la saignée réelle.
3. **Refaire les visuels de la tour** : les packshots, les animations
   (`anim_tour/`, `anim_eclate/`) et la fiche boutique montrent tous la V0.3
   avec son tourillon bas et sa marche à 260. Ils sont périmés.
4. Gravure des repères de configuration A/B/C près des rainures (CAM).
5. Décider du traitement du lest : sous la marche fixe il est visible de face
   à hauteur de cheville. Il l'était déjà en V0.3 sous la marche mobile, mais
   plus haut donc moins dans l'axe du regard sur une photo produit.
