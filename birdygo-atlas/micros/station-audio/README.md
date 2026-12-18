# BirdyGo Atlas · Station audio

[Éditeur 3D](https://birdygo.app/atlas/station-audio/) · [Gabarits](https://birdygo.app/atlas/station-audio/#gabarits) · [Cuve rainurée X1C](impression/Cuve-X1C.3mf) · [Joint TPU X1C](impression/Joint-TPU-X1C.3mf) · [Joint EPDM A4](Joint-EPDM-A4.pdf) · [Atelier](../../) · [Projet Bambu Studio](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) · [Vue 3D en quatre couleurs](vues/Atlas-AMS-4.html) · [Notice de montage](Montage.txt)

Prototype sous avancée de toit, alimenté en USB 5 V. Le micro et la bonnette restent exposés. Aucun indice IP validé.

<table>
  <tr>
    <td width="34%"><a href="https://birdygo.app/atlas/station-audio/"><img src="vues/Atlas-AMS-4.png" alt="Station audio de trois quarts, casquette à bord jaune et micro sous la visière"></a></td>
    <td width="66%"><a href="vues/Atlas-AMS-4-Logo.png"><img src="vues/Atlas-AMS-4-Logo.png" alt="Logo BirdyGo Atlas avec œil bleu marine et liseré turquoise"></a></td>
  </tr>
</table>

Dans **Configuration → Couleur du boîtier**, choisissez une des sept teintes ou utilisez **+** pour personnaliser la cuve, la façade et la casquette. Le navigateur mémorise la teinte pour les finitions AMS et monochrome. Pour reproduire cet aperçu à l’impression, sélectionnez la bobine correspondante dans Bambu Studio. Le projet AMS conserve le bleu marine par défaut.

Dans l’éditeur, choisissez **AMS · 4 couleurs** puis **Façade** pour examiner le logo. La vue **Ensemble** montre le bord jaune de la casquette et la bonnette du micro.

## Éditeur 3D et téléchargements

[Télécharger l’éditeur hors ligne](vues/Editeur-station-audio.html) depuis GitHub avec la flèche de téléchargement, puis ouvrir le fichier HTML dans un navigateur WebGL. L’éditeur fonctionne hors connexion, y compris pour les exports. Les étapes **Configuration**, **Essais** et **Fichiers 3D** du site s’y appellent **Réglages**, **Gabarits** et **Fichiers**.

[![Éditeur 3D de la station audio](vues/Editeur-station-audio.png)](https://birdygo.app/atlas/station-audio/)

1. Choisir la façade AMS à quatre couleurs ou la façade monochrome gravée. Examiner la vue éclatée, les rails, la pince, le joint et le rangement du câble. La bonnette et l’écartement modifient uniquement la vue.
2. Mesurer les gaines. Régler le micro entre 2,6 et 4,6 mm et l’alimentation entre 3,5 et 6,5 mm. L’éditeur réduit le diamètre de chaque trou de 0,2 mm pour un léger serrage à tester. Seuls les deux alésages des inserts TPU sont paramétriques. Le câble dessiné garde son diamètre nominal.
3. Imprimer les deux joints ensemble en TPU 95A. Les gabarits pour la carte, la pince et les câbles restent disponibles séparément dans **Essais**.
4. Dans [Fichiers 3D](https://birdygo.app/atlas/station-audio/#fichiers), choisir **Tout imprimer** pour le kit ZIP, **Par ensemble** pour les plateaux ou **STL et notice** pour les pièces individuelles.

Dans **Configuration → Joint**, les boutons A et B changent la vue 3D. Le ZIP complet contient les deux joints à taille réelle. Dans **Fichiers 3D**, choisir **Station complète** pour la station seule ou ouvrir **Projet combiné** pour le cadre et la station. Les gaines prévues mesurent 3,6 et 5 mm. Si tu modifies les diamètres, utilise le ZIP personnalisé pour obtenir les bons inserts. Les autres 3MF du ZIP sont des plateaux géométriques de 256 × 256 mm. Sélectionner la machine et la matière, puis vérifier les supports autour de la butée dans Bambu Studio. Imprimer les 3MF ou les STL, sans doubler les pièces.

## Ce qui change pour le Micverve

- La casquette avance de **78 mm** et conserve ses deux fixations. Les angles sont arrondis et une rainure de 1,4 × 0,8 mm sous le bord aide à détacher les gouttes. Vérifier que la bonnette de 44 mm ne frotte pas contre le toit.
- Imprimer la [casquette 03 seule](impression/Casquette-X1C.3mf) toit contre le plateau. La pince d’origine se prend sur la languette de 2,4 mm. Les dents viennent au-dessus de la butée de 3,8 mm. Laisser du mou au câble.
- Les rails dégagent les pastilles de la carte. La sortie du plateau est évasée et trois liens souples maintiennent le câble. Sur le tracé de 1,50 m, 26 cm restent dehors pour former une boucle basse. L’aperçu d’ensemble raccourcit cette boucle. La [vue du câble](vues/Montage-cables.html) montre le trajet complet.
- La [rainure de la cuve](https://birdygo.app/atlas/station-audio/#rainure) guide la base du joint de façade. Dans la vue 3D, passe de **Rainure** à **Joint levé**, puis à **En place**. Le turquoise signale le fond de la rainure uniquement à l’écran.

[![Rainure de la cuve en gros plan et coupe de la lèvre du joint](vues/Rainure.png)](https://birdygo.app/atlas/station-audio/#rainure)

## Remplacer la cuve seule

Si tu as déjà imprimé la station de 92 × 130 mm avec le joint 09, garde la façade, la casquette, la visserie, le joint et les deux inserts. Ouvre [Cuve-X1C.3mf](impression/Cuve-X1C.3mf) comme projet dans Bambu Studio. Son unique plateau utilise le PETG marine de l’emplacement 1. La version à clips de 76 mm est différente.

| Plateau | Pièce | Estimation sur X1C |
|---|---|---|
| 1 | [Cuve 01 rainurée](impression/01-Cuve.stl) seule, à plat | 5 h 13 · 150 g |

La rainure mesure **4,4 mm de large et 0,8 mm de profondeur**. Ses deux bords de 1,2 mm laissent un jeu nominal de 0,2 mm de chaque côté de la base de 4 mm. Ils s’interrompent au passage des deux inserts. La base du joint repose sur les plats des inserts à ces endroits. Le plan d’appui et les butées de la façade gardent leurs hauteurs d’origine.

La distance prévue entre le fond de rainure et la façade est de 1,5 mm. Avec les couches de 0,2 mm, Bambu Studio arrondit les hauteurs. Sur le tranchage de la cuve seule, le fond finit à 36,6 mm et les butées à 38 mm, soit 1,4 mm entre les deux. Vérifie la fermeture sans forcer avant d’installer la carte.

## Imprimer les deux joints en TPU 95A

[Voir les profils sur la cuve](https://birdygo.app/atlas/station-audio/#joints) · [Deux joints seuls pour X1C](impression/Joint-TPU-X1C.3mf) · [Montage détaillé](Montage.txt)

Les deux joints de **76 × 122 mm** sont déjà sur le plateau 4 de la [station AB](../../impression/BirdyGo-Atlas-Station-audio-AB-X1C.3mf) et sur le plateau 6 de l’[ensemble cadre et station](../../impression/BirdyGo-Atlas-Complet-X1C.3mf). Pour les imprimer seuls, ouvre **Joint-TPU-X1C.3mf** comme projet. Son unique plateau demande environ **30 min et 2,55 g** sur X1C.

| Position face à la machine | Profil | Angle de la lèvre par rapport au fond |
|---|---|---|
| Gauche | [A · origine](impression/09-Joint-TPU.stl) | 51° |
| Droite | [B · lèvre plus inclinée](impression/09-Joint-TPU-B.stl) | 39° |

1. Imprime à plat à 100 % sur **bobine externe**, hors AMS. Buse de 0,4 mm, première couche de 0,20 mm puis dix de 0,15 mm, Arachne sans supports. Repère A et B avant de les décoller.
2. Monte **un seul joint à la fois**, sans électronique. Pose la base plate au fond de la rainure, lèvre vers la façade. Engage les angles puis les côtés sans étirer le joint. Vérifie le passage sur les deux inserts.
3. Serre à la main en croix jusqu’aux butées. Arrête si la façade se courbe, si le joint ressort ou s’il faut forcer. La lèvre B pourrait fléchir plus facilement. Compare la fermeture et le retour de chaque lèvre après ouverture. Fais le contrôle au papier sec avec le joint retenu.

Les deux profils ont une base de 4 × 0,50 mm et une hauteur libre de 1,70 mm. L’écart avec la façade fermée vaut 0,20 mm en conception et environ 0,30 mm sur le tranchage fourni. Mesure tes pièces. Aucun indice IP validé. Le [patron EPDM](Joint-EPDM-A4.pdf) reste facultatif.

## Vérifier les ajustements

- **Carte** · [Test ESP32](impression/gabarits/Test-ESP32.stl) et deux [rails](impression/06-Rail-ESP32-x2.stl). [Voir les appuis](vues/ESP32.png).
![Pince de profil et languette crantée sous la casquette](vues/Retenue.png)

- **Pince du micro** · [Essai X1C](impression/Test-pince-X1C.3mf) ou [STL](impression/gabarits/Test-pince.stl) à 100 %. Mâchoire de 4,4 mm, ouverture de 12 mm, bonnette de 44 mm. Vérifier les six rainures estimées sur les 13,5 mm de denture et la retenue au-dessus d’une table.
- **Câbles** · [Gabarit PETG](impression/gabarits/Test-PETG-passe-cables.stl) et inserts TPU 95A [micro](impression/04-TPU-Micro-3_6.stl) et [alimentation](impression/05-TPU-Alim-5.stl). Les diamètres extérieurs de 3,6 et 5 mm restent à mesurer. Faire la fente à vide selon la notice.

## Imprimer le coffret

[Station X1C · A et B](../../impression/BirdyGo-Atlas-Station-audio-AB-X1C.3mf) · [Station X1C · joint A](../../impression/BirdyGo-Atlas-Station-audio-X1C.3mf) · [Station X1C · joint B](../../impression/BirdyGo-Atlas-Station-audio-B-X1C.3mf) · [Ordre des quatre plateaux](../../impression/). Pour le PETG seul, utiliser le projet AMS à deux plateaux ci-dessous.

Ouvrir le [3MF](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) comme projet dans Bambu Studio. Profil X1 Carbon, buse de 0,4 mm, plaque PEI texturée et PETG générique. Vérifier les profils de bobines et les volumes de purge, surtout du marine au blanc.

| Plateau | Contenu | Estimation Bambu Studio |
|---|---|---|
| 1 | Façade de 92 × 130 mm, décor contre le plateau | 1 h 47 · 48 g |
| 2 | Cuve, casquette à bord jaune avec supports, deux rails et plateau de câble | À recalculer |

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

La commande `projects.py` actualise les pièces de la station dans les projets X1C existants à quatre et six plateaux et génère les versions B et AB de la station, la cuve seule et le plateau des deux joints. Pour utiliser Chromium et une autre installation de Bambu Studio, définir `ATLAS_CHROMIUM`, `ATLAS_FONT` (fichier de police gras) et `BAMBUSTUDIO` avec leurs chemins absolus.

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

Pour reconstruire uniquement l’éditeur à partir des modèles présents dans le dépôt, installer [fflate](https://github.com/101arrowz/fflate) à côté du générateur du cadre, dont l’éditeur réutilise les fonctions d’export. Depuis ce dossier, lancer les commandes suivantes.

```sh
npm install --prefix ../../cadres/cadre/sources --no-save manifold-3d@4.0.0 fflate@0.8.2
python sources/editor.py
```
