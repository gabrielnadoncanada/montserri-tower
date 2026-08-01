# montsorri-tower — conception CNC des produits Petit Éveil

Modèles Blender paramétriques, audits réglementaires, calculs de
fabricabilité et rendus produit. Chaque module est du contreplaqué de bouleau
18 mm découpé à plat et assemblé par boulons M6 + écrous barillets.

**Ce dossier n'est pas sous git.** Les scripts générateurs sont la source, pas
les `.blend` — un `.blend` se régénère, un script se lit.

## Les modules

| module | état | fait foi |
|---|---|---|
| Tour d'apprentissage | **V0.3 — design GELÉ** (28-07-2026) | `SPECS_V0-3.md` |
| Lit d'enfant à barreaux | V0.4, en pause — produit **réglementé** | `SPECS_LIT_V0-4.md` |
| Marchepied | V0.1 | `SPECS_MARCHEPIED_V0-1.md` |

## L'architecture, en quatre couches

Elle a été conçue pour que l'ajout d'un module ne demande pas de réécrire quoi
que ce soit. **La respecter.**

```
cnc_kit.py       la géométrie CNC        \  dans ~/.claude/skills/
fab_kit.py       la fabricabilité         >  blender-cnc-meuble/scripts/
studio_kit.py    le studio photo         /   (Python pur, réutilisable)
materials_kit.py les finitions communes  /   bouleau, hêtre, chants et PBR

module*.py       LES COTES du produit — la seule source de vérité
build_*.py       la géométrie Blender, qui ne lit que module*.py
audit_*.py       les règles propres au produit (sécurité, réglementation)
fabricabilite.py générique : `python fabricabilite.py module_lit`
```

Les couleurs et paramètres physiques d'un matériau ne vivent jamais dans un
`rendu_photo_*.py` ni dans son JSON. Un produit appelle seulement
`materials_kit.etiqueter_contreplaque(...)` ou
`materials_kit.etiqueter_hetre(...)` au moment de construire la pièce, avec
l'axe d'épaisseur, l'axe du fil et l'épaisseur. Le rendu appelle ensuite une
seule fois `materials_kit.appliquer_scene(...)` : il ne déduit jamais une
matière du nom de l'objet. Les presets et leurs cartes PBR sont la source de
vérité commune à tous les produits.

Avant chaque rendu, appeler
`studio_kit.isoler_collection_produit(collection_racine)`. Blender conserve
les autres produits de la session; sans isolation, ils peuvent apparaître dans
le cadre sans provoquer d'erreur.

**Aucune cote en dur dans un `build_*.py`.** Si une valeur y apparaît, c'est
un défaut : elle appartient au `module*.py`. Un `940.0` écrit en dur pour un
produit de 1 000 mm de haut est tombé hors du panneau dès que la hauteur a
changé, sans que rien ne le signale.

## Repère et conventions

- **1 unité Blender = 1 mm**, `scale_length = 0.001`. Ne jamais travailler en
  mètres : les booléens sur des rainures de 0,4 mm deviennent instables.
- Tour : X = profondeur, Y = largeur, Z = hauteur. Lit : X = longueur.
- Les objets portent le code de pièce du plan (`V03_P01_Panneau_gauche`,
  `LIT_P03_Barriere_avant`) : les contrôles et les échanges s'y réfèrent.
- Le quart-de-rond des arêtes est un **modificateur Bevel non appliqué** :
  les cotes du maillage restent nominales et mesurables.

## Exécuter un script dans Blender

Chaque appel MCP repart d'un espace de noms neuf. Le motif est donc toujours :

```python
p = r"D:\laragon\www\montsorri-tower\build_tower_V0-3.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
     {"__name__": "__main__", "__file__": p})
```

Après avoir édité **le même fichier déjà importé**,
`importlib.reload(cnc_kit)` recharge son contenu. Pour passer d'une copie en
staging à la bibliothèque installée, `reload()` ne suffit pas : il conserve
`module.__spec__.origin`. Retirer les kits de `sys.modules`, réimporter, puis
vérifier `module.__file__`.

## Les pièges qui coûtent une heure chacun

Tous ont été rencontrés, aucun ne lève d'exception. Le détail est dans
`~/.claude/skills/blender-cnc-meuble/references/pieges-blender.md`.

1. **Un booléen raté est silencieux.** Il rend un objet vide ou le complément
   du cutter. `mod.use_self = True` est indispensable dès que le cutter
   s'auto-intersecte — une lamure coaxiale à son trou, par exemple. **Toujours
   lire le rapport de `K.check()`.**
2. **« Le modèle disparaît quand je dézoome. »** Blender a **dix** espaces de
   travail, chacun avec son propre clipping ; régler celui qui est affiché ne
   corrige rien. `K.regler_vues_mm()` les fait tous, plus les caméras. Vérifier
   aussi que `scale_length` vaut bien 0,001, sinon Blender lit des mètres.
3. **`render.opengl()` rend le viewport, pas la caméra** — `view_context=False`.
   Et dans ce mode Blender utilise `scene.display.shading`, pas celui du
   viewport ; le Workbench lit `material.diffuse_color`, pas le BSDF.
4. **Nettoyer par préfixe, pas par liste de noms**, et supprimer aussi les
   objets déliés de toute collection — sinon ils survivent et polluent le
   fichier d'un autre produit.
5. **Avant de conclure qu'un objet manque d'un rendu**, le vérifier
   numériquement : nom, bounding box, `users_collection`, `hide_render`. Trois
   fois sur quatre il est là et c'est le rendu qui ment.
6. **`importlib.reload()` ne change pas de fichier source.** Une modification
   en staging peut sembler sans effet parce que Blender recharge encore la
   bibliothèque installée. Retirer `cnc_kit`, `materials_kit` et `studio_kit`
   de `sys.modules`, réimporter, puis contrôler `module.__file__`.

## Produit réglable ou convertible

Règle unique, et elle décide de tout : **ce qui n'est pas la pièce mobile se
cale en dur sur la position la plus exigeante.** Les panneaux sont usinés une
seule fois ; dès qu'une cote de panneau dérive du réglage, on fabrique N
produits différents au lieu d'un produit réglable.

Le test qui les trouve, avant de modéliser :

```bash
grep -n "SUPPORT\|REGLAGE" build_module.py
```

Chaque occurrence hors de la pièce mobile est un défaut. Sur le lit, il y en
avait cinq. Détail complet dans `references/produit-reglable.md`.

## Le lit est un produit RÉGLEMENTÉ

Contrairement à la tour, un lit d'enfant relève de **DORS/2016-152**, qui
renvoie à ASTM F1169. Les cotes ne sont pas des préférences, ce sont des
conditions de mise en marché.

- **art. 25** — support en position basse : le dessus du côté fixe est au
  moins **660 mm** au-dessus de la **face supérieure du support**.
- **art. 26** — position haute : au moins **230 mm**, même datum.
- Le gabarit 60 × 100 × 100 mm ne doit passer par aucun espace fermé.

**Ne jamais réintroduire l'épaisseur du matelas dans ces deux contrôles** —
c'est l'erreur qui avait fait grossir le lit de 12 cm pour rien.
`audit_lit.py` porte l'avertissement en tête de fichier.

Les essais mécaniques, l'inflammabilité et l'étiquetage exigent un prototype.
**Un calcul ne remplace pas une certification, et il ne faut jamais l'écrire
comme si c'était le cas.**

## Rendus produit

`studio_kit.py` monte un studio complet sans aucun réglage propre au produit :

```python
import studio_kit
sc = studio_kit.studio(preset="packshot")      # packshot | editorial | macro
studio_kit.prise_de_vue(sc, "photo.png")
```

Tout est calculé depuis la boîte englobante et la direction de vue. Cinq
choses qu'il gère et qu'il ne faut pas « réparer » :

- **la puissance des lampes est calculée**, `P = irradiance × 4π d²`. En scène
  millimétrique, Cycles fait sa photométrie comme si les unités étaient des
  mètres : une lampe à 3 000 unités est à 3 km, et 2,6 MW n'y changent rien ;
- **une source d'ouverture** éclaire l'intérieur du meuble. Un produit en
  panneaux est une boîte : son intérieur est dans l'ombre de ses propres
  parois et aucune source extérieure ne l'atteint ;
- **une source haute générique** révèle les plateaux et marches sans éclaircir
  uniformément toutes les parois ;
- **l'exposition est mesurée puis corrigée** sur la luminance du produit seul,
  fond exclu. Le fond est découplé de cette correction, sinon un produit foncé
  éclaircirait le fond ;
- **l'ombre de contact** vient du Shadow Catcher natif de Cycles, composé sur
  un fond sRGB explicite. Il n'existe donc aucun plan ou cyclorama visible
  susceptible de produire une ligne d'horizon.

Toujours partir d'une scène propre : `studio()` ne supprime pas les objets
d'un produit précédent, il les photographierait avec.

## Ce qu'une image héritée n'est pas

La production d'images passe entièrement par Cycles : `materials_kit`,
`studio_kit`, `rendu_photo_*.py`. Aucun modèle d'image n'entre dans la chaîne,
et un livrable produit qui n'est pas un rendu Blender n'est pas un livrable.
Une mise en situation exige soit un décor 3D, soit une vraie photo de fond sur
laquelle on compose les pixels du produit rendus par Blender.

Les packshots de `petit-eveil/public/demo/` et les dossiers `marketing_ai*/`
sont l'héritage de l'ancien pipeline : des archives, jamais une entrée
d'exécution. Ils peuvent encore servir de référence de **teinte, de fond et
d'ambiance** — pas de géométrie : proportions redessinées, ouvertures
déplacées, pièces oubliées. Au-delà de six éléments répétés, le modèle perd le
compte et invente.

Un éclairage inventé n'est pas non plus reproductible : sur le packshot de la
tour, les deux marches sont également éclairées alors que le plateau devrait
projeter son ombre sur celle du dessous. Ne pas s'épuiser à retrouver un
rapport de luminance qui n'existe pas physiquement.
