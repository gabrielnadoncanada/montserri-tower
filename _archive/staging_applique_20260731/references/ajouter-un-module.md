# Ajouter un module produit

Un produit ne déclare que ses cotes, son assemblage, ses règles de sécurité et
ses cadrages. La géométrie, les matériaux, le studio et la fabricabilité sont
partagés.

## Le partage

| couche | où | rôle |
|---|---|---|
| `cnc_kit.py` | skill | géométrie, usinages, quincaillerie et métrologie |
| `materials_kit.py` | skill | bouleau, hêtre, chants, PBR et axes du fil |
| `studio_kit.py` | skill | fond, éclairage, exposition et ombre de contact |
| `fab_kit.py` | skill | nesting, feuilles, coûts et distances aux bords |
| `module_<produit>.py` | projet | source unique des cotes et pièces |
| `build_<produit>.py` | projet | assemblage Blender paramétrique |
| `audit_<produit>.py` | projet | règles de sécurité propres au produit |
| `rendu_photo_<produit>.py` | projet | collection, directions et cadrages seulement |

## Les cinq fichiers du produit

```text
module_<produit>.py
build_<produit>.py
audit_<produit>.py
fabricabilite.py
rendu_photo_<produit>.py
```

`fabricabilite.py` ne connaît aucune cote : il importe le module et appelle
`fab_kit`. Le script photo ne contient aucune couleur ni aucune lampe.

## Construction

Dans `module_<produit>.py`, déclarer toutes les cotes et les pièces à plat :

```python
from fab_kit import Piece

PIECES = [
    Piece("flanc", 460.0, 880.0, qte=2,
          biais=185.0, groupe="grande"),
    Piece("plateau", 275.0, 376.0, qte=1),
]
```

Dans le build, étiqueter chaque pièce de bois au moment de la créer :

```python
MAT.etiqueter_contreplaque(
    panneau, axe_epaisseur="Y", axe_fil="Z", epaisseur=18.0)
MAT.etiqueter_hetre(tourillon, axe_fil="Y")
```

Finir le build par `K.check(...)`. Un module n'est pas valide avant
`CONTROLE OK`.

## Rendu

Le script photo reconstruit le produit, isole sa collection, applique les
matériaux communs, puis monte le studio commun :

```python
S.isoler_collection_produit("MON_PRODUIT")
objets = [o for o in bpy.data.objects
          if o.type == "MESH" and o.name.startswith(PREFIXE)]
MAT.appliquer_scene(objets)
sc = S.studio(
    objets=objets, direction=(-1.4, -2.0, 0.75),
    preset="packshot", samples=320)
S.prise_de_vue(sc, chemin, res=(1400, 1400), auto_expo=True)
```

Seuls la direction, le centre visé, la focale et le champ appartiennent au
produit. Toute lumière, teinte, rugosité ou correction d'intérieur appartient
aux kits communs.

## Fabricabilité

Le rectangle englobant ment pour une pièce trapézoïdale. Déclarer le `biais`
dès le départ : deux pièces retournées occupent `2 * largeur - biais`.
Ne jamais chiffrer avec un taux d'imbrication forfaitaire; compter un nombre
entier de produits par feuille.

## Validation minimale

1. exécuter le build dans Blender et lire `CONTROLE OK`;
2. exécuter l'audit propre au produit;
3. lancer `fabricabilite.py`;
4. rendre un packshot et une macro de matériau;
5. vérifier visuellement fond, face, chant, cavité, pièce en bois massif et
   ombre de contact;
6. lancer le validateur commun sur les produits existants avant de modifier
   un preset partagé.
