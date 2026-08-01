---
name: blender-cnc-meuble
description: Modélise un meuble ou produit en panneaux (contreplaqué, MDF, mélamine) dans Blender à partir d'un plan de fabrication ou d'une liste de découpe, via le MCP Blender. Géométrie paramétrique aux cotes réelles avec rainures, perçages, lamures, quincaillerie, contrôle métrologique automatique et rendus. À utiliser quand Gabriel donne un plan de fabrication, une liste de découpe, des cotes de panneaux, ou demande de construire un meuble / une tour d'apprentissage / une étagère / un produit en bois dans Blender.
---

# Skill : produit CNC en panneaux dans Blender

Outillage : `scripts/cnc_kit.py` (bibliothèque validée),
`scripts/materials_kit.py` (finitions communes), `scripts/studio_kit.py`
(studio générique), `scripts/gabarit_produit.py` (squelette à copier),
`references/exemple_tour_petit_eveil.py` (exemple complet réel).

## Quand l'utiliser

Gabriel fournit un plan de fabrication, une liste de découpe, un tableau de cotes, ou demande « construis ça dans Blender ». Vaut pour tout produit en panneaux : tour d'apprentissage, étagère, meuble, caisson, présentoir, jouet.

## Marche à suivre

1. **Ne pas écrire le code dans l'appel MCP.** Écrire un script `.py` sur disque (scratchpad ou dossier projet), puis l'exécuter dans Blender par un appel court :
   ```python
   p = r"...\mon_produit.py"
   exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
   ```
   Ça permet d'itérer par `Edit` au lieu de renvoyer tout le script à chaque correction, et évite les gros payloads.

2. **Copier `scripts/gabarit_produit.py`** et remplir la section PARAMÈTRES avec les cotes du plan. Tout doit être une constante nommée : aucune valeur en dur dans la géométrie. Un plan a toujours une V0.2.

3. **Auditer le plan avant de modéliser** — voir `references/checklist-plan.md`. Lancer `K.check_dado_conflicts()` sur toutes les rainures dès l'étape des paramètres. Un plan multi-configurations contient très souvent deux rainures qui se croisent.

   Si une cote vient d'une norme, **vérifier le datum sur le texte** avant de dimensionner, et passer les cotes publiées d'un concurrent dans l'audit : si un produit vendu depuis des années échoue au contrôle, c'est le contrôle qui est faux. La checklist détaille les deux.

4. **Construire** : panneaux (`make_prism` + `fillet_polygon`), pièces (`make_box`), un seul `Cutter` par pièce pour tous les usinages, puis `.apply()`.

5. **Contrôler** : `K.check({...})` avec les cotes attendues du plan. **Obligatoire** — un booléen raté ne lève aucune exception, il renvoie silencieusement un objet vide ou le complément. Ne jamais annoncer un modèle correct sans avoir vu le rapport de contrôle.

6. **Présenter** : appliquer `materials_kit`, monter `studio_kit`, rendre avec
   Cycles, puis `K.save_blend()`. Relire les rendus : c'est le seul moyen de
   voir un défaut que les cotes ne montrent pas.

## Matériaux communs

Ne jamais recopier les couleurs, la rugosité, les plis ou les chemins de
textures dans un script de produit. Ils vivent dans `materials_kit.py`, avec
leurs cartes PBR sous `assets/materials/`.

```python
import materials_kit as MAT

MAT.etiqueter_contreplaque(
    panneau, axe_epaisseur='Y', axe_fil='Z', epaisseur=18.0)
MAT.etiqueter_hetre(tourillon, axe_fil='Y')

# Plus tard, dans le rendu :
MAT.appliquer_scene(objets_du_produit)
```

Le produit fournit seulement ce qui lui appartient réellement : orientation
du panneau, sens du fil et épaisseur nominale. Le preset
`contreplaque_bouleau_naturel` définit pour tous les produits la teinte du
placage, la figure large, le micro-relief, la rugosité, le nombre de plis et
les lignes de colle. `hetre_naturel` définit les pièces en bois massif.
Le rendu ne doit jamais retrouver ces informations par des fragments du nom
de la pièce.

Les couleurs lisibles des presets sont des triplets **sRGB 8 bits**. Le kit
les linéarise une seule fois avant de construire les shaders. Ne jamais
copier directement une couleur relevée dans une image vers une entrée BSDF :
elle sortirait trop sombre. Les contrôles de figure, de pores, de contraste
des plis et d'irrégularité des lignes de colle doivent rester effectifs même
quand un preset fournit une palette explicite.

Avant de monter le studio, isoler la collection racine du produit :

```python
import studio_kit as S
S.isoler_collection_produit("MON_PRODUIT")
```

Cela masque les meshes des produits rendus plus tôt dans la même session
Blender. Les lampes, caméras et éléments de studio créés ensuite restent
visibles.

## Conventions

- **1 unité Blender = 1 mm**, `scale_length = 0.001`. Ne pas travailler en mètres : les booléens sur des rainures de 0,4 mm deviennent fragiles.
- Repère type d'un meuble : **X = profondeur, Y = largeur, Z = hauteur**. Y=0 sur la face extérieure du panneau gauche, ce qui rend toutes les cotes de largeur lisibles directement.
- Un plan 2D en `(X, Y)` où Y est la hauteur se mappe en `(X, Z)` Blender ; l'épaisseur s'extrude sur Y. C'est ce que fait `make_prism(..., axis='Y')`.
- Nommer les objets avec le code de la pièce du plan (`P03_Plateforme...`) : le contrôle et les échanges avec Gabriel s'y réfèrent.
- Le quart-de-rond des arêtes est un modificateur Bevel **non appliqué** : les cotes du maillage restent nominales et mesurables.

## Pièges qui font perdre une heure

Lire `references/pieges-blender.md` avant de déboguer un booléen. En résumé :

| Symptôme | Cause | Correctif |
|---|---|---|
| Pièce vide, ou seul le « négatif » subsiste | cutter auto-intersectant | `mod.use_self = True` |
| Tous les booléens s'inversent | prisme extrudé aux normales retournées | tester `bm.calc_volume(signed=True) < 0` |
| Rendu basculé de 45° | `to_track_quat('-Z', 'Z')` | second argument `'Y'` |
| Rainures invisibles au rendu | éclairage frontal plat | ombrage `SOLID` + cavity, ou vue rasante |
| **Le modèle disparaît quand on dézoome** | clipping réglé sur **un seul** des 10 espaces de travail, ou `scale_length` resté à 1.0 | `K.regler_vues_mm()` + vérifier `scale_length == 0.001` |
| **Le rendu ignore la caméra qu'on vient de déplacer** | `render.opengl()` rend le viewport | `view_context=False`, puis `scene.display.shading` |
| Un objet manque au rendu alors qu'il existe | Workbench lit `diffuse_color`, pas le BSDF | `mat.diffuse_color = (...)` — et vérifier l'objet numériquement avant de le croire absent |
| Une modification du kit en staging ne change rien | `importlib.reload()` conserve l'origine du module déjà chargé | retirer les kits de `sys.modules`, réimporter, puis vérifier `module.__file__` |

Ces correctifs sont déjà dans `cnc_kit.py` — les garder en utilisant le kit plutôt qu'en réécrivant du bmesh à la main.

## Produire les photos produit sans couche IA

La photo commerciale doit être reproductible depuis le modèle Blender seul.
Une image générée peut servir de référence de **teinte, fond et ambiance**,
jamais de maillon requis dans la chaîne de production et jamais d'autorité
géométrique.

```python
import materials_kit as MAT
import studio_kit as S

S.isoler_collection_produit("MON_PRODUIT")
objets = [
    o for o in bpy.data.objects
    if o.type == 'MESH' and not o.hide_render
]
MAT.appliquer_scene(objets)
sc = S.studio(
    objets=objets,
    direction=(-1.4, -2.0, 0.75),
    preset="packshot",
    samples=320)
rapport = S.prise_de_vue(
    sc, r"D:\projet\rendus\master.png",
    res=(1400, 1400), auto_expo=True)
```

`studio_kit.py` est la seule source de vérité pour le fond, les lampes,
l'exposition et l'ombre de contact. Tout y est calculé depuis la boîte
englobante et la direction de vue :

- le fond utilise une couleur sRGB explicite et ne suit pas l'exposition du
  produit ;
- le remplissage d'ouverture et l'ambiance ouvrent les cavités sans lampe
  codée pour une tablette précise ;
- une source haute révèle les faces horizontales sans éclaircir toutes les
  parois ;
- le sol est uniquement un Shadow Catcher Cycles, composé sur le fond uni :
  aucune géométrie de cyclorama ne peut créer une ligne d'horizon ;
- l'exposition se mesure sur le produit seul avec un masque alpha. Vérifier la
  couverture du masque avant de croire une métrique trop bonne.

Ne pas corriger un intérieur sombre en augmentant globalement l'albédo du
bois, `shadow_lift` ou l'exposition. Comparer séparément face extérieure,
tablette horizontale, cavité profonde, chant, tourillon, fond et ombre. Une
image IA peut éclairer deux tablettes de façon physiquement contradictoire :
viser son ambiance, pas une égalité de luminance impossible.

Le pipeline historique d'images générées peut rester disponible pour des
essais créatifs, mais il est optionnel et n'entre pas dans la validation d'un
livrable produit.

## Fabricabilité : combien par feuille, et ce que ça coûte

`scripts/fab_kit.py` répond aux questions qui décident du prix, sans connaître
le produit : nesting avec **imbrication tête-bêche**, balayage des formats de
feuille, répartition du coût, distances des perçages aux bords, épaisseurs de
panneau compatibles avec la quincaillerie.

```python
from fab_kit import Piece, par_feuille, balayer_formats, controle_bords
# biais : déport du bord incliné — deux pièces retournées s'emboîtent
PIECES = [Piece("flanc", 460, 880, qte=2, biais=185, groupe='grande'), ...]
par_feuille(PIECES, "4x8")     # -> 3 produits par feuille
```

**Le rectangle englobant ment sur toute pièce trapézoïdale.** Une paire
retournée occupe `2*larg - biais`. Sur la tour, l'ignorer plafonnait la
profondeur à 406 mm au lieu de 460. Et **jamais de taux d'imbrication
forfaitaire** pour chiffrer la matière : on achète des feuilles entières,
seul un nombre entier de produits par feuille compte.

## Produit réglable ou convertible

Trois hauteurs de plateau, un sommier à plusieurs niveaux, un lit qui se
convertit : lire **`references/produit-reglable.md`**. Ce n'est pas un module
ordinaire avec une variable de plus.

La règle tient en une ligne : **tout ce qui n'est pas la pièce mobile se cale en
dur sur la position la plus exigeante.** Les panneaux sont usinés une seule
fois ; dès qu'une cote de panneau dérive du réglage, on fabrique N produits
différents au lieu d'un produit réglable. Le test qui les trouve :

```bash
grep -n "SUPPORT\|REGLAGE" build_module.py   # chaque occurrence hors
                                             # de la pièce mobile est un défaut
```

Le reste de la référence couvre les perçages inutilisés (cache-trous : c'est de
la sécurité, pas de la finition), pourquoi boulonner plutôt qu'usiner une
feuillure, comment ranger une pièce démontée **sur** le produit pour qu'elle ne
se perde pas, et l'avertissement gravé qu'exige toute combinaison de réglages
dangereuse qu'aucune pièce ne peut interdire.

## Faire un autre produit

Le kit ne connaît rien à la tour d'apprentissage : il ne fournit que des primitives d'ébénisterie CNC (rainure, trou lamé, logement d'écrou barillet, rainures antidérapantes, profil à coins arrondis, contrôle). Pour un nouveau produit :

1. lire **`references/ajouter-un-module.md`** — l'architecture en quatre fichiers ;
2. copier `scripts/gabarit_produit.py` dans le dossier du projet ;
3. remplir PARAMÈTRES / PIÈCES / ASSEMBLAGE, et écrire le `module.py` que lit `fab_kit` ;
4. lire `references/exemple_tour_petit_eveil.py` pour un cas complet (panneaux profilés, 3 configurations de hauteur, 28 boulons).

Si le produit n'est pas en panneaux (tube, tôle pliée, pièce tournée), le kit ne s'applique pas — seules `setup_scene_mm`, `check`, `studio` et `render_views` restent utiles.

## Livrables attendus

Dans le dossier du projet : le `.blend`, le script générateur (c'est lui la source, pas le `.blend`), un dossier `rendus/`. Et dans la réponse : le tableau de contrôle des cotes, plus la liste des incohérences relevées dans le plan. Gabriel veut ces écarts signalés, pas silencieusement corrigés.
