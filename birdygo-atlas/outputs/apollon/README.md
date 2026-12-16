# BirdyGo Atlas · Cadre Apollon V1

Prototype du 16 décembre 2026 pour Nielsen Apollon 30 × 40 cm en portrait, Seeed EE02 Spectra 6 de 13,3 pouces et Xiaomi P16ZM. Cette version remplace tous les essais décrits dans le journal.

[Film vertical · 20 s](BirdyGo-Atlas-9x16.mp4) · [Montage interactif](Montage.html) · [Fixations interactives](Fixations.html)

![Dos du cadre](Dos.png)

## Reprendre sur le PC fixe

Télécharger ce dossier ou extraire le ZIP fourni dans la conversation. Ouvrir les deux fichiers HTML directement dans un navigateur avec WebGL. Chaque fichier contient ses données 3D et fonctionne hors connexion. Dans Montage, les onglets Socle seul et Assemblage montrent les pièces. Dans Fixations, le curseur fait apparaître les zones de collage et les anneaux.

1. Ouvrir [01-Socle.3mf](impression/01-Socle.3mf) puis [02-Capot-et-clips.3mf](impression/02-Capot-et-clips.3mf) dans Bambu Studio pour deux impressions distinctes. Les mêmes quatre pièces sont réunies dans [Atlas-V1-X1C.3mf](impression/Atlas-V1-X1C.3mf) pour un seul plateau plus serré. Choisir une seule méthode.
2. Les 3MF sont géométriques, en millimètres, sans profil ni G-code. Sélectionner la X1 Carbon et le filament utilisé. Si les objets sont regroupés, les séparer en objets pour conserver les quatre pièces indépendantes. Vérifier les positions, la zone d’exclusion, la purge et les bordures dans l’aperçu du tranchage. Les [STL](impression/) sont une solution de repli. Imprimer deux exemplaires du clip.
3. Pour un premier essai, commencer par un clip en PETG sur le côté comme exporté. Point de départ proposé pour les pièces, buse de 0,4 mm, couches de 0,2 mm, trois parois. Examiner les petits surplombs des crochets et les trous avant de lancer. Capot face gravée vers le plateau.
4. Essayer à sec sans écran fragile. Mesurer les trois entraxes de la carte, le câble, les clips et la position des languettes. Aucune découpe du fond ne doit être déduite des anciennes images ou des anciens gabarits.

## Assemblage

- Socle monobloc de 192,2 × 196 × 14,4 mm. Le support vertical à gauche rejoint le boîtier en L par deux ponts. Capot de 169 × 88 × 2,2 mm. Position indicative du centre de la batterie, 55 mm à gauche et 39 mm sous le centre du panneau vu de dos.
- Nouvelle fixation EE02 à trois plots coniques nervurés. Entraxes nominaux de 74,9 et 36,2 mm. Avant-trous de 1,6 mm, profondeur de 4,45 mm avec entrée évasée. Pas d’inserts thermiques sur cette version. Tester des vis pour plastique de diamètre 2 mm dont la pénétration réelle reste inférieure à la profondeur utile après traversée de la carte. Ne pas forcer.
- Présenter la dalle centrée puis la nappe et son connecteur sans traction ni pli vif. Vérifier la sortie USB-C et les boutons. Fixer le capot par quatre vis pour plastique de 2,5 × 8 mm à tête basse après essai. Les dessins de la carte et de la nappe sont simplifiés.
- Xiaomi verticale, prises vers le haut, deux clips amovibles. Le câble USB-C vers USB-C représenté suit environ 26 cm de cordon souple, hors fiches. Essayer un câble voisin de 30 cm. La grosse fiche USB-A modélisée touche une butée. Tester l’alimentation sur plusieurs réveils avant suspension, la batterie externe peut couper la sortie pendant la veille.
- Profondeur mesurée derrière le panneau de 19 mm. Hauteur nominale de 18,3 mm avec adhésif de 0,5 mm, jusqu’à 18,6 mm avec le jeu des clips. Vérifier à la règle en conditions réelles, avec les têtes de vis et le câble.

## Fixation à confirmer avant suspension

Six bandes de 0,5 mm sont simulées, trois sous la batterie et trois sous le boîtier. Leur tenue dépend du produit et de la cohésion du fond. [Préparation des surfaces selon 3M](https://www.3m.com/3M/en_US/bonding-and-assembly-us/resources/full-story/?storyid=b3996cbd-9954-455f-8e72-88e452ca38c0). Tester hors du mur et sans la dalle. Ne pas suspendre si le fond se délamine ou si le socle bouge.

Les deux anneaux en D illustrés se fixent sur les montants latéraux, avec deux points de suspension de niveau. Les patins bas compensent le décalage. Vérifier matière et largeur des montants, longueur des vis, masse totale, capacité des accroches et ancrages adaptés au mur. Les positions et la visserie sont illustratives. Aucun perçage à travers l’écran. La charge admissible du cadre reste inconnue.

![Vue éclatée](Eclate.png)

## Sources et contrôles

Dans [sources](sources/), installer Node.js et Python, puis lancer dans ce dossier les commandes suivantes. Elles régénèrent les maillages et les fichiers d’impression.

~~~sh
npm install --no-save manifold-3d@4.0.0
python -m pip install numpy pillow
node build.mjs
python export.py
~~~

Le générateur construit les pièces à partir de primitives et du logo BirdyGo Atlas. Les anciens projets WALLY et leur maillage ne sont pas inclus. Les cotes d’interface retenues pendant les essais ont été conservées. Les vues HTML contiennent une copie figée des maillages et [Three.js](../../sources/LICENSE-three.txt). Les vues et le film ne sont pas régénérés par ces commandes.

Vérifications numériques effectuées sur les maillages, les volumes de passage simplifiés et la disposition à plat. Aucune impression, validation mécanique, mesure d’autonomie ni découpe physique réalisée. Les anciens choix et liens locaux cités dans les échanges sont historiques.
