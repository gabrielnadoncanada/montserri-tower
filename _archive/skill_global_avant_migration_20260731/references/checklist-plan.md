# Checklist d'audit d'un plan de fabrication

À passer **avant** de modéliser. Chaque point ci-dessous a déjà attrapé une
erreur réelle. Signaler les écarts à Gabriel, ne pas les corriger en silence :
le plan part chez un fabricant, la version corrigée doit être la sienne.

## Cohérence dimensionnelle

- [ ] Largeur totale = largeur intérieure + 2 × épaisseur ?
- [ ] Les pièces qui entrent en rainure font-elles bien
      `largeur intérieure + 2 × profondeur de rainure` ?
- [ ] Chaque pièce : `x1 - x0` égale-t-il la dimension annoncée dans la liste de
      découpe ?
- [ ] Bas de rainure = hauteur de surface − hauteur de rainure ? (recalculer
      toutes les lignes du tableau, pas seulement une)
- [ ] Les traverses restent-elles dans le contour du panneau, congés compris ?

## Collisions

- [ ] **Rainures qui se croisent** — le défaut le plus fréquent des plans
      multi-configurations. Lancer `K.check_dado_conflicts()`. Deux rainures
      débouchantes de hauteurs proches fusionnent : la pièce du dessus perd son
      appui et ne tient plus que sur ses boulons, ce qui contredit en général
      l'article « les rainures supportent la charge verticale » du plan.
      Écart minimal à exiger entre deux niveaux : la hauteur d'une rainure.
- [ ] Un perçage tombe-t-il dans une rainure d'une autre configuration ?
- [ ] Logement d'écrou et perçage de chant se rencontrent-ils réellement ?

## Quincaillerie

- [ ] Longueur du boulon ≥ épaisseur du panneau + distance au centre de l'écrou.
- [ ] Diamètre de la rondelle vs diamètre de la lamure. Une rondelle large M6
      (≈ Ø18) n'entre pas dans une lamure Ø12.
- [ ] Longueur de l'écrou barillet vs profondeur du logement. Un cross-dowel
      standard fait 20 mm : impossible dans un panneau de 18 mm, il faut un
      modèle court.
- [ ] Total de la nomenclature = nombre de points de fixation comptés pièce par
      pièce ?

## Nommage et repérage

- [ ] Le même code de pièce désigne-t-il la même chose dans toutes les sections ?
      (vu : « barre de sécurité arrière » dans la liste de découpe, « côté
      entrée » dans la section des positions — ce sont des faces opposées)
- [ ] L'origine et le sens des axes sont-ils explicites ? Sinon les fixer et
      l'écrire dans la réponse.

## Cotes issues d'une norme : vérifier le DATUM avant de dimensionner

Le point le plus coûteux de tous, parce qu'il ne produit aucune erreur — juste
un produit faux, et un audit qui le déclare conforme.

- [ ] **Depuis quoi la cote est-elle mesurée ?** Lire l'article, pas un résumé.
      Vécu : les 660 mm de hauteur de côté d'un lit d'enfant se mesurent depuis
      *la face supérieure du support de matelas*, pas depuis le dessus du
      matelas. 130 mm d'écart. J'avais fait grossir le lit de 880 à 1000 mm sur
      cette lecture, soit 0,5 m² de panneau et 4 kg pour rien — et l'audit
      affichait « conforme » du début à la fin, puisqu'il appliquait le même
      datum faux.
- [ ] **Écrire le datum dans le code**, en commentaire, à l'endroit du contrôle.
      Une constante nommée `COTE_MINI = 660` ne dit pas d'où on mesure.
- [ ] Séparer dans la sortie d'audit **le critère légal** et le repère parlant.
      Sur le lit : la hauteur au-dessus du *support* est la règle, celle
      au-dessus du *matelas* est ce que le parent voit. Afficher les deux,
      marquer clairement laquelle engage.
- [ ] Un audit trop strict n'est pas « prudent » : il fait grossir, alourdir et
      renchérir le produit sans rien apporter, et il est aussi faux qu'un audit
      trop laxiste.

## Confronter les contraintes aux produits réels du marché

Test de cohérence gratuit, à faire **avant** de dimensionner. Relever les cotes
publiées de deux ou trois concurrents et les passer dans l'audit.

**Si un produit vendu depuis des années échoue au contrôle, c'est le contrôle
qui est faux.** C'est exactement comme ça que l'erreur de datum ci-dessus a été
trouvée : les cotes publiées d'un concurrent (barrière 876 mm, sommier haut à
559 mm) étaient impossibles sous mon critère. Un fabricant établi ne vend pas un
produit non conforme à grande échelle.

Le relevé sert aussi à cadrer les choix : sur le lit, la position haute est
passée de 480 à 550 mm parce que le meilleur du marché était à 559 — même
conformité, meilleur confort, zéro coût.

## Points à remonter même s'ils ne bloquent pas la modélisation

- Perçages des configurations non montées : ils restent ouverts et traversants
  sur le produit fini (aspect, propreté, entrée de poussière).
- Hauteur des barres de sécurité par rapport à la plateforme dans **chaque**
  configuration, pas seulement celle qui est modélisée.
- Toute norme citée par le plan : la rappeler mais ne jamais affirmer la
  conformité — un modèle 3D ne démontre rien en matière de sécurité.
