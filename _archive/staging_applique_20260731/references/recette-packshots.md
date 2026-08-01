# Recette packshots Cycles

Cette recette est la voie de production. Elle ne demande aucun finisseur
d'image et ne contient aucun réglage propre à un produit.

## 1. Partir d'une scène contrôlée

Reconstruire la géométrie depuis son script, lire `CONTROLE OK`, puis isoler
la collection racine avec `studio_kit.isoler_collection_produit(...)`.
Ne jamais photographier un `.blend` dont l'origine est inconnue.

## 2. Appliquer les matériaux communs

```python
import materials_kit as MAT

rapport = MAT.appliquer_scene(objets_du_produit)
if rapport["erreurs"]:
    raise RuntimeError(rapport["erreurs"])
```

Les couleurs sont déclarées en sRGB 8 bits dans les presets, puis linéarisées
une seule fois. L'orientation du fil et des plis vient des étiquettes de la
pièce, jamais de son nom.

## 3. Monter le studio commun

```python
import studio_kit as S

sc = S.studio(
    objets=objets_du_produit,
    direction=(-1.4, -2.0, 0.75),
    preset="packshot",
    samples=320)
rapport = S.prise_de_vue(
    sc, chemin_sortie,
    res=(1400, 1400), auto_expo=True)
```

Le preset `packshot` calcule depuis la boîte englobante :

- la puissance et la taille des sources;
- l'ouverture et l'ambiance qui révèlent les cavités;
- la source haute qui révèle les faces horizontales;
- le fond ivoire sRGB, indépendant de l'exposition;
- le Shadow Catcher Cycles, composé sans ligne d'horizon;
- l'exposition mesurée sur le produit seul.

Utiliser `editorial` pour une vue plus contrastée et `macro` pour les détails.
Ne jamais recopier un preset dans un script produit.

## 4. Série catalogue

Une série utile couvre des angles réellement distincts : face, arrière,
profils, trois-quarts opposés et dessus. Garder au moins 35 à 45 degrés entre
deux directions voisines. Chaque vue est rendue depuis le même matériau et le
même preset; la cohérence vient donc de la scène elle-même.

Le script `scripts/render_packshots.py` rend cette série depuis un `.blend`
déjà construit et étiqueté :

```text
blender -b produit.blend -P render_packshots.py -- \
  --out D:\projet\packshots --size 1400 --samples 320
```

## 5. Contrôle par zones

Ne jamais mesurer une moyenne globale sans vérifier le masque. Mesurer des
zones nommées :

- fond libre;
- face extérieure;
- plateau horizontal;
- cavité profonde;
- chant lamellé;
- pièce en bois massif;
- ombre de contact.

Imprimer la couverture et la boîte du masque lorsqu'un masque est nécessaire.
Une métrique anormalement parfaite est suspecte.

## 6. Mise en situation

Construire le décor dans Blender, ou composer le produit rendu sur une vraie
photo de fond avec `K.composite_over`. Les pixels du produit doivent toujours
venir du rendu Blender. Ne jamais repeindre ou régénérer le produit après son
rendu.
