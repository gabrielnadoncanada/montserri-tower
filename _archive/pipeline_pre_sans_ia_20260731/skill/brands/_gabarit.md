# <Nom de la marque> — direction visuelle

Copier ce fichier en `brands/<slug>.md` puis remplir. Le script
`generate_images.mjs` découpe par titres de niveau 2 : **ne pas renommer les
sections**, elles sont lues par leur nom exact. Rédiger les blocs en anglais :
les modèles d'image suivent mieux une direction photographique en anglais.

## identity

Ambiance générale en trois ou quatre adjectifs, ce que la marque n'est jamais,
et la palette avec codes hexadécimaux. Préciser que le rendu colorimétrique et
la hauteur de caméra restent constants sur toute la série, sinon les images ne
se lisent pas comme une même prise de vue.

## scene neutral

Le décor des packshots et vues techniques. Typiquement un fond continu uni, une
ombre de contact légère, aucun accessoire. Dire explicitement que rien ne doit
masquer le produit.

## scene lifestyle

Le décor des mises en situation : pièce, murs, mobilier, textiles, objets
autorisés et leur nombre. Interdire qu'un accessoire couvre une ouverture, une
pièce de quincaillerie, un mécanisme, un pied ou une arête importante.

## materials

Comment les matières doivent apparaître : essence, grain, chants visibles,
niveau de brillance, matières d'accompagnement. Rester cohérent avec le verrou
produit — la marque ne change jamais un matériau défini par le produit.

## lighting

Nature et direction de la lumière, douceur des ombres, température, grain,
profondeur de champ. Lister ce qu'il faut éviter (HDR, contraste dur, sources
artificielles visibles, sursaturation).

## human interaction

Qui peut apparaître, sous quelles conditions. Toujours une personne fictive.
Posture, anatomie, regard, vêtements. Exiger que le produit reste entièrement
visible et compréhensible pendant l'interaction.

## negative

Liste à puces de tout ce qui doit être absent de l'image. Y mettre au minimum :
typographie générée, logo inventé, prix, interface, filigrane, annotation
technique, cote, anatomie déformée. Le script ajoute déjà les interdits
géométriques issus du verrou produit.

## hard failures

Ce qui fait rejeter l'image quel que soit le reste. Sert à la relecture, pas au
prompt.
