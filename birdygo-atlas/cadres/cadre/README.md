# BirdyGo Atlas · Cadre

[Éditeur 3D](https://birdygo.app/atlas/cadre/) · [Gabarits](https://birdygo.app/atlas/cadre/#gabarits) · [Atelier](../../) · [STL et 3MF](impression/) · [Sources](sources/)

Prototype du 16 décembre 2026 pour Nielsen Apollon 30 × 40 cm en portrait, Seeed EE02 Spectra 6 de 13,3 pouces et Xiaomi P16ZM. Cette version remplace tous les essais décrits dans le journal.

[Patron du passe-partout sur 4 feuilles A4](Passe-partout-A4.pdf) · [Guide de découpe et gabarit A4](Guide-cadre-A4.pdf) · [Film vertical · 20 s](vues/BirdyGo-Atlas-9x16.mp4) · [Vue 3D complète](vues/Montage.html)

![Dos du cadre](vues/Dos.png)

<a id="pied-b-et-logo-birdygo"></a>

## Pied ovale et logo BirdyGo

[Voir les ouvertures en 3D](https://birdygo.app/atlas/cadre/#pied) · [Pied seul pour X1C](impression/Pied-B/Pied-central-B.3mf) · [STL](impression/Pied-B/Pied-central-B.stl)

[![Les deux ouvertures ovales et les nervures du pied central](vues/Pied-ovale.png)](https://birdygo.app/atlas/cadre/#pied)

Dans **Réglages**, sélectionner **1 pied central**, **USB-C seul** et **Pied seul**. La profondeur et l’inclinaison modifient le modèle téléchargé. Conserver le flanc posé sur le plateau pour imprimer la nervure en pente sans supports.

Pour la version 30 mm à 9°, Bambu Studio estime **236,7 g de PETG en 7 h 54** hors logo sur X1C, buse de 0,4 mm, couches de 0,2 mm, cinq parois et remplissage gyroïde à 20 %. Vérifier le tranchage après toute modification des cotes. La rigidité sous charge reste à tester sur la pièce imprimée.

[Projet X1C du cadre sans capot](../../impression/BirdyGo-Atlas-Cadre-X1C.3mf) · [Pied ovale et logo séparés](impression/Pied-B/) · [Voir la façade en 3D](https://birdygo.app/atlas/cadre/#logo)

Le pied central USB-C fait 56 mm de large. La version fournie correspond à une baguette de 30 mm et une inclinaison de 9°. Imprimer le pied sur le flanc et le logo à plat, décor contre le plateau. Glisser le logo BirdyGo Atlas de 56 × 15 mm par le côté de la rainure, puis aligner les extrémités. Le logement de 1,6 mm de profondeur laisse 0,15 mm de jeu en haut et en bas. Tester à sec sans forcer.

[![Logo BirdyGo Atlas encastré dans le pied](vues/Logo-pied-B.png)](https://birdygo.app/atlas/cadre/#logo)

## Configurer et télécharger les pièces

[![Cadre noir mat sur pied ovale et réglages de couleur](vues/Editeur-cadre.png)](https://birdygo.app/atlas/cadre/)

Dans **Réglages**, ajuster indépendamment **Couleur du cadre** et **Couleur du pied**. Par défaut, la baguette est noir mat et le pied bleu marine. La teinte du pied s’applique aussi au fond du logo et aux deux pieds latéraux si cette option est sélectionnée.

Chaque palette propose sept teintes et une couleur personnalisée avec **+**. Le navigateur mémorise les choix. Les STL et les 3MF restent identiques. Dans Bambu Studio, associer le pied et le fond du logo à la même bobine.

Pour travailler hors ligne, télécharger [l’éditeur autonome](vues/Editeur-cadre.html) et ouvrir le fichier HTML dans un navigateur WebGL. Choisir un pied central ou deux pieds latéraux, puis la batterie Xiaomi ou une alimentation USB-C externe. La vue **Module** montre le montage arrière. La vue **Socle** isole la pièce à imprimer.

- Mesurer la profondeur de la baguette avant de choisir la gorge du pied. La valeur initiale de 30 mm est une hypothèse. La gorge ajoute 0,4 mm de jeu pour le pied central (56 mm en USB-C, 84 mm avec batterie) ou 0,8 mm pour les deux pieds. La vue **Appui du pied** masque les montants pour montrer le contact de l’arche sur le panneau au-dessus du boîtier. Vérifier le retrait du fond de 19 mm et sa rigidité avant montage. Vérifier la stabilité avec le cadre vide, particulièrement sur un pied central.
- En USB-C seul, le pied ovale reçoit le logo coulissant. Avec la Xiaomi, imprimer aussi la rallonge du plateau 05. La faire coulisser latéralement dans la queue d’aronde avant de poser le cadre, jusqu’à aligner les flancs. Contrôler le maintien de la jonction et le passage du câble. Ne pas utiliser si le panneau fléchit ou si le pied touche un composant.
- Les vues **Cales** et **Lèvres** montrent les quatre pièces monoblocs en TPU 95A. Le jaune indique les lèvres intégrées. Les petites équerres V1 sont une variante distincte. Ne pas mélanger les deux jeux.
- **Fichiers** permet de télécharger les pièces séparément ou en ZIP. Le kit contient quatre ou cinq projets 3MF adaptés aux dimensions choisies, les STL individuels et la liste des quantités. Pour le pied ovale, il inclut aussi le projet AMS du logo.
- Ouvrir le 3MF **comme projet** dans Bambu Studio pour charger le profil X1 Carbon, buse de 0,4 mm et plaque PEI texturée. Pour le pied, vérifier les 5 parois, les 6 couches supérieures et inférieures, le remplissage Gyroid à 20 % et les supports désactivés. Le plateau **03-Cales** utilise du TPU 95A sur bobine externe, 3 parois et un remplissage rectiligne aligné à 100 %. La première couche mesure 0,20 mm et les suivantes 0,15 mm.
- **Projets groupés** apparaît pour un pied central en USB-C seul, une baguette de 30 mm et une inclinaison de 9°. Hors ZIP, choisir [Socle + pied](../../impression/Socle-Pied-X1C.3mf) pour réunir les pièces bleu marine et imprimer le logo sur le second plateau, ou [Pied + logo](../../impression/Pied-Logo-X1C.3mf) pour les imprimer ensemble en quatre couleurs.
- Pour reconstruire l’éditeur après les commandes de génération ci-dessous, installer Poppler (`pdftoppm` dans le PATH) et lancer dans `sources/` les commandes `npm install --no-save manifold-3d@4.0.0 fflate@0.8.2`, `node build.mjs` puis `python editor.py`. Les maillages du cadre et la planche proviennent de la vue de montage. Les calculs et les téléchargements restent locaux.

### Régler les épaisseurs sans vitre

Dans **Mesures du cadre**, la vitre retirée de 1,55 mm et le passe-partout de 0,92 mm donnent 2,47 mm au départ. Le passe-partout conservé et la dalle de 0,85 mm donnent 1,77 mm. La différence de 0,70 mm suppose que le fond retrouve sa position initiale. La tolérance de la dalle seule (±0,10 mm) fait varier ce jeu entre 0,60 et 0,80 mm.

Renseigner **Jeu réel sans dalle** avec la plus petite mesure entre le dos du passe-partout et le fond fermé, sans dalle ni cales. Utiliser des piles de papier aux quatre coins et mesurer sans comprimer. L’éditeur utilise ce jeu pour l’épaisseur totale. Il réserve 0,20 mm derrière la dalle et calcule le reste pour les lèvres (0,50 mm par défaut). Le générateur limite les lèvres à 0,45–0,80 mm. Cette plage de conception reste à tester.

- [Plateau 03 · quatre cales TPU 95A](impression/Cales-cadre/03-Cales.3mf) · [STL individuels](impression/Cales-cadre/) · [Coupe interactive aux dimensions nominales](vues/Cales-TPU-Apercu.html).
- Les fichiers du dossier utilisent 1,55 mm et une dalle de 0,85 mm. Pour d’autres mesures, télécharger les fichiers depuis l’éditeur. Choisir le profil TPU 95A dans le trancheur. Conserver les lèvres à plat contre le plateau. Contrôler les couches à 0,50 mm et à 1,55 mm. Tester d’abord un angle avec une dalle factice.
- Pour un intérieur de 300 × 400 mm, placer les deux cales de 90,30 mm en haut, celles de 82,20 mm en bas. Gauche et droite se lisent depuis le dos du cadre. Glisser les coins autour de la dalle avant de refermer, lèvres vers le fond, nappe en bas. Aucun adhésif sur ces cales. Vérifier la fermeture sans forcer et arrêter si le verre est contraint ou si la dalle bouge.

### Imprimer le boîtier de la carte seule

Utiliser le [socle USB-C](impression/Socle-USB-C.stl) et le [capot commun](impression/Capot.stl). Le corps en L de 169 × 88 × 14,4 mm conserve les trois appuis de la carte, les quatre fixations du capot et les passages de nappe et d’alimentation. Utiliser uniquement les trois bandes sous le boîtier. Laisser de côté le socle Xiaomi et ses clips.

## Ouvrir la vue 3D

Télécharger [Montage.html](vues/Montage.html) puis ouvrir ce fichier dans un navigateur avec WebGL. La scène 3D, les illustrations et les commandes fonctionnent hors connexion. Le menu sous les quatre boutons permet de choisir le détail à afficher.

- **Face** présente le rougegorge ou les oiseaux du jour. Passer au dos pour retourner le cadre.
- **Dos** montre le montage complet, le socle seul, la carte et la nappe, le profil à 19 mm et le passage du câble USB.
- **Éclaté** sépare les pièces du cadre ou du module. Le curseur règle leur écartement. Les vues de pose et de collage montrent les bandes sous le socle.
- **Fixations murales** montre les anneaux en D, la platine, le profil contre le mur et les patins arrière.

## Imprimer le montage classique avec batterie

1. Ouvrir [01-Socle.3mf](impression/01-Socle.3mf) puis [02-Capot-et-clips.3mf](impression/02-Capot-et-clips.3mf) dans Bambu Studio pour deux impressions distinctes. Les mêmes quatre pièces sont réunies dans [Atlas-V1-X1C.3mf](impression/Atlas-V1-X1C.3mf) pour un seul plateau plus serré. Choisir une seule méthode.
2. Ces trois fichiers de la version V1 contiennent uniquement la géométrie en millimètres. Sélectionner la X1 Carbon et le filament utilisé. Si les objets sont regroupés, les séparer en objets pour conserver les quatre pièces indépendantes. Vérifier les positions, la zone d’exclusion, la purge et les bordures dans l’aperçu du tranchage. Les [STL](impression/) sont une solution de repli. Imprimer deux exemplaires du clip.
3. Pour un premier essai, commencer par un clip en PETG sur le côté comme exporté. Point de départ proposé pour les pièces, buse de 0,4 mm, couches de 0,2 mm, trois parois. Examiner les petits surplombs des crochets et les trous avant de lancer. Capot face gravée vers le plateau.
4. Essayer à sec sans écran fragile. Mesurer les trois entraxes de la carte, le câble, les clips et la position des languettes. Aucune découpe du fond ne doit être déduite des anciennes images ou des anciens gabarits.

## Variante V1 · équerres de centrage de la dalle

[Plateau 03 avec les quatre cales](impression/03-Cales-EInk.3mf) · [STL d’une cale à imprimer quatre fois](impression/Cale-EInk-x4.stl) · [Plan de pose](vues/Cales-EInk.svg)

Imprimer ce plateau en complément du socle et du capot, même avec le plateau combiné X1C. Les quatre équerres sont identiques. PETG à plat, sans supports, première couche et suivantes de 0,20 mm pour cinq couches. Vérifier la planéité et retirer les bavures.

![Pose des quatre cales au dos du passe-partout](vues/Cales-EInk.svg)

Le [plan Seeed T133A01, page 5](https://files.seeedstudio.com/wiki/Other_Display/1330-E6-epaper/13.3_E6_eInk_Display_module_Datasheet.pdf#page=5) indique une dalle de 208,8 × 284,7 mm. La zone active commence à 3 mm du haut. Nappe vers le bas, le centre du verre doit donc être **4,15 mm sous le centre de la fenêtre**.

1. Poser le passe-partout de 300 × 400 face contre la table, haut du cadre en haut. Essayer avec un carton de 208,8 × 284,7. Le bord supérieur du carton doit être à 61,8 mm du haut, son bord gauche à 45,6 mm de la gauche.
2. Placer les deux cales basses avec leur surface d’appui à 53,5 mm du bas. Régler les butées latérales à 45,2 mm de chaque côté et les butées hautes à 61 mm du haut. Le logement de 209,6 × 285,5 laisse 0,4 mm de chaque côté et 0,8 mm en haut quand la dalle repose sur les deux appuis bas.
3. Vérifier l’alignement réel et le passage de la nappe avant de fixer les cales au carton avec un adhésif mince compatible. Ne rien coller sur la dalle. Les cales guident les chants, le fond assure la retenue arrière. Vérifier l’épaisseur disponible avec les cales de 1 mm et leur adhésif. Si le fond force ou si la dalle bouge en profondeur, arrêter et ajuster le montage avant de suspendre le cadre.

La vue 3D générale et le guide A4 ne montrent pas ces pièces. Utiliser le plan ci-dessus pour leur position.

## Découpe et fixation au dos

Dans [Montage.html](vues/Montage.html), choisir **Afficher les cotes** pour passer à une vue orthogonale. Les quatre plans indiquent les mesures en millimètres. **Passe-partout** montre la fenêtre et les marges, **Nappe** le passage du socle imprimé, **Socle** les distances aux quatre bords du fond et **Collage** les centres et formats des six bandes. **Masquer les cotes** restitue la vue 3D précédente. L’écran ne sert pas de gabarit à taille réelle.

Imprimer la page 3 du [guide A4](Guide-cadre-A4.pdf) à **100 %**, sans ajustement, et vérifier la barre de 100 mm dans les deux sens en contrôlant également les dimensions du socle. Les pages 1 et 2 sont des schémas réduits. Toutes les mesures ci-dessous sont en mm.

### Passe-partout

Pour un carton de 300 × 400 en portrait, centrer une fenêtre de **201 × 268**. Marges gauche et droite de 49,5 et marges haute et basse de 66. Les limites de la fenêtre sont X 49,5–250,5 et Y 66–334. Cotes au bord le plus étroit du biseau. Vérifier la [zone active de la dalle Seeed](https://www.seeedstudio.com/13-3inch-Six-Color-eInk-ePaper-Display-with-1200x1600-Pixels-p-6569.html) de 202,8 × 270,4. Ce choix masque 0,9 mm de chaque côté et 1,2 mm en haut et en bas.

### Socle et bandes adhésives

Regarder le dos du cadre en portrait. Origine au coin supérieur gauche du panneau de 300 × 400, sans les baguettes. X augmente vers la droite, Y vers le bas. Pour une autre taille de fond, aligner la croix sur le centre réel et reporter tous les décalages depuis ce centre.

Le socle nu s’étend de X 53,8 à 246 et Y 162 à 358. Avec les deux clips, la limite gauche atteint X 52,35. Présenter le socle sur la face arrière du panneau, jamais directement contre la dalle. Les bandes suivantes, d’épaisseur nominale 0,5 mm, correspondent aux vues 3D.

| Zone | X du centre | Y du centre | Largeur × hauteur |
|---|---:|---:|---:|
| Batterie, haut | 95 | 199 | 64 × 14 |
| Batterie, milieu | 95 | 239 | 64 × 14 |
| Batterie, bas | 95 | 279 | 64 × 14 |
| Carte, haut | 196 | 287 | 76 × 10 |
| Carte, bas | 194 | 330 | 76 × 8 |
| Bras du L | 116 | 332 | 48 × 7 |

Ces centres ne sont pas des points de perçage. Vérifier les attaches, la planéité et la tenue du fond avant collage.

### Ouverture du fond pour la nappe

Dans [Montage.html](vues/Montage.html), choisir **Afficher les cotes → Nappe**. La vue du dos montre le panneau entier de 300 × 400 mm. Les distances entre les bords du panneau et les bords du passage imprimé sont de **82 mm à gauche, 66 mm à droite, 337,5 mm en haut et 45 mm en bas**. Utiliser **Gros plan** pour inspecter le passage, puis **Fond entier** pour revenir aux quatre cotes.

Le socle possède une ouverture de 152 × 17,5 entre X 82 et 234 et Y 337,5 et 355, prolongée par une encoche centrale pour la languette du fond. **Ne pas découper le fond sur ce contour.**

1. Centrer la zone active sur la fenêtre, puis repérer sur un patron en carton la sortie naturelle de la nappe et le passage de son renfort. Ne pas prendre la nappe 3D simplifiée comme référence de coupe.
2. Sur le patron seul, prévoir comme largeur de départ la largeur maximale à faire passer plus 2 mm. Ajuster la hauteur pour éviter tout pli vif et tout frottement. Garder la fente dans l’ouverture du socle et hors de la zone de mouvement de la languette.
3. Vérifier que le connecteur est accessible sans traction. Si nécessaire, déplacer le socle et toutes les bandes ensemble. Contrôler à nouveau les clips, les attaches et le câble USB.
4. Sortir la dalle, la nappe et les composants. Travailler sur le panneau démonté, reporter la fente testée, arrondir ses extrémités, ébavurer et protéger les chants. Réessayer avant fixation.

## Assemblage

- Socle monobloc de 192,2 × 196 × 14,4 mm. Le support vertical à gauche rejoint le boîtier en L par deux ponts. Capot de 169 × 88 × 2,2 mm. Position indicative du centre de la batterie, 55 mm à gauche et 39 mm sous le centre du panneau vu de dos.
- Nouvelle fixation EE02 à trois plots coniques nervurés. Entraxes nominaux de 74,9 et 36,2 mm. Avant-trous de 1,6 mm, profondeur de 4,45 mm avec entrée évasée. Pas d’inserts thermiques sur cette version. Tester des vis pour plastique de diamètre 2 mm dont la pénétration réelle reste inférieure à la profondeur utile après traversée de la carte. Ne pas forcer.
- Présenter la dalle centrée puis la nappe et son connecteur sans traction ni pli vif. Vérifier la sortie USB-C et les boutons. Fixer le capot par quatre vis pour plastique de 2,5 × 8 mm à tête basse après essai. Les dessins de la carte et de la nappe sont simplifiés.
- Xiaomi verticale, prises vers le haut, deux clips amovibles. Le câble USB-C vers USB-C représenté suit environ 26 cm de cordon souple, hors fiches. Essayer un câble voisin de 30 cm. La grosse fiche USB-A modélisée touche une butée. Tester l’alimentation sur plusieurs réveils avant suspension, la batterie externe peut couper la sortie pendant la veille.
- Profondeur mesurée derrière le panneau de 19 mm. Hauteur nominale de 18,3 mm avec adhésif de 0,5 mm, jusqu’à 18,6 mm avec le jeu des clips. Vérifier à la règle en conditions réelles, avec les têtes de vis et le câble.

## Fixation à confirmer avant suspension

Six bandes de 0,5 mm sont simulées, trois sous la batterie et trois sous le boîtier. Leur tenue dépend du produit et de la cohésion du fond. [Préparation des surfaces selon 3M](https://www.3m.com/3M/en_US/bonding-and-assembly-us/resources/full-story/?storyid=b3996cbd-9954-455f-8e72-88e452ca38c0). Tester hors du mur et sans la dalle. Ne pas suspendre si le fond se délamine ou si le socle bouge.

Les deux anneaux en D illustrés se fixent sur les montants latéraux, avec deux points de suspension de niveau. Les patins bas compensent le décalage. Vérifier matière et largeur des montants, longueur des vis, masse totale, capacité des accroches et ancrages adaptés au mur. Les positions et la visserie sont illustratives. Aucun perçage à travers l’écran. La charge admissible du cadre reste inconnue.

![Vue éclatée](vues/Eclate.png)

## Sources et contrôles

Dans [sources](sources/), installer Node.js et Python, puis lancer dans ce dossier les commandes suivantes. Elles régénèrent les maillages et les fichiers d’impression.

~~~sh
npm install --no-save manifold-3d@4.0.0
python -m pip install numpy pillow
node build.mjs
python export.py
~~~

Le générateur construit les pièces à partir de primitives et du logo BirdyGo Atlas. Les anciens projets WALLY et leur maillage ne sont pas inclus. Les cotes d’interface retenues pendant les essais ont été conservées. La vue HTML contient une copie figée des maillages et [Three.js](../../sources/LICENSE-three.txt). La vue et le film ne sont pas régénérés par ces commandes.

Vérifications numériques effectuées sur les maillages, les volumes de passage simplifiés et la disposition à plat. Aucune impression, validation mécanique, mesure d’autonomie ni découpe physique réalisée. Les anciens choix et liens locaux cités dans les échanges sont historiques.

## Aperçu du film

![Face du cadre avec exemple de composition](vues/Face.png)

La vidéo utilise le [logo de l’interface](../../../src/fugleramme/web/static/birdygo-atlas.svg). Les deux faces d’affichage illustrent le projet en portrait avec le [rougegorge](../../../assets/artwork/classic/birds/erithacus-rubecula.webp) et la [composition de plusieurs oiseaux](../../../docs/assets/few.png). Ce sont des simulations, pas des captures de la dalle physique. Illustrations anciennes restaurées et adaptées pour le projet, [crédits des planches Classic](../../../assets/artwork/classic/ATTRIBUTION.md) et [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) pour les illustrations. La musique est une composition originale pour cette présentation.
