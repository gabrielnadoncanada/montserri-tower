# Marchepied deux marches — V0.1

**État : étude de faisabilité, 29 juillet 2026. Pas un design gelé.**

Troisième module du système, d'après une photo de référence fournie par
Gabriel. Source de vérité : `module_marchepied.py` (les cotes),
`build_marchepied.py` (la géométrie), `audit_marchepied.py` (la sécurité),
`marchepied_V0-1.blend`.

## Produit NON réglementé — et c'est justement le piège

Contrairement au lit ([`SPECS_LIT_V0-4.md`](SPECS_LIT_V0-4.md)), il n'existe
au Canada ni DORS ni norme d'application obligatoire pour un marchepied
d'enfant. **Ça ne veut pas dire qu'il n'y a rien à vérifier : ça veut dire que
personne ne le vérifiera à notre place.** Les contrôles d'`audit_marchepied.py`
sont ceux qu'on s'impose.

## Dimensions

| | |
|---|---|
| Hors tout | **420 × 380 × 380 mm** |
| Panneau | contreplaqué de bouleau 18 mm |
| Masse | **4,9 kg** |
| Marche basse | 150 mm, palier de 200 mm |
| Marche haute | 300 mm, palier de 180 mm |
| Rebord latéral | 80 mm au-dessus de chaque marche |
| Débord arrière | 40 mm au-delà de la marche haute |

Les deux montées font **exactement 150 mm**. Une différence de hauteur entre
deux marches est ce qui fait trébucher : le pied apprend la première montée et
applique la même à la seconde.

## Nomenclature

| rep | pièce | dimensions | qté |
|---|---|---|---|
| P01/P02 | flancs, profil en escalier, arche et poignées intégrées | 420 × 380 | 2 |
| P03 | marche basse | 200 × 356 | 1 |
| P04 | marche haute | 180 × 356 | 1 |
| P05 | traverse arrière | 90 × 356 | 1 |

12 boulons M6×35 + 12 écrous barillets. **4 patins antidérapants** sous les
pieds et des bandes antidérapantes sur les marches — sur un carrelage mouillé,
ce sont les patins qui tiennent le marchepied, pas sa masse.

## Audit (`python audit_marchepied.py` — tout passe)

| contrôle | résultat |
|---|---|
| basculement, pire cas | **40,7 N** (bord avant de la marche basse) |
| coincement, poignée | 100 × 30, petite côte 30 mm → hors bande 89–230 ✓ |
| coincement, arche | 190 × 26, petite côte 26 mm → hors bande ✓ |
| montées égales | 150 / 150 mm ✓ |
| profondeur des paliers | 200 et 180 mm (≥ 140) ✓ |
| rebord latéral | 80 mm (≥ 50) ✓ |
| contrôle métrologique | 4/4 pièces ✓ |

Les 40,7 N du pire cas sont du même ordre que la tour V0.3 (36 à 41 N) : c'est
le standard qu'on s'est fixé sur ce type de produit.

## Décisions prises (et pourquoi)

1. **Débord arrière de 40 mm.** Sans lui, un enfant debout au bord arrière du
   palier haut a son centre de gravité à 85 mm du pivot : **34 N suffisent à
   faire basculer**. Avec le débord on passe à 47 N, et **ça ne coûte pas un
   millimètre de panneau** — le flanc est de toute façon découpé dans un
   rectangle de 420.
2. **L'arche de pied fait partie du profil**, pas d'un booléen. Deux appuis par
   flanc plutôt qu'un chant continu : sur un sol de salle de bain qui n'est
   jamais plan, un chant continu bascule sur son point haut.
3. **Les marches sont logées dans une rainure**, elles ne posent pas sur un
   tasseau. C'est la rainure qui reprend la charge en cisaillement ; les
   boulons ne font que retenir la marche dans son logement. Leur longueur est
   donc l'entraxe **plus deux fois la profondeur de rainure** — 356 et non 344.
4. **Une poignée par palier**, pour soulever le marchepied par n'importe quel
   côté. 100 × 30 mm : la main passe, une tête ne passe pas.
5. **Rebord latéral de 80 mm** : ce n'est pas décoratif, c'est ce qui empêche
   le pied de riper sur le côté.
6. **Traverse arrière** : sans elle, les deux flancs s'écartent en bas et
   l'assemblage se met en parallélogramme sous une poussée latérale.
7. **Charge annoncée 75 kg.** Un adulte monte toujours sur un marchepied
   d'enfant. Le dimensionner pour l'enfant seul, c'est le dimensionner faux.

## Fabricabilité (`python fabricabilite.py module_marchepied`)

**6 marchepieds par feuille 4 × 8**, densité 98 %, 0,487 m² par produit.
L'imbrication tête-bêche des flancs — la marche haute de l'un se logeant sous
le rebord bas de l'autre — gagne **200 mm par paire**.

Coût direct au détail québécois : **64 $**. Matière 39 %, quincaillerie 32 %,
usinage 21 %, finition 8 %.

C'est de loin notre module le plus rentable : 6 par feuille, contre 3 tours et
un demi-lit.

## Ce qui MANQUE avant de geler

1. **Les cotes viennent d'une photo.** Rien n'est mesuré sur l'objet réel.
2. **Essai de charge réel** : 75 kg statique, puis cyclique.
3. **Essai de glissance** sur carrelage mouillé, patins montés. C'est le mode
   de défaillance le plus probable en usage réel, et il ne se calcule pas.
4. **Le pire cas de basculement est à 40,7 N**, en catégorie « limite ». Il
   vient du bord avant de la marche basse. Allonger le flanc vers l'avant le
   corrigerait, mais mangerait le gain d'imbrication — à arbitrer sur
   prototype plutôt que sur tableur.
5. La finition de la photo de référence est **peinte** ; nos cotes supposent du
   contreplaqué apparent. Une peinture opaque autoriserait du MDF, moins cher
   et plus lisse, mais plus lourd et sensible à l'eau — mauvais choix pour une
   salle de bain.
