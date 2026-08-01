# Pack marketing — Tour Petit Éveil V0.3

Le packshot de production est désormais généré entièrement dans Blender avec
Cycles. Il n'a aucune dépendance à un modèle d'image : une même géométrie, une
même bibliothèque de matériaux et un même preset de studio reproduisent le
résultat.

## Source de vérité

| élément | source |
|---|---|
| géométrie et cotes | `module.py` + `build_tower_V0-3.py` |
| bouleau, hêtre, chants et PBR | `materials_kit.py` partagé |
| fond, éclairage, exposition et ombre | `studio_kit.py` partagé |
| cadrage de la tour | `rendu_photo_tour.py` + `reglages_photo_tour.json` |
| audit visuel local | `rendu_controle_materiau_tour.py` |
| vues, configurations et macros | `rendu_marketing.py` |
| assemblage final | `assembler_pack.py` |

Les images générées historiques servent uniquement de référence de teinte,
de fond et d'ambiance. Elles ne font foi ni pour la géométrie ni pour le
livrable courant.

## Générer les images actuelles

Dans Blender, avec l'addon MCP actif :

```python
p = r"D:\laragon\www\montsorri-tower\rendu_photo_tour.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
     {"__name__": "__main__", "__file__": p})
```

Le résultat principal est `photo_tour/tour_master.png`.

Pour contrôler le placage, les 13 plis, les lignes de colle et le hêtre :

```python
p = r"D:\laragon\www\montsorri-tower\rendu_controle_materiau_tour.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
     {"__name__": "__main__", "__file__": p})
```

Les deux macros produites sont :

- `photo_tour/controle_macro_tourillon.png` ;
- `photo_tour/controle_macro_marche.png`.

Pour générer toutes les vues commerciales, les trois configurations et les
six macros dans `marketing/` :

```python
p = r"D:\laragon\www\montsorri-tower\rendu_marketing.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
     {"__name__": "__main__", "__file__": p})
```

Puis assembler le livrable :

```bash
python assembler_pack.py
```

L'assembleur échoue si une source native manque; il ne possède aucun chemin
de repli vers un ancien rendu.

## Règles à ne pas casser

- Aucun paramètre de matériau ou de lumière ne doit être ajouté au script de
  la tour. Toute correction réutilisable appartient au kit partagé.
- Une couleur relevée dans une image est sRGB ; le kit la linéarise avant de
  l'envoyer au shader.
- L'intérieur ne se corrige pas en augmentant globalement l'exposition ou
  l'albédo. Le studio utilise une ouverture, une ambiance et une source haute
  calculées depuis la boîte englobante.
- L'ombre vient du Shadow Catcher Cycles composé sur un fond uni. Ne pas
  réintroduire un sol ou un cyclorama visible.
- Avant publication, lire `CONTROLE OK`, puis inspecter le master et les deux
  macros. Une belle image ne remplace jamais le rapport métrologique.

## Validation commune

Après toute modification de `cnc_kit.py`, `materials_kit.py` ou
`studio_kit.py`, exécuter `valider_materiaux_communs.py`. La tour, le lit et
le marchepied doivent tous afficher `CONTROLE OK`, puis
`BIBLIOTHEQUE_MATERIAUX_OK`.

Les dossiers `marketing_ai*`, `references_3d_v03/` et les anciens verrous
produit restent un historique traçable. Ils ne sont plus nécessaires pour
regénérer le packshot.
