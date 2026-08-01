# Tour d'apprentissage Petit Éveil

Produit en contreplaqué de bouleau, 3 configurations de hauteur, conçu pour un
comptoir de cuisine. **Design gelé le 28 juillet 2026.**

## Par où commencer

| fichier | rôle |
|---|---|
| **`SPECS_V0-3.md`** | la référence : cotes, nomenclature, 15 décisions datées avec leurs raisons, audit de sécurité, coûts |
| **`PACK_MARKETING.md`** | où sont les images et comment en refaire |
| `build_tower_V0-3.py` | le générateur paramétrique — construit la tour dans Blender et se contrôle lui-même |
| `audit_V0-3.py` | audit de sécurité, **propre à ce produit** : basculement, emprisonnement, montées |
| `module.py` | les cotes et pièces de la tour — le seul fichier à réécrire pour un autre produit |
| `fabricabilite.py` | **générique** : nesting, formats, coût, distances au bord. Se copie tel quel |
| `rendu_photo_tour.py` | rendu Cycles reproductible de la tour |
| `rendu_photo_lit.py` | rendu Cycles reproductible du lit et de ses configurations |
| `rendu_photo_marchepied.py` | rendu Cycles reproductible du marchepied |
| `rendu_marketing.py` | vues, configurations et macros natives de la tour |
| `assembler_pack.py` | assemblage du pack à partir des seuls rendus Cycles |
| `petit_eveil_tour_V0-3.blend` | le modèle |

## Modules existants

| module | état | specs |
|---|---|---|
| tour d'apprentissage | **design gelé** 28-07-2026 | `SPECS_V0-3.md` |
| lit d'enfant à barreaux | V0.4, **en pause** — 3 hauteurs de sommier + conversion lit bambin, assemblages tête/côté à usiner | `SPECS_LIT_V0-4.md` |
| marchepied deux marches | V0.1, **étude** — audit passé, 6 par feuille, cotes à confirmer sur l'objet | `SPECS_MARCHEPIED_V0-1.md` |

```bash
python fabricabilite.py            # la tour
python fabricabilite.py module_lit # le lit
python audit_lit.py                # conformité réglementaire du lit
```

## Ajouter un autre produit

La mécanique est dans la skill `blender-cnc-meuble` : `cnc_kit` fait la
géométrie, `fab_kit` la fabricabilité. Un nouveau produit se résume à un
`module.py` — ses cotes, ses pièces à plat, ses perçages — plus son propre
audit de sécurité. Mode d'emploi : `references/ajouter-un-module.md` dans la
skill.

```bash
python fabricabilite.py    # combien par feuille, coût, bords, épaisseurs
```

## Refaire la tour

Dans Blender, addon MCP actif :

```python
p = r"D:\laragon\www\montsorri-tower\build_tower_V0-3.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
     {"__name__": "__main__", "__file__": p})
```

Le script **refuse de mentir** : il vérifie les conflits de rainure, puis
compare chaque pièce produite à sa cote attendue. Un `CONTROLE EN ECHEC`
signale une vraie régression, jamais un faux positif.

Changer de configuration : `CONFIG = 'A'` en tête (A haute, B moyenne, C basse).

## Refaire les images produit

Tous les livrables courants sont produits entièrement dans Blender :

```python
p = r"D:\laragon\www\montsorri-tower\rendu_photo_tour.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
     {"__name__": "__main__", "__file__": p})
```

Le script de la tour ne conserve que le cadrage. Le bouleau, le hêtre, les
chants, le fond, les lumières, l'exposition et l'ombre de contact viennent de
`materials_kit.py` et `studio_kit.py`, communs à tous les produits. Une image
générée peut servir de référence d'ambiance, mais elle n'est plus requise pour
fabriquer une image commerciale.

Le lit et le marchepied suivent exactement le même chemin avec
`rendu_photo_lit.py` et `rendu_photo_marchepied.py`. Pour produire le pack
complet de la tour, exécuter `rendu_marketing.py` dans Blender, puis
`python assembler_pack.py`.

## Organisation

| dossier | contenu |
|---|---|
| `photo_tour/` | packshots Cycles actuels, dont `tour_master.png` et les macros de contrôle |
| `pack_final/` | pack courant assemblé uniquement depuis `marketing/` |
| `references_3d_v03/` | anciennes références neutres de géométrie |
| `marketing/`, `refs_mat/` | anciens rendus Blender et études matière |
| `marketing_ai*/` | historique généré, référence d'ambiance seulement |
| `etudes/` | 33 scripts d'analyse — chacun répond à une question tranchée pendant la conception |
| `_archive/` | **supprimable** : images de la V0.1, explorations abandonnées, scripts périmés |

## Les études qui comptent encore

- `etude_imbrication_tete_beche.py` — la découverte qui donne 3 tours par
  feuille : le flanc est un trapèze, deux flancs retournés s'emboîtent.
- `etude_espace_solutions.py` — preuve que l'espace des solutions du
  basculement est épuisé (l'équation n'a que M, d, z).
- `etude_pire_cas.py`, `etude_leviers_bascule.py` — la sécurité, chiffrée.
- `etude_nesting_v2.py`, `etude_formats.py`, `etude_cout.py` — le coût matière
  et pourquoi le format de feuille commande tout.
- `etude_distances_bord.py` — fabricabilité : aucun perçage trop près d'un bord.

## Avant production

Quatre points ouverts, listés en fin de `SPECS_V0-3.md` : format et saignée
réels de l'usine, épaisseur réelle du panneau, gravure des repères A/B/C en
CAM, et surtout **prototype + essai de renversement**. Tous les chiffres de
stabilité sont statiques ; un enfant ne l'est pas.
