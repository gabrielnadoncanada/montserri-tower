# Ajouter un module produit

Le principe reste le même d'un produit à l'autre : la skill fournit toute la
mécanique, **un module ne déclare que ses cotes et ses règles propres.**

## Le partage

| couche | où | rôle |
|---|---|---|
| `cnc_kit.py` | skill | géométrie : rainures, perçages, lamures, quincaillerie, contrôle métrologique, rendus |
| `fab_kit.py` | skill | fabricabilité : nesting, formats de feuille, coût, distances au bord, épaisseurs |
| `generate_images.mjs` | skill | images produit, avec passe matière |
| `module.py` | projet | **le seul fichier vraiment à écrire** : cotes et pièces |
| `build_*.py` | projet | assemblage dans Blender, appelle `cnc_kit` |
| `audit_*.py` | projet | règles de sécurité **propres au produit** |

## Un nouveau module en quatre fichiers

```
<produit>/
  module.py           cotes, pièces à plat, perçages, coûts
  fabricabilite.py    générique — se copie tel quel
  build_<produit>.py  géométrie Blender (partir de gabarit_produit.py)
  product-lock.json   verrou pour la génération d'images
```

`fabricabilite.py` ne connaît aucune cote : il lit `module.py` et appelle
`fab_kit`. **On le copie sans le modifier.**

## Ce que `module.py` déclare

```python
from fab_kit import Piece

PIECES = [
    # biais : déport du bord incliné. Deux pièces retournées s'emboîtent,
    # une paire occupe 2*larg - biais. C'est gratuit et ça change tout.
    Piece("flanc", 460.0, 880.0, qte=2, biais=185.0, groupe='grande'),
    Piece("plateau", 275.0, 376.0, qte=1),
]
CONTOUR = [(0, 0), (460, 0), (460, 880), (185, 880)]
OUVERTURES = [(x0, x1, z0, z1, rayon), ...]
PERCAGES = [("nom", x, z), ...]
```

`groupe='grande'` force une pièce à être placée en rangées plutôt qu'en
bandes. Sans lui, `fab_kit` déduit du rapport de surface (seuil 0,55).

## Les trois pièges déjà payés

**Le rectangle englobant ment.** Une pièce trapézoïdale s'imbrique avec sa
jumelle retournée. Sur la tour, l'ignorer plafonnait la profondeur à 406 mm
au lieu de 460 — 54 mm et la moitié de la stabilité, perdus pour rien.
Déclarer le `biais` dès le départ.

**Le taux d'imbrication forfaitaire ment aussi.** On achète des feuilles
entières : seul un nombre **entier** de produits par feuille compte, et entre
2 et 3 il n'y a rien. `cout_direct()` prend `produits_par_feuille`, jamais un
pourcentage.

**Le seuil grande/petite décide du résultat.** Une pièce moyenne classée
« grande » monopolise une rangée et fait chuter le compte. En cas de doute,
lancer `par_feuille()` avec et sans `groupe='grande'` et comparer.

## Ce qui reste propre à chaque produit

Tout ce qui touche à l'usage : charges, stabilité, ergonomie, règles de
sécurité. Sur un meuble où un enfant monte, ça veut dire basculement,
emprisonnement, hauteurs de montée, anthropométrie — voir les études du projet
`montsorri-tower` comme exemple, mais **ne pas les copier telles quelles** :
un bureau ou une étagère n'ont pas les mêmes questions.

## Vérifier qu'un module tient

```bash
python fabricabilite.py      # nesting, formats, coût, bords, épaisseurs
```

puis dans Blender, le build du produit — qui doit finir par `CONTROLE OK`.
