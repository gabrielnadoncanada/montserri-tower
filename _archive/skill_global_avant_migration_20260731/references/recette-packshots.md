# Recette packshots — réglages validés

Réglages qui ont produit la meilleure série de la session (26 juillet 2026,
tour Petit Éveil). **Reprendre ces valeurs telles quelles** avant de chercher à
les améliorer : chacune corrige une erreur constatée, listée en regard.

## 1. Matériau de référence — beige miel UNI

```python
neutre = K.mat("Contreplaque_reference", (0.85, 0.73, 0.53), rough=0.48)
```

Appliqué à **toutes** les pièces. Aucune texture, aucun veinage, aucune normal map.

| Valeur | Pourquoi ce réglage précis |
|---|---|
| Aucune texture | Le modèle recopie la matière vue dans la référence, **artefacts compris** : un veinage procédural ou un mapping BOX mal échelonné ressort en moirage. Sur un aplat, il applique son propre bouleau, bien meilleur. |
| `(0.85, 0.73, 0.53)` | Trop clair (`0.90, 0.79, 0.60`) → résultat pâle, presque peint. Trop gris (`0.82, 0.72, 0.55` + expo négative) → le modèle part vers le brun. Cette valeur est le miel clair qui tient. |

**La règle : neutre en TEXTURE, juste en TEINTE.** La texture, le modèle la fait
mieux que nous ; la couleur est une décision produit et doit venir du rendu.

## 2. Éclairage — doux et directionnel, sans ombre portée

```python
K.world_hdri(strength=1.0, rotation_z=-35.0)      # brown_photostudio_02, 4k
scn.view_settings.view_transform = 'Standard'      # AgX désature le bois
scn.view_settings.look = 'None'
scn.view_settings.exposure = 0.0
```

Et surtout, **pas de capteur d'ombres** (`--shadow 0`, le défaut de
`render_packshots.py`).

| Type d'ombre | Effet mesuré | Décision |
|---|---|---|
| Ombre portée au sol | bande grise à bord dur, que le modèle reproduit ou contourne mal | **retirer** |
| Ombrage du produit sur lui-même | donne volumes, épaisseurs, lecture des pièces | **garder** |
| Éclairage totalement diffus | testé : produit cramé, illisible, le modèle doit tout réinventer | **à éviter** |

## 3. Verrou produit — nommer la matière ET ses contre-exemples

Dans `product-lock.json`, `materials` doit décrire le bois **et ce qu'il n'est
pas**, sinon le résultat dérive vers le blanchi ou le peint :

```json
"Warm natural birch tone, honey-cream, NOT white-washed, NOT painted,
 NOT bleached, NOT grey. Fine natural grain clearly visible across every face.",
"Every exposed edge shows the stacked plywood laminations as thin alternating
 light and darker lines — this layered edge is a signature detail."
```

Les négations explicites sont ce qui a ramené le chant lamellé et le grain.

## 4. Rendu des références

```bash
blender -b tour.blend -P render_packshots.py -- \
    --out refs_packshot --size 1024 --samples 140 --expo 0.0 --hdri 1.0
```

Cycles OptiX, fond transparent puis `flatten_on_color` sur `#F7F4EE`.
Environ 20 s pour les 8 vues.

## 5. Génération

```bash
node generate_images.mjs --lock product-lock.json --brand petit-eveil \
    --refs refs_packshot --shot <shot> --out packshots \
    --model gpt-image-2 --env <.env> --live
```

**Les 8 références sont envoyées à chaque vue**, celle de l'angle demandé en
tête. Réduire à 1 ou 2 références dégrade : testé, le modèle perd l'angle
(un profil est ressorti en vue de face) ou invente un panneau ajouré.

## 6. Écarter franchement les angles

Vérifier que deux vues ne sont jamais à moins de **~40° l'une de l'autre** :

```python
import numpy as np, math
def vec(n):
    v = K.SHOTS_REFERENCE[n][0]; return np.array(v) / np.linalg.norm(v)
math.degrees(math.acos(float(np.clip(vec("master-product") @ vec("front-three-quarter"), -1, 1))))
```

Piège constaté : `master-product` et `front-three-quarter` étaient à **6°**. Le
résultat est déroutant — deux images presque identiques mais qui **divergent**,
parce que chaque vue est générée indépendamment : à 6° d'écart géométrique, les
variations réinventées par le modèle (veinage, lumière, position des boulons)
dominent la différence d'angle.

Répartition retenue, azimut mesuré depuis le côté comptoir (+X) :

| Vue | Azimut | Élévation |
|---|---|---|
| `rear-view` | 0° | 0° |
| `rear-three-quarter` | +45° | 23° |
| `right-view` | +90° | 0° |
| `master-product` | +135° | 21° |
| `front-view` | 180° | 0° |
| `front-three-quarter` | −135° | 23° |
| `left-view` | −90° | 0° |
| `top-view` | — | 90° |

Écart minimal obtenu : 48,5°.

## Méthode de travail

**Itérer sur UNE vue** (`master-product`) jusqu'à validation, puis lancer les 7
autres. Régler sur les 8 à chaque essai coûte huit fois plus pour la même
information.
