# Pipeline images : modèle 3D → photos produit

Chaîne autonome, sans dépendance à `physical-product-studio` (dossier voué à la
suppression ; ses règles de marque sont rapatriées dans `brands/petit-eveil.md`).

## Pourquoi

Le modèle d'image hallucinait la géométrie. Sur ce produit, la QA relevait
7 pièces visibles au lieu de 9, des traverses rendues en tourillons ronds, une
base compressée et une inclinaison latérale absente — échecs bloquants
`missing_part` et `structural_geometry_change`, score 77/90.

Le correctif : joindre **8 rendus du même modèle 3D** sous des angles
différents. Ce ne sont pas des inspirations, c'est la vérité géométrique, et le
prompt le dit explicitement : *« Where the renders and this text disagree, the
renders win. Change only lighting, material realism, background and photographic
treatment. »*

## Règle la plus importante : le rendu de référence est NEUTRE

Matériau **beige uni** sur toutes les pièces, sans texture ni veinage :

```python
neutre = K.mat("Contreplaque_reference", (0.82, 0.72, 0.55), rough=0.50)
```

Le modèle recopie la matière qu'il voit, **artefacts compris**. Un veinage
procédural ou un mapping BOX mal échelonné produit un moirage que le modèle
reproduit fidèlement : le résultat ressemble à du contreplaqué bruité. Sur un
aplat neutre, il applique son propre bouleau — veinage, chants lamellés,
lumière de studio — bien meilleur que tout shader fait main.

Corollaire : ne pas chercher à faire un beau bois dans Blender. Le partage
efficace est **Blender = géométrie exacte, modèle d'image = matière**.

## Les trois étapes

### 1. Rendre les références (Blender)

```python
K.world_hdri(strength=1.1, rotation_z=-35)      # HDRI Poly Haven déjà chargé
K.render_references(out_dir, hide=("Sol",), fill=0.92)
```

8 PNG 1024², fond transparent, cadrage automatique identique, focale longue sur
les vues droites. Masquer le sol et les marquages de fabrication : tout ce qui
est dans le rendu peut se retrouver recopié dans l'image finale.

### 2. Écrire le verrou produit (`product-lock.json`)

C'est le fichier qui décide de la qualité du résultat. Règles apprises :

- **Décrire chaque pièce visible avec son code, sa forme et sa cote de position.**
  « P08 — lower cross rail on the entry side, FLAT RECTANGULAR board 90 mm wide,
  30 to 120 mm above the floor. »
- **Écrire en capitales les formes que le modèle déforme.** `FLAT RECTANGULAR` a
  supprimé les tourillons ronds.
- **`prohibited_changes` doit nommer les hallucinations déjà constatées**, pas des
  généralités : « never add a window, heart, star, arch or any decorative
  cut-out », « never omit the two lower cross rails P08 and P09 ».
- **Répéter `part_count`.** Le prompt le rappelle deux fois et l'annonce comme
  critère de relecture.

### 3. Générer

```bash
node <skill>/scripts/generate_images.mjs \
  --lock product-lock.json --brand petit-eveil \
  --refs references_3d --shot master-product --out visuals_ai \
  --env <chemin du .env>            # ajouter --live pour l'appel réel
```

Sans `--live` : écrit `prompt.md` + `request.json` et s'arrête, aucun coût.
Toujours relire le prompt avant de dépenser.

Le script trie les références en mettant en tête celle de l'angle demandé, puis
le master. Sorties par shot : `<shot>.png`, `prompt.md`, `request.json`,
`metadata.json` (avec le SHA-256 de chaque référence, pour la traçabilité).

Shots disponibles : `master-product`, `neutral-packshot`, `front-view`,
`rear-view`, `left-view`, `right-view`, `top-view`, `front-three-quarter`,
`rear-three-quarter`, `lifestyle-scene`.

## Points techniques

- **`input_fidelity`** n'existe que sur certains modèles. `gpt-image-2` le
  refuse en 400 ; le script rejoue automatiquement sans. Ne pas le câbler en dur.
- Le modèle vient de `OPENAI_IMAGE_MODEL`, jamais codé en dur.
- La clé n'est ni affichée, ni écrite dans les artefacts. En cas d'erreur API,
  `error.json` contient le statut et le message, sans secret.
- Endpoint : `/v1/images/edits` dès qu'il y a une référence, sinon
  `/v1/images/generations`.

## Le masque ne protège PAS le produit — mesuré

Test réel : image de base = rendu Blender sur fond transparent, passée aussi en
`mask`, prompt explicite « MASKED, left untouched, pixel for pixel », modèle
`gpt-image-2`.

Comparaison des pixels du produit (alpha > 0,9) entre le rendu et le résultat :

| Mesure | Valeur |
|---|---|
| Pixels quasi identiques (< 0,02) | **0,0 %** |
| Écart médian | 0,196 |
| Écart max | 0,702 |

Le modèle repeint intégralement le produit. La géométrie survit parce que
l'image de base conditionne fortement la génération, mais **rien n'est
verrouillé** : la même requête peut ressortir avec un panneau ajouré.

Ne jamais présenter l'inpainting comme une garantie d'exactitude.

## La seule garantie : composer, ne pas générer

Pour une mise en situation dont le produit est exact :

1. Générer le **décor seul** par IA (une cuisine, sans le produit).
2. Charger ce décor comme fond de caméra dans Blender.
3. Rendre le produit par-dessus, avec un capteur d'ombres au sol pour l'ombre
   portée, en accordant la direction de lumière au décor.

Les pixels du produit viennent alors de Blender par construction. C'est la
technique de compositing produit classique, et la seule qui tienne.

## Limites constatées

- Les vues droites dérivent un peu : sur `left-view`, le modèle laisse voir les
  marches en saillie alors qu'un vrai profil les masque derrière le panneau. Les
  trois-quarts et le master sont les plus fidèles.
- Le nombre et l'implantation exacts des boulons restent approximatifs : le
  modèle en pose la bonne famille, au bon endroit, sans compter juste.
- Une image générée ne prouve rien : ne jamais en déduire une cote, une charge
  ou une conclusion de sécurité.
- Régénérer les 8 rendus à chaque changement de géométrie, sinon les références
  ne décrivent plus le produit.

## La passe matiere : un seul finisseur pour tout le pack

Constat de Gabriel (29-07, valide) : melanger dans un meme pack des rendus
Blender directs (beige uni, aspect CG) et des images generees (bouleau
photorealiste) se voit immediatement — « comme si deux engines avaient fait
les images ».

Regle : **aucun rendu Blender ne part en marketing sans sa passe matiere.**
Blender fixe la geometrie et le cadrage, le modele d'image fixe la matiere —
pour TOUTES les images, macros et variantes comprises.

Le shot `material-pass` de `generate_images.mjs` fait ce travail : un dossier
de reference par image, contenant UNIQUEMENT le rendu a traiter, et un prompt
qui interdit tout changement de cadrage ou de composition :

```bash
node generate_images.mjs --lock product-lock.json --brand <marque>     --refs refs_mat/<image> --shot material-pass --out out/<image> --live
```

QA obligatoire derriere : sur des variantes de configuration, verifier que
les positions relatives des pieces (hauteurs de marche et de plateau) ont
survecu — c'est ce que la passe peut casser en silence.
