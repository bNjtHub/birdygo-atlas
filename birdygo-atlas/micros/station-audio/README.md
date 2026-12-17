# BirdyGo Atlas · Station audio

[Éditeur 3D](https://birdygo.app/atlas/station-audio/) · [Gabarits](https://birdygo.app/atlas/station-audio/#gabarits) · [Cuve rainurée X1C](impression/Cuve-X1C.3mf) · [Joint TPU X1C](impression/Joint-TPU-X1C.3mf) · [Joint EPDM A4](Joint-EPDM-A4.pdf) · [Atelier](../../) · [Projet Bambu Studio](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) · [Vue 3D en quatre couleurs](vues/Atlas-AMS-4.html) · [Notice de montage](Montage.txt)

Prototype sous avancée de toit, alimenté en USB 5 V. Le micro et la bonnette restent exposés. Aucun indice IP validé.

<table>
  <tr>
    <td width="34%"><a href="https://birdygo.app/atlas/station-audio/"><img src="vues/Atlas-AMS-4.png" alt="Station audio de trois quarts, casquette à bord jaune et micro sous la visière"></a></td>
    <td width="66%"><a href="vues/Atlas-AMS-4-Logo.png"><img src="vues/Atlas-AMS-4-Logo.png" alt="Logo BirdyGo Atlas avec œil bleu marine et liseré turquoise"></a></td>
  </tr>
</table>

Dans **Réglages → Couleur du boîtier**, choisissez une des sept teintes ou utilisez **+** pour personnaliser la cuve, la façade et la casquette. Le navigateur mémorise la teinte pour les finitions AMS et monochrome. Pour reproduire cet aperçu à l’impression, sélectionnez la bobine correspondante dans Bambu Studio. Le projet AMS conserve le bleu marine par défaut.

Dans l’éditeur, choisissez **AMS · 4 couleurs** puis **Façade** pour examiner le logo. La vue **Ensemble** montre le bord jaune de la casquette et la bonnette du micro.

## Éditeur 3D et téléchargements

[Télécharger l’éditeur hors ligne](vues/Editeur-station-audio.html) depuis GitHub avec la flèche de téléchargement, puis ouvrir le fichier HTML dans un navigateur WebGL. L’éditeur fonctionne hors connexion, y compris pour les exports.

[![Éditeur 3D de la station audio](vues/Editeur-station-audio.png)](https://birdygo.app/atlas/station-audio/)

1. Choisir la façade AMS à quatre couleurs ou la façade monochrome gravée. Examiner la vue éclatée, les rails, la tirette, le joint et le rangement du câble. La bonnette et l’écartement modifient uniquement la vue.
2. Mesurer les gaines. Régler le micro entre 2,6 et 4,6 mm et l’alimentation entre 3,5 et 6,5 mm. L’éditeur réduit le diamètre de chaque trou de 0,2 mm pour un léger serrage à tester. Seuls les deux alésages des inserts TPU sont paramétriques. Le câble dessiné garde son diamètre nominal.
3. Commencer par **Essais d’ajustement**. Imprimer le TPU 95A séparément. Les deux rails et la tirette de test sont réutilisables.
4. Télécharger le kit, le PETG seul ou les pièces TPU seules. Le menu sous le bouton donne accès aux fichiers individuels. Le ZIP contient aussi la notice et le patron du joint. Les diamètres du fichier Lire-moi correspondent aux valeurs choisies dans l’éditeur.

Dans **Réglages → Essai vissé**, choisis le profil A ou B. Le ZIP contient les deux petits essais et le STL du grand joint choisi. Le projet AMS du ZIP contient deux plateaux X1C. Dans **Fichiers**, le bouton **Station · joint A** ou **Station · joint B** donne aussi accès au projet à quatre plateaux avec les gaines de 3,6 et 5 mm. Si tu modifies les diamètres, utilise le ZIP personnalisé pour obtenir les bons inserts. Les autres 3MF du ZIP sont des plateaux géométriques de 256 × 256 mm. Sélectionner la machine et la matière, puis vérifier les supports sous le berceau dans Bambu Studio. Imprimer les 3MF ou les STL, sans doubler les pièces.

## Ce qui change pour le Micverve

- La casquette avance de **78 mm** et conserve ses deux fixations. Les angles sont arrondis et une rainure de 1,4 × 0,8 mm sous le bord aide à détacher les gouttes. La bonnette simulée reste 12 mm en retrait. Vérifier sa taille réelle avant impression.
- Imprimer la **casquette 03 et la tirette 07 ensemble**. La nouvelle vis de butée pour plastique de 2 × 8 mm se pose par l’arrière du bras supérieur, avant de fixer la casquette. Lever de 16 mm pour présenter le micro sans bonnette. La course se termine vers 17 mm.
- Les rails dégagent les pastilles de la carte. La sortie du plateau est évasée et trois liens souples maintiennent le câble. Sur le tracé de 1,50 m, 26 cm restent dehors pour former une boucle basse. L’aperçu d’ensemble raccourcit cette boucle. La [vue du câble](vues/Montage-cables.html) montre le trajet complet.
- La [rainure de la cuve](https://birdygo.app/atlas/station-audio/#rainure) guide la base du joint de façade. Dans la vue 3D, passe de **Rainure** à **Joint levé**, puis à **En place**. Le turquoise signale le fond de la rainure uniquement à l’écran.

[![Rainure de la cuve en gros plan et coupe de la lèvre du joint](vues/Rainure.png)](https://birdygo.app/atlas/station-audio/#rainure)

## Remplacer la cuve seule

Si tu as déjà imprimé la station de 92 × 130 mm avec le joint 09, garde la façade, la casquette, la visserie, le joint et les deux inserts. Ouvre [Cuve-X1C.3mf](impression/Cuve-X1C.3mf) comme projet dans Bambu Studio. Les deux plateaux utilisent le PETG marine de l’emplacement 1. La version à clips de 76 mm est différente.

| Plateau | Pièce | Estimation sur X1C |
|---|---|---|
| 1 | [Gabarit de rainure](impression/gabarits/Test-rainure-PETG.stl) et [couvercle](impression/gabarits/Test-couvercle-PETG.stl) du comparatif | 56 min · 21 g |
| 2 | [Cuve 01 rainurée](impression/01-Cuve.stl) seule, à plat | 5 h 13 · 150 g |

La rainure mesure **4,4 mm de large et 0,8 mm de profondeur**. Ses deux bords de 1,2 mm laissent un jeu nominal de 0,2 mm de chaque côté de la base de 4 mm. Ils s’interrompent au passage des deux inserts. La base du joint repose sur les plats des inserts à ces endroits. Le plan d’appui et les butées de la façade gardent leurs hauteurs d’origine.

La distance prévue entre le fond de rainure et la façade est de 1,5 mm. Avec les couches de 0,2 mm, Bambu Studio arrondit les hauteurs. Sur le tranchage de la cuve seule, le fond finit à 36,6 mm et les butées à 38 mm, soit 1,4 mm entre les deux. Vérifie la fermeture sans forcer avant d’installer la carte.

## Comparer deux joints en TPU 95A

[Ouvrir le gabarit en 3D](https://birdygo.app/atlas/station-audio/#essai) · [Télécharger le comparatif X1C](impression/Joint-TPU-X1C.3mf) · [Montage détaillé](Montage.txt)

Les deux joints ont une base de 4 × 0,50 mm et une hauteur libre de 1,70 mm. La lèvre A fait 51° par rapport au fond. La lèvre B, plus longue et inclinée à 39°, pourrait demander moins d’effort. Vérifie-le avec ta bobine, à réglages identiques.

[![Le gabarit, un joint d’essai, le couvercle et les quatre vis en vue éclatée](vues/Essai-joints.png)](https://birdygo.app/atlas/station-audio/#essai)

| Plateau | À imprimer à 100 % | Estimation sur X1C |
|---|---|---|
| 1 · PETG | Socle et couvercle de 46 × 46 mm, identiques à ceux de Cuve-X1C | 56 min · 21 g |
| 2 · TPU 95A | Anneaux de 32 mm, [A à gauche](impression/gabarits/Test-joint-TPU.stl) et [B à droite](impression/gabarits/Test-joint-TPU-B.stl) | 15 min · 0,92 g |
| 3 · TPU 95A | [Joint A](impression/09-Joint-TPU.stl) de 76 × 122 mm | 20 min · 1,44 g |
| 4 · TPU 95A | [Joint B](impression/09-Joint-TPU-B.stl) de 76 × 122 mm | 20 min · 1,44 g |

Ouvre le 3MF comme projet dans Bambu Studio. Sélectionne le PETG marine pour le plateau 1. Pour les plateaux 2 à 4, utilise la **bobine externe**, hors AMS. Buse de 0,4 mm, première couche TPU de 0,20 mm puis dix de 0,15 mm, Arachne sans supports. Vérifie la continuité de la lèvre jusqu’à la dernière couche.

1. Ferme le gabarit à vide avec les quatre vis pour plastique de 3 × 10 mm des rails. Le couvercle de 4 mm doit toucher les quatre butées. Repère A et B avant de les décoller du plateau.
2. Essaie un seul joint à la fois, base plate au fond et lèvre vers le couvercle. Visse en croix à la main. Arrête au contact des butées ou dès qu’il faut forcer. Compare l’effort à la fermeture et le retour de la lèvre après ouverture. Écarte tout profil qui se plisse ou fait bomber le couvercle. Récupère les vis.
3. Imprime le profil retenu une seule fois, sur le plateau **3 ou 4** ou sur le dernier plateau de la station correspondante. Sur la cuve, engage les angles puis les côtés sans étirer le joint. Vérifie les deux inserts et fais le test au papier sec sans électronique.

L’espace prévu est de 1,50 mm, soit 0,20 mm de flexion nominale. Avec les couches PETG de 0,20 mm, le tranchage fourni donne 1,40 mm entre le fond et les butées, donc 0,30 mm d’écart avec la lèvre libre. Mesure tes pièces. Le gabarit reproduit cette hauteur locale. Il ne prédit ni l’effort sur toute la façade ni l’étanchéité. Aucun indice IP validé. Le [patron EPDM](Joint-EPDM-A4.pdf) reste facultatif.

## Vérifier les ajustements

- **Carte** · [Test ESP32](impression/gabarits/Test-ESP32.stl) et deux [rails](impression/06-Rail-ESP32-x2.stl). [Voir les appuis](vues/ESP32.png).
- **Micro Ø 12,1 mm** · [Berceau d’essai](impression/gabarits/Test-station-audio-12_1.stl) et [tirette 07](impression/07-Tirette.stl). [Voir la fermeture](vues/Retenue.png).
- **Câbles** · [Gabarit PETG](impression/gabarits/Test-PETG-passe-cables.stl) et inserts TPU 95A [micro](impression/04-TPU-Micro-3_6.stl) et [alimentation](impression/05-TPU-Alim-5.stl). Les diamètres extérieurs de 3,6 et 5 mm restent à mesurer. Faire la fente à vide selon la notice.

## Imprimer le coffret

[Station X1C · joint A](../../impression/BirdyGo-Atlas-Station-audio-X1C.3mf) · [Station X1C · joint B](../../impression/BirdyGo-Atlas-Station-audio-B-X1C.3mf) · [Ordre des quatre plateaux](../../impression/). Pour le PETG seul, utiliser le projet AMS à deux plateaux ci-dessous.

Ouvrir le [3MF](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) comme projet dans Bambu Studio. Profil X1 Carbon, buse de 0,4 mm, plaque PEI texturée et PETG générique. Vérifier les profils de bobines et les volumes de purge, surtout du marine au blanc.

| Plateau | Contenu | Estimation Bambu Studio |
|---|---|---|
| 1 | Façade de 92 × 130 mm, décor contre le plateau | 1 h 47 · 48 g |
| 2 | Cuve, casquette à bord jaune avec supports, deux rails, tirette et plateau de câble | 7 h 40 · 221 g |

Associer les filaments du projet aux bobines de l’AMS dans cet ordre. Le décor de façade mesure 0,6 mm de profondeur, soit trois couches de 0,2 mm.

| N° | PETG | Motif |
|---|---|---|
| 1 | Marine | Fond de façade, œil plein, cuve, casquette et accessoires |
| 2 | Blanc | Birdy et plumes |
| 3 | Turquoise | Liseré de 1,5 mm, oiseau, Go et onde sonore |
| 4 | Jaune | Bord de casquette, bec, plume, point et ATLAS |

Pour importer les [STL AMS](impression/AMS-4/), sélectionnez les quatre fichiers 02 ensemble comme un seul objet à quatre parties. Importez ensuite les deux fichiers 03 ensemble comme un objet à deux parties. Conservez les origines communes. Le bord jaune occupe les derniers 4,8 mm de la casquette. La [façade monochrome](impression/02-Facade.stl) est une alternative. Imprimer les deux inserts TPU séparément. Les [réparations](impression/reparation/) concernent le modèle de 76 mm.

## Monter et tester

Suivre la [notice](Montage.txt) et le [montage interactif](vues/Montage-cables.html). Tester la cuve vide hors tension avant de monter la carte. Brancher le Micverve sur USB et l’alimentation sur COM.

[Vue éclatée](vues/Atlas-station-audio.html) · [Passage des câbles](vues/Passage.png) · [Rangement du cordon](vues/Rangement.png) · [Diagnostic ESP32-S3](../esp32-s3/)

## Régénérer les fichiers

La commande `projects.py` actualise les pièces de la station dans les projets X1C existants à quatre et six plateaux et génère la station B, la cuve seule et le comparatif PETG et TPU. Pour utiliser Chromium et une autre installation de Bambu Studio, définir `ATLAS_CHROMIUM`, `ATLAS_FONT` (fichier de police gras) et `BAMBUSTUDIO` avec leurs chemins absolus.

Depuis ce dossier, avec les [dépendances Python](../../sources/requirements.txt) et Edge, installer Poppler (`pdftoppm` dans le PATH) puis exécuter dans l’ordre les commandes suivantes. Le générateur AMS utilise les modèles de machine de Bambu Studio installé sous Windows et le profil PETG du [projet X1C de la parabole](../parabole/impression/BirdyGo-Atlas-Parabole-250-orientable-X1C.3mf).

```sh
python sources/build.py
python sources/seal.py
python sources/ams.py
python sources/projects.py
python sources/images.py
python sources/cables.py
python sources/marine.py
```

Si Bambu Studio fonctionne sans affichage 3D, lancer aussi `python sources/thumbnails.py` pour actualiser les miniatures des plateaux avec Chromium avant de reconstruire l’éditeur.

Pour reconstruire uniquement l’éditeur à partir des modèles présents dans le dépôt, installer [fflate](https://github.com/101arrowz/fflate) à côté du générateur Apollon, dont l’éditeur réutilise les fonctions d’export. Depuis ce dossier, lancer les commandes suivantes.

```sh
npm install --prefix ../../cadres/cadre/sources --no-save manifold-3d@4.0.0 fflate@0.8.2
python sources/editor.py
```
