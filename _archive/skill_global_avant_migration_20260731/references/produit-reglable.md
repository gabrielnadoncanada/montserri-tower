# Concevoir un produit réglable ou convertible

Un module à plusieurs positions (sommier à trois hauteurs, plateau ajustable,
lit qui se convertit) n'est pas un module ordinaire avec une variable en plus.
Il a une règle de conception propre, et deux pièges qui ne se voient qu'en
fabrication — trop tard.

Tiré du lit d'enfant (trois hauteurs de sommier + conversion en lit bambin) et
de la tour d'apprentissage (trois hauteurs de marche).

## La règle : une seule pièce bouge, tout le reste est figé

**Tout ce qui n'est pas la pièce mobile doit être calé en dur sur la position la
plus exigeante.** Les panneaux sont usinés **une seule fois** : dès qu'une cote
de panneau dérive du réglage, on ne fabrique plus un produit réglable, on
fabrique N produits différents.

Sur le lit, cinq cotes dérivaient de `SUPPORT` sans que ça saute aux yeux :

| cote | ce qu'elle faisait | ce qu'elle doit faire |
|---|---|---|
| bas des côtés longs | `SUPPORT - 60` | position basse, en dur |
| bas des fentes de barreaux | `SUPPORT + 90` | position basse, en dur |
| haut des fentes | `H - 85` | déjà bon |
| boulons d'assemblage | `SUPPORT + 60` | position basse, en dur |
| hauteur de la pièce mobile | `SUPPORT - ...` | **la seule qui doit suivre** |

Le test qui les trouve toutes, avant de modéliser :

```bash
grep -n "SUPPORT\|REGLAGE" build_module.py
```

Chaque occurrence hors de la pièce mobile est un défaut. Aucune exception.

Corollaire : **aucune valeur en dur** dans le générateur. Un `940.0` écrit pour
un produit de 1000 mm de haut tombe hors du panneau dès que la hauteur change,
et le contrôle métrologique ne le voit pas — il ne contrôle que les panneaux,
pas les perçages.

## Les positions inutilisées restent visibles, et c'est un sujet

Un produit à N positions porte N jeux de perçages ou d'encoches. À un instant
donné, N−1 ne servent pas.

1. **Sécurité.** Un doigt d'enfant entre dans un trou de 6,5 mm. Les cache-trous
   ne sont pas de la finition, c'est de la sécurité — tous les produits
   réglables du marché les livrent. Les compter dans la nomenclature.
2. **Esthétique.** Sur le lit, 24 lamages sont visibles de l'extérieur, 12 par
   panneau de tête. Le marché fait pareil, mais ça se voit : les cache-trous
   doivent être assortis à la finition.

## Ne pas construire un mécanisme quand un boulon suffit

Réflexe à combattre : concevoir une feuillure, une glissière, une came.

- **Feuillure de 12 mm dans un panneau de 18 → 6 mm de bois** sous la charge.
  Et sur un panneau symétrique, elle tombe dans la face extérieure d'un côté sur
  deux, donc visible.
- **Boulon M6 + écrou barillet** : le bois travaille en compression locale sur un
  écrou métallique, jamais en arrachement. 6,5 × 18 mm à 30 MPa = **3 500 N par
  boulon**. C'est ce que fait tout le marché.
- **Deux boulons par coin, jamais un seul** — un boulon unique laisse la pièce
  pivoter autour de lui.
- **Pièce porteuse sur chant, pas à plat** : 70 mm de hauteur utile donnent
  1,5 mm de flèche sous 150 N sur 1 346 mm, contre 8 mm à plat. Même pièce,
  même prix, cinq fois plus rigide.

## Convertible : la pièce retirée doit avoir une place SUR le produit

Contrainte posée par Gabriel, et elle est juste : *« je veux pas de pièce qui va
se perdre »*. Un côté démonté qui part au sous-sol est perdu au bout de deux ans,
et la conversion ne se fait jamais.

La solution retenue sur le lit, transposable :

1. **Scinder la pièce en deux dès l'origine.** Le bas ne se démonte jamais, le
   haut se retire. Rien à découper au moment de la conversion.
2. **Prévoir la place de rangement dans le produit** — quatre inserts M6 dans la
   face extérieure du bas. La pièce s'y reboulonne **avec ses propres boulons**.
   Aucune quincaillerie supplémentaire.
3. **Percer la place des deux côtés** : le client convertit du côté qu'il veut
   selon la place du meuble dans la pièce.

Coût mesuré : +8 boulons, +6 goujons, +4 inserts, soit **+10 $** — et **zéro
matière**, la découpe en deux ne change pas le nombre de feuilles (elle a même
amélioré le calepinage).

**Le joint entre les deux pièces :**
- ménager une **bande pleine** à l'endroit du joint, pour qu'aucun ajour ne soit
  coupé en deux ; 30 mm de bois de chaque côté ;
- reporter cette bande sur les autres panneaux, sinon elle se lit comme un
  accident et non comme un parti pris ;
- **goujons Ø8** pour aligner et reprendre le cisaillement ;
- le joint **ne porte aucune charge verticale** : chaque pièce est tenue
  indépendamment par ses propres boulons dans la structure.

## Le risque qu'aucune pièce ne peut supprimer

Sur tout produit réglable, il existe une combinaison de réglages que rien
n'empêche mécaniquement et qui est dangereuse. Sur le lit : retirer le panneau
haut en laissant le sommier en position haute — le matelas déborde la barrière.

Deux choses à faire :

1. **Un contrôle dans l'audit** qui liste explicitement les combinaisons
   interdites, plutôt que de tester seulement la configuration nominale.
2. **Un avertissement GRAVÉ dans le bois**, à côté des perçages concernés. Pas
   imprimé sur une notice : la notice se perd, et c'est précisément le scénario.
   La CNC le fait sans surcoût.

## Modéliser toutes les positions, pas seulement une

Un comparatif côte à côte (`comparatif_lit.py` dans `montsorri-tower`) construit
le module une fois par configuration et décale chaque exemplaire. Il sert à
vendre, mais surtout il **révèle les incohérences** : c'est là qu'on voit qu'une
pièce dépasse dans une position et pas dans l'autre.

Deux détails qui décident de la lisibilité :

- **Ajouter le matelas / la charge**, en couleur contrastée. Sans lui le réglage
  ne se voit pas : c'est la surface d'usage qui monte et descend, pas le support
  qu'on ne regarde jamais.
- **Une vue en plongée franche**, pas de face. De face on ne voit rien de
  l'intérieur.
