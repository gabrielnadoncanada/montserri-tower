# Lit d'enfant à barreaux — V0.4

**État : étude de faisabilité, 29 juillet 2026. Pas un design gelé.**

Deuxième module construit sur l'architecture générique (`fab_kit` + `module.py`),
d'après une photo de référence. Sert aussi de test du système.

Source de vérité : `module_lit.py` (les cotes), `build_lit.py` (la géométrie),
`audit_lit.py` (le réglementaire), `lit_enfant_V0-4.blend`.

**V0.2** : trois hauteurs de sommier réelles, usinées — demande du patron, on ne
veut pas se pencher au fond du lit pour prendre un nouveau-né.
**V0.3** : correction d'une erreur de lecture du règlement de ma part, qui avait
fait grossir le lit de 12 cm pour rien. Position haute alignée sur le meilleur
du marché.
**V0.4** : **conversion en lit bambin, sans aucune pièce à ranger ailleurs.**

## ⚠ Produit réglementé

Contrairement à la tour d'apprentissage, **un lit d'enfant est réglementé au
Canada** : [Règlement sur les lits d'enfant, berceaux et
moïses](https://laws-lois.justice.gc.ca/fra/reglements/DORS-2016-152/TexteComplet.html)
(DORS/2016-152), qui renvoie à ASTM F1169. Les cotes ci-dessous ne sont pas
des préférences esthétiques, ce sont des conditions de mise en marché.

### Le datum des articles 25 et 26 — l'erreur à ne pas refaire

> art. 25 — support en position la plus **basse** : le dessus du côté fixe est
> au moins **660 mm** plus haut que la **face supérieure du support**.
> art. 26 — support en position la plus **haute** : au moins **230 mm**, même
> datum.

**Le datum est le support de matelas, pas le dessus du matelas.** J'avais mesuré
depuis le matelas, soit 130 mm de trop, et c'est sur cette base que la hauteur
était passée de 880 à 1000 mm. 12 cm de hauteur, 0,5 m² de panneau et 4 kg
avaient été ajoutés sans aucune raison réglementaire. Corrigé en V0.3 ;
`audit_lit.py` porte l'avertissement en tête de fichier.

Ce qui a mis la puce à l'oreille : les cotes publiées de Coco Village
(barrière 876 mm, sommier haut à 559 mm) étaient impossibles sous mon critère.

## Dimensions

| | |
|---|---|
| Hors tout | **1382 × 772 × 880 mm** |
| Intérieur | 1346 × 736 (matelas 1321 × 711, jeu 12,5 mm/côté) |
| Panneau | contreplaqué bouleau 18 mm |
| Masse | **42,0 kg** (bois seul) |
| Support de matelas | **3 hauteurs : 550 / 375 / 200 mm** |
| Barreaux | 32 mm de large — **8 par tête** (jeu 53,3), **15 par côté** (jeu 54,1) |
| Garde au sol | 112 mm sur les côtés longs, 150 sous l'arche des têtes |

## Les trois hauteurs

| position | support | côté au-dessus du support | seuil légal | au-dessus du matelas | usage |
|---|---|---|---|---|---|
| Haute | 550 mm | **330 mm** | 230 | 200 mm | nouveau-né, on le soulève plusieurs fois par nuit |
| Moyenne | 375 mm | **505 mm** | 230 | 375 mm | il s'assoit seul |
| Basse | 200 mm | **680 mm** | **660** | 550 mm | il se met debout et se hisse |

Écart de 175 mm entre positions, ce qui laisse **105 mm de bois** entre deux
appuis consécutifs.

**La position haute à 550 mm est celle du meilleur du marché** — Coco Village
est à 559 — et c'est exactement le confort demandé. Elle ne laisse que 200 mm
au-dessus du matelas : légalement conforme (le critère porte sur le support), et
comparable au marché (217 mm chez Coco Village), mais **elle est réservée au
nourrisson qui ne s'assoit pas encore**. La notice doit le dire sans ambiguïté.

La contrainte qui fixe tout, c'est la position basse : 680 mm pour 660 exigés,
soit **20 mm de marge**. C'est elle qui interdit de descendre sous 880 mm de
hauteur hors tout.

## Comment le réglage fonctionne

Le sommier est un **cadre indépendant** : deux longerons sur chant qui portent
les 12 lattes. Le cadre est **boulonné contre la face intérieure des têtes**,
qui portent les trois hauteurs de perçage. Seul le cadre se déplace ; les
panneaux ne sont jamais usinés chez le client.

Deux boulons par coin, jamais un seul — un boulon unique laisse le longeron
pivoter.

**Ce n'est pas une feuillure**, et c'est délibéré : une feuillure de 12 mm dans
un panneau de 18 ne laisse que 6 mm de bois sous la charge de l'enfant. Le
boulonnage fait travailler le bois en compression locale sur un écrou
métallique — 6,5 × 18 mm à 30 MPa donnent 3 500 N par boulon, contre 375 N
réellement demandés (enfant + matelas, répartis sur 4 coins).

Longeron **sur chant** et non à plat : à 70 mm de hauteur utile il fléchit
1,5 mm sous 150 N au centre d'une portée de 1 346 mm, contre 8 mm à plat.

## La conversion en lit bambin

**Le côté long n'est pas un panneau, c'en est deux, superposés dès l'origine.**

- **La barrière (P03/P04)**, de 112 à 520 mm, **ne se démonte jamais**. C'est
  elle qui retient le bambin une fois le lit converti.
- **Le panneau haut (P07/P08)**, de 520 à 880 mm, se retire.

Une fois retiré, le panneau haut **se reboulonne à plat contre la face
extérieure de la barrière**, sur quatre inserts M6 percés d'avance, avec ses
propres boulons. Il ne quitte jamais le lit : rien à ranger dans un placard,
rien à racheter, rien qui se perde. Les inserts sont percés dans **les deux**
barrières — le client convertit du côté qu'il veut selon la place du lit.

Barrière résultante : **190 mm au-dessus du couchage**, pour 127 exigés par
ASTM F1821 / 16 CFR 1217.

### Ce qu'on n'a pas fait, et pourquoi

Le côté d'accès — partie haute mobile — est **permis** par l'article 7. Mais
l'article 27 impose alors *« un mécanisme qui s'enclenche ou se verrouille
automatiquement et qui nécessite l'exécution simultanée de deux opérations
distinctes délibérées pour se déclencher »*. C'est exactement le mécanisme qui
a fait rappeler les lits à côté abaissable dans toute l'Amérique du Nord. Nos
deux panneaux sont fixes et boulonnés : aucune pièce mobile dans la zone de
retenue.

### La ceinture

Une rangée de barreaux continue serait coupée en deux par le joint. On ménage
donc une **bande pleine de 490 à 550 mm**, avec 30 mm de bois de chaque côté du
joint, et on répartit les fentes de part et d'autre. Les têtes portent la même
ceinture, sinon elle se lit comme un accident plutôt que comme un parti pris.
Elle est affleurante, dans l'épaisseur du panneau : ce n'est pas un appui pour
escalader.

**6 goujons Ø8 × 30** dans le joint alignent les deux panneaux et reprennent le
cisaillement sous poussée latérale. Le joint ne porte aucune charge verticale :
chaque panneau est tenu indépendamment par 4 boulons dans les têtes.

### ⚠ Le risque qui reste, et qui ne peut pas se régler par une pièce

Rien n'empêche physiquement de retirer le panneau haut **en laissant le sommier
en position haute** : le matelas (à 680) déborderait alors la barrière (520).
Aucune pièce ne peut l'interdire.

**Un avertissement gravé dans le bois est donc obligatoire**, sur la face
intérieure des têtes, à côté des perçages MOYEN et HAUT : *« sommier en position
basse avant de retirer le panneau »*. Gravé, pas imprimé — une notice se perd,
et c'est précisément le scénario. La CNC le fait sans surcoût.

## Nomenclature

| rep | pièce | dimensions | qté |
|---|---|---|---|
| P01/P02 | panneaux de tête, arche et pieds intégrés au profil | 772 × 880 | 2 |
| P03/P04 | **barrière de côté** — ne se démonte jamais | 1346 × 408 | 2 |
| P07/P08 | **panneau haut de côté** — se retire à la conversion | 1346 × 360 | 2 |
| P05 | longerons de cadre, sur chant | 70 × 1346 | 2 |
| P06 | lattes de sommier | 70 × 736 | 12 |

24 boulons M6×45 + 24 écrous barillets — 16 pour l'assemblage tête/côté (les
deux panneaux de chaque côté sont tenus séparément), 8 pour le cadre de
sommier. **6 goujons Ø8 × 30** au joint. **4 inserts M6** de rangement.

**16 cache-trous Ø12.** À une hauteur donnée, 16 des 24 perçages restent
ouverts, et un doigt d'enfant entre dans un trou de 6,5 mm. Tous les lits
réglables du marché livrent ces bouchons : ce n'est pas de la finition.

**Matelas acheté, non fabriqué.**

## Audit réglementaire (`audit_lit.py` — passe sur les critères vérifiés)

| contrôle | résultat |
|---|---|
| gabarit 60 × 100 × 100 ne passe nulle part | jeux de 53,3 et 54,1 mm ✓ |
| jeu réparti uniformément | tous les écarts égaux, aucun écart en bout ✓ |
| art. 25 — côté / support, position basse | 680 mm (≥ 660) ✓ |
| art. 26 — côté / support, position moyenne | 505 mm (≥ 230) ✓ |
| art. 26 — côté / support, position haute | 330 mm (≥ 230) ✓ |
| art. 25 — dessous du côté sous le support | 112 < 200 ✓ |
| ASTM F1821 — barrière du lit bambin | 190 mm (≥ 127) ✓ |
| bois de part et d'autre du joint des panneaux | 30 mm ✓ |
| conversion en position basse : matelas sous le joint | 330 < 520 ✓ |
| bois entre deux appuis de sommier | 105 mm ✓ |
| jeu autour du matelas | 12,5 mm/côté (≤ 30) ✓ |
| surface de couchage | 9 392 cm² (> 5 500 → c'est bien un lit d'enfant) ✓ |
| distance au bord des 24 perçages | mini 21 mm au contour, 44 à l'ouverture ✓ |
| contrôle métrologique | 4/4 panneaux ✓ |

## Décisions prises (et pourquoi)

1. **Hauteur 880 mm** — et non 1000. Voir l'erreur de datum plus haut. La
   position basse ne laisse que 20 mm de marge sur les 660 exigés : c'est elle
   qui fixe la hauteur, pas l'esthétique.
2. **Le jeu des barreaux se répartit, il ne se choisit pas.** En fixant le pas
   à l'avance, il restait 80 mm en bout de rangée — un gabarit de 60 y
   passait. On calcule le nombre de barreaux, le jeu en découle.
3. **Sommier à lattes, pas en panneau plein** : un support de 1346 × 736
   monopolise une feuille entière, soit 150 $ de matière pour une pièce qu'on
   ne voit jamais.
4. **L'arche des pieds fait partie du profil** du panneau (polygone filleté,
   congés R45/R60). La découper au booléen avec des boîtes et des cylindres
   donnait une forme bâtarde.
5. **Marges de barreaux 90/85 mm** : à 40/55 les fentes affleuraient les
   bords, et la bande supérieure — celle qui reprend l'effort quand l'enfant
   se hisse — était trop fine.
6. **Cadre boulonné, pas de feuillure** — 6 mm de bois résiduel autrement, et
   sur la tête de droite la feuillure serait tombée dans la face extérieure.
7. **Tout ce qui n'est pas le cadre est calé sur la position BASSE.** Panneaux,
   fentes de barreaux et perçages d'assemblage sont usinés une seule fois :
   leurs cotes ne peuvent pas dépendre de la hauteur choisie, sinon on fabrique
   trois lits différents au lieu d'un lit réglable. Le générateur faisait cette
   erreur sur cinq cotes, plus un `940.0` en dur qui tombait hors du panneau
   dès que la hauteur changeait.
8. **Le côté long descend à 112 mm** = dessous du longeron en position basse.
   Rien ne dépasse sous le bord du côté, à aucune des trois hauteurs, et le
   dessous du côté passe bien sous le support comme l'exige l'article 25.
9. **Le côté long est en deux panneaux** (V0.4), pas un seul : c'est ce qui
   permet la conversion sans pièce orpheline. Coût : +8 boulons, +6 goujons,
   +4 inserts, soit **+10 $ de coût direct** pour la feature dominante du
   marché.
10. **Position haute à 550 et non 480** : c'est le confort demandé, et le marché
   y est déjà. Conforme avec 100 mm de marge.

## Fabricabilité (`python fabricabilite.py module_lit`)

**2 feuilles 4 × 8 par lit**, 29 % de chute, ~300 $ de matière au détail
québécois — de l'ordre de 60–70 $ en usine. **Scinder le côté long en deux n'a
rien coûté en matière** : les deux barrières tiennent dans la première feuille,
le calepinage s'en trouve même mieux rangé.

**Le passage de 1000 à 880 mm ne fait pas gagner de feuille** : 4,23 m² au lieu
de 4,74, mais il fallait déjà deux feuilles et il en faut toujours deux. Le
gain réel est de **4 kg sur le transport**, pas un dollar de matière. Les
1,7 m² de chute sont en revanche de quoi tailler une barrière de conversion
sans acheter de panneau (voir ci-dessous).

Coût direct au détail québécois : **433 $**. Répartition : matière 69 %,
usinage 15 %, quincaillerie 11 %, finition 5 %.

## Ce que fait le marché et que nous n'avons pas

Relevé le 29-07-2026 sur Coco Village, IKEA (Sundvik, Gulliver), Babyletto,
Namesake, Delta, Graco.

1. ~~La conversion en lit bambin~~ — **faite en V0.4**, et mieux que chez eux :
   personne d'autre ne range la pièce retirée sur le lit. Chez tous les
   concurrents, le côté démonté part au sous-sol et la barrière de conversion
   est souvent vendue à part.
2. **4 hauteurs de sommier** chez Babyletto, Namesake et Delta ; 2 seulement
   chez IKEA ; 3 chez Coco Village comme nous.
3. **Sommier en métal** chez Coco Village : plus fin, mieux ventilé, moins
   cher, et beaucoup plus léger. C'est notre point faible à 40,8 kg.
4. **Certification GREENGUARD Gold** (émissions de COV) affichée partout,
   JPMA aussi. C'est du copy de fiche produit, pas une case à cocher.
5. Charge maximale annoncée (22,7 kg chez Coco Village), kit de conversion
   inclus ou vendu à part, écosystème d'accessoires, table à langer attachée
   chez Graco.

## Ce qui MANQUE avant d'aller plus loin

1. **Les usinages d'assemblage tête/côté** : aucune rainure ni tenon, pas
   d'écrou barillet modélisé en vis-à-vis des boulons. Les panneaux se
   touchent, ils ne s'emboîtent pas. C'est ce qui sépare un modèle juste d'un
   fichier de découpe. *(Le cadre de sommier, lui, est fait.)*
2. Les lattes ne sont pas fixées aux longerons.
3. **42,0 kg de bois** — un lit à barreaux du marché en fait ~30. C'est le
   prix de notre parti pris : des côtés en panneau plein ajouré plutôt que des
   barreaux tournés. À arbitrer, ça pèse sur le transport.
4. **Cotes à confirmer** : celles-ci sont estimées d'après la photo de
   référence et les dimensions normalisées. Rien n'est mesuré sur un objet
   réel.
5. **Les 24 lamages sont visibles de l'extérieur** — 12 par tête. C'est ce que
   fait le marché, mais ça se voit ; les cache-trous doivent être assortis à
   la finition, pas en plastique blanc.
6. **Essais obligatoires, impossibles sur un modèle** : résistance des
   barreaux, intégrité structurale, stabilité, inflammabilité, étiquetage.
   Ils exigent un prototype. Un calcul ne remplace pas la certification.
7. **L'arche des pieds** (120 mm) et la garde au sol de 112 mm sur les côtés
   longs restent à confronter au texte d'ASTM F1169 sur les ouvertures
   accessibles. Ce sont des espaces francs et traversants, pas des ouvertures
   bordées, et tous les lits du marché en ont — mais je ne l'ai pas vérifié
   sur le texte.
8. **Le jeu du matelas (30 mm) vient d'ASTM F1169, pas vérifié sur le texte.**
   Les articles 25 et 26 l'ont été ; celui-là non.
9. **Le panneau rangé laisse une bande ajourée de 97 mm.** Ses fentes et
   celles de la barrière se recouvrent partiellement (de 290 à 387 mm) ;
   ailleurs chacune est bouchée par le plein de l'autre. Impossible à éviter
   sans que le panneau dépasse la barrière. Ouvertures de 32 mm, donc sans
   danger, mais c'est visible sur la face extérieure du lit converti.
10. **Le mode bambin n'a pas d'ouverture d'entrée** : la barrière court sur
   toute la longueur, l'enfant enjambe 190 mm. C'est franchissable et c'est ce
   que font beaucoup de lits bambins, mais une échancrure serait plus
   accueillante — à voir sur prototype.
