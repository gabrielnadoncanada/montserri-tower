# Pièges Blender/bmesh rencontrés et validés

Tous ces cas ont été diagnostiqués en conditions réelles (Blender 5.1, via MCP).
Les correctifs sont intégrés à `cnc_kit.py`.

## 1. Le booléen silencieux — `use_self`

**Symptôme.** `apply_boolean` s'exécute sans erreur, mais la pièce ressort vide
(`dimensions == (0,0,0)`) ou réduite au *complément* du cutter (on obtient les
bouts de cylindres qui dépassaient hors de la pièce).

**Cause.** Le cutter contient des volumes qui s'auto-intersectent. C'est le cas
normal dès qu'on regroupe les coupes dans un seul maillage :
- une lamure Ø12 coaxiale à son trou Ø6,5 ;
- deux rainures de configurations différentes qui se croisent.

Le solveur EXACT ne traite pas les auto-intersections tant que `use_self` est
faux, et ne le signale pas.

**Correctif.**
```python
mod.solver = 'EXACT'
mod.use_self = True          # indispensable
```
Vérifié : avec `use_self=True`, un cutter de 9 boîtes + 52 cylindres passe.
Le solveur `MANIFOLD` fonctionne aussi et est plus rapide, mais il est plus
exigeant sur l'entrée.

**Leçon générale.** Un booléen raté ne lève jamais d'exception. Ne jamais
conclure sans mesurer la bounding box après coup (`K.check`).

## 2. Normales retournées après `extrude_face_region`

**Symptôme.** Tous les booléens s'inversent : la différence garde la matière
qu'on voulait enlever.

**Cause.** `bmesh.ops.extrude_face_region` laisse la face d'origine orientée
vers l'intérieur. `recalc_face_normals` ne suffit pas toujours.

**Correctif.** Tester le volume signé et retourner :
```python
if bm.calc_volume(signed=True) < 0.0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
```

## 3. Sens de parcours des arcs de congé

**Symptôme.** Polygone auto-intersectant, prisme aberrant.

**Cause.** En parcourant un polygone, on arrive d'un sommet et on repart vers le
suivant : l'arc doit aller du point de tangence côté *précédent* vers celui côté
*suivant*. Inverser l'arc produit un contour en zigzag.

**Rappel de cote.** Un profil `0..560` avec R25 au coin ne touche plus `x=0` :
la bounding box mesure `554,34` et non `560`. C'est géométriquement correct, ce
n'est pas un bug à corriger.

## 4. Caméra basculée

`to_track_quat('-Z', 'Z')` : le second argument est l'axe « haut » local. Mettre
`'Z'` est dégénéré (c'est déjà l'axe de visée) et donne un roulis arbitraire.
Toujours `to_track_quat('-Z', 'Y')`.

## 5. Rainures invisibles au rendu

Une rainure de 6 mm dans un panneau, vue de face avec un éclairage diffus, ne
produit aucun contraste. Ne pas en conclure qu'elle est absente : vérifier
numériquement (répartition des Y des sommets, volume) puis visuellement en
ombrage `SOLID` + `show_cavity` en vue rasante.

```python
sp.shading.type = 'SOLID'; sp.shading.show_cavity = True
sp.shading.cavity_type = 'BOTH'
```

## 6. Clipping en millimètres — il y a DIX vues 3D, pas une

**Symptôme.** « Quand je zoome / dézoome le modèle disparaît. » Signalé trois
fois sur le même projet, malgré un correctif à chaque fois.

**Cause 1 — la portée.** Blender ouvre **dix espaces de travail** par défaut
(Layout, Modeling, Sculpting, UV Editing, Texture Paint, Shading, Animation,
Rendering, Compositing, Geometry Nodes, Scripting). Chacun a sa propre vue 3D
avec son propre clipping. Régler `bpy.context.screen` ne corrige que l'onglet
affiché : le modèle redisparaît dès qu'on change d'onglet. Il faut parcourir
`bpy.data.screens`.

**Cause 2 — l'échelle.** Si `scene.unit_settings.scale_length` vaut 1.0, Blender
lit les unités comme des **mètres** : un lit de 1382 unités devient 1382 m et
sort du `clip_end` par défaut (1000) immédiatement. Toujours vérifier, c'est une
ligne :

```python
print(bpy.context.scene.unit_settings.scale_length)   # doit valoir 0.001
```

**Correctif.** `K.regler_vues_mm()` — dix vues + toutes les caméras, en un
appel. `setup_scene_mm()` l'appelle déjà. À rappeler après chaque `save_as` ou
ouverture de fichier, car le clipping est stocké **dans le .blend** : un fichier
enregistré avec le mauvais réglage le rejoue à chaque ouverture.

**Diagnostic avant de corriger** — il dit tout de suite laquelle des deux causes
joue :

```python
for scr in bpy.data.screens:
    for a in scr.areas:
        if a.type == 'VIEW_3D':
            sp = a.spaces[0]
            print("%-18s clip %.2f..%.0f  dist %.0f"
                  % (scr.name, sp.clip_start, sp.clip_end,
                     sp.region_3d.view_distance))
```

Si `view_distance > clip_end`, l'objet est derrière le plan lointain. C'est
toute l'explication.

## 7. Le moteur de rendu meurt en cours de session

**Symptôme.** `bpy.ops.render.render(write_still=True)` retourne `{'FINISHED'}`
en 0,01 s, écrit un PNG uniforme, et ce quel que soit le moteur.

**Diagnostic en une ligne** — le test qui tranche :

```python
print(bpy.data.images["Render Result"].size[:])   # (0, 0) => aucun rendu
```

Second test décisif : mettre le World en rouge vif et rendre. Si l'image reste
de la couleur précédente, aucun rendu n'a lieu et tout le reste (matériaux,
compositeur, caméra, moteur) est hors de cause — inutile de le déboguer.

**Cause.** État interne cassé de la session, après une longue série de rendus
pilotés par le MCP. Rien dans le fichier n'est corrompu.

**Correctif.** Sauvegarder le `.blend` (la scène est saine), relancer Blender,
rouvrir. Le script paramétrique permet de toute façon de tout régénérer.

**Ne pas confondre** avec un cadrage raté : vérifier d'abord que le produit est
dans le champ, c'est instantané :

```python
from bpy_extras.object_utils import world_to_camera_view
uv = world_to_camera_view(scn, scn.camera, centre_du_produit)   # 0..1 sur x,y
```

## 8. Un objet géant fausse le cadrage automatique

Un sol ou un capteur d'ombres de plusieurs mètres entre dans la boîte englobante
et fait reculer la caméra jusqu'à rendre le produit invisible. `bounds_of()`
ignore désormais les shadow catchers et les objets nommés `Sol*`.

## 9. Sockets de nœuds : câbler par nom, jamais par indice

Blender 5.x a réordonné les entrées d'`AlphaOver` en `Background` /
`Foreground` / `Factor`, alors que 4.x avait `Fac` / `Image` / `Image`. Un
câblage par indice envoie l'image sur le facteur et produit un aplat de
couleur, sans aucune erreur. Toujours `node.inputs.get("Nom") or node.inputs[i]`.

Même vigilance pour le compositeur : `scene.node_tree` a disparu en 5.x au
profit d'un node group dans `scene.compositing_node_group`, dont l'entrée de
groupe **est** l'image rendue (il n'y a plus de nœud Render Layers).

## 10. `render.opengl()` rend le viewport, pas la caméra

**Symptôme.** On déplace la caméra, on relance le rendu, et on obtient trois
fois exactement la même image. On soupçonne un cache de fichier, on renomme le
PNG, on vérifie la position de la caméra — elle a bien bougé.

**Cause.** `bpy.ops.render.opengl(write_still=True)` rend la **vue 3D courante**.
La caméra de scène est ignorée.

```python
bpy.ops.render.opengl(write_still=True, view_context=False)   # <- la camera
```

**Deux pièges enchaînés derrière le même paramètre :**

1. Avec `view_context=False`, Blender utilise `scene.display.shading`, **pas**
   celui du viewport. Régler le viewport ne change rien au rendu.
   ```python
   scn.display.shading.type = 'SOLID'
   scn.display.shading.color_type = 'MATERIAL'
   ```
2. Le Workbench lit `material.diffuse_color`, **pas** la couleur du BSDF que
   pose `K.mat`. Sans ça, tout sort gris uniforme — j'ai cru qu'un objet
   manquait alors qu'il était là, de la même couleur que le reste.
   ```python
   mat.diffuse_color = (0.24, 0.52, 0.72, 1.0)
   ```

**Leçon.** Avant de conclure qu'un objet est absent d'un rendu, le vérifier
numériquement : nom, bounding box, `users_collection`, `hide_render`. Trois
fois sur quatre il est là et c'est le rendu qui ment.

## 11. Le nettoyage par liste de noms figée ne tient pas

**Symptôme.** Un fichier de production contient des objets d'un autre produit.
Ils apparaissent au fond d'un rendu, souvent en zone sombre, et on croit à un
défaut de géométrie.

**Cause.** Un `for nom in ("LIT", "LIT_01_Tetes", ...)` en tête de script rate
tout ce qui a été créé depuis. Et les objets **déliés de toute collection**
survivent au nettoyage des collections.

```python
for c in list(bpy.data.collections):
    if c.name.startswith(("LIT", "COMPARO")):        # par PREFIXE
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
for o in list(bpy.data.objects):                     # les orphelins aussi
    if o.type == 'MESH' and not o.users_collection:
        bpy.data.objects.remove(o, do_unlink=True)
```

**Effet de bord à connaître.** Si un script auxiliaire (un comparatif, une
planche) crée une collection dont le préfixe est nettoyé par le générateur, sa
référence Python meurt à l'appel suivant : `StructRNA of type Collection has
been removed`. Ne pas garder la collection dans une variable — la reprendre par
`bpy.data.collections.get(nom)` à chaque tour.

**Avant de supprimer**, vérifier que le produit parasite a bien son propre
fichier (`ls *.blend` et comparer les dates). Une fois seulement, supprimer.

## 12. Contraintes du MCP Blender

- Chaque `execute_blender_code` s'exécute dans un espace de noms neuf : **rien ne
  persiste** entre appels (ni fonctions, ni variables). D'où le pattern
  « script sur disque + `exec(compile(open(...)))` ».
- `sys.path.insert` + `import cnc_kit` fonctionne : Blender a un vrai
  interpréteur Python. Toujours `importlib.reload(K)` après avoir édité le kit.
- Éviter `bpy.ops` (dépend du contexte de fenêtre) sauf pour `render.render` et
  `wm.save_as_mainfile`, qui passent bien.
- Pour appliquer un modificateur sans `bpy.ops` :
  `bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph))`.
- La connexion peut tomber en cours de session ; le message est
  « Could not connect to Blender ». Demander à relancer l'addon, le script sur
  disque permet de reprendre sans rien réécrire.

## 13. `importlib.reload()` ne change pas l'origine d'un module

**Symptôme.** Une copie modifiée de `cnc_kit.py`, `materials_kit.py` ou
`studio_kit.py` est placée en tête de `sys.path`, mais les rendus restent
strictement identiques à ceux de la bibliothèque installée.

**Cause.** `importlib.reload(module)` recharge depuis
`module.__spec__.origin`. Il ne refait pas la résolution du nom dans le nouveau
`sys.path`. Dans Blender, un build de produit peut en plus remettre le dossier
global en tête du chemin avant que le test n'importe le studio.

**Correctif.** Retirer explicitement les modules visés du cache, importer les
kits avant le module du produit, puis vérifier leur origine :

```python
import os
import sys

STAGING = r"D:\projet\_staging"
sys.path.insert(0, STAGING)
for nom in ("cnc_kit", "materials_kit", "studio_kit"):
    sys.modules.pop(nom, None)

import cnc_kit
import materials_kit
import studio_kit

for module in (cnc_kit, materials_kit, studio_kit):
    origine = os.path.abspath(module.__file__)
    assert origine.startswith(os.path.abspath(STAGING) + os.sep), origine
```

**Leçon.** Une image identique au pixel près après une modification supposée
visible est d'abord un signal que le mauvais fichier a été chargé. Vérifier
`module.__file__` avant de régler de nouveau le matériau ou l'éclairage.
