# BirdyGo Atlas · Station audio

[Éditeur 3D](https://birdygo.app/atlas/station-audio/) · [Gabarits](https://birdygo.app/atlas/station-audio/#gabarits) · [Joint EPDM A4](Joint-EPDM-A4.pdf) · [Atelier](../../) · [Projet Bambu Studio](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) · [Vue 3D en quatre couleurs](vues/Atlas-AMS-4.html) · [Notice de montage](Montage.txt)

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
4. Télécharger le kit, le PETG seul ou les inserts TPU seuls. Le menu sous le bouton donne accès aux fichiers individuels. Le ZIP contient aussi la notice et le patron du joint. Les diamètres du fichier Lire-moi correspondent aux valeurs choisies dans l’éditeur.

Le projet AMS contient deux plateaux X1C. Les autres 3MF sont des plateaux géométriques de 256 × 256 mm. Sélectionner la machine et la matière, puis vérifier les supports sous le berceau dans Bambu Studio. Imprimer les 3MF ou les STL, sans doubler les pièces.

## Vérifier les ajustements

- **Carte** · [Test ESP32](impression/gabarits/Test-ESP32.stl) et deux [rails](impression/06-Rail-ESP32-x2.stl). [Voir les appuis](vues/ESP32.png).
- **Micro Ø 12,1 mm** · [Berceau d’essai](impression/gabarits/Test-station-audio-12_1.stl) et [tirette 07](impression/07-Tirette.stl). [Voir la fermeture](vues/Retenue.png).
- **Câbles** · [Gabarit PETG](impression/gabarits/Test-PETG-passe-cables.stl) et inserts TPU 95A [micro](impression/04-TPU-Micro-3_6.stl) et [alimentation](impression/05-TPU-Alim-5.stl). Les diamètres extérieurs de 3,6 et 5 mm restent à mesurer. Faire la fente à vide selon la notice.

## Imprimer le coffret

[Projet X1C avec les deux passe-câbles TPU](../../impression/BirdyGo-Atlas-Station-audio-X1C.3mf) · [Ordre des quatre plateaux](../../impression/). Pour le PETG seul, utiliser le projet AMS à deux plateaux ci-dessous.

Ouvrir le [3MF](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) comme projet dans Bambu Studio. Profil X1 Carbon, buse de 0,4 mm, plaque PEI texturée et PETG générique. Vérifier les profils de bobines et les volumes de purge, surtout du marine au blanc.

| Plateau | Contenu | Estimation Bambu Studio |
|---|---|---|
| 1 | Façade de 92 × 130 mm, décor contre le plateau | 1 h 47 · 48 g |
| 2 | Cuve, casquette à bord jaune avec supports, deux rails, tirette et plateau de câble | 7 h 27 · 215 g |

Associer les filaments du projet aux bobines de l’AMS dans cet ordre. Le décor de façade mesure 0,6 mm de profondeur, soit trois couches de 0,2 mm.

| N° | PETG | Motif |
|---|---|---|
| 1 | Marine | Fond de façade, œil plein, cuve, casquette et accessoires |
| 2 | Blanc | Birdy et plumes |
| 3 | Turquoise | Liseré de 1,5 mm, oiseau, Go et onde sonore |
| 4 | Jaune | Bord de casquette, bec, plume, point et ATLAS |

Pour importer les [STL AMS](impression/AMS-4/), sélectionnez les quatre fichiers 02 ensemble comme un seul objet à quatre parties. Importez ensuite les deux fichiers 03 ensemble comme un objet à deux parties. Conservez les origines communes. Le bord jaune occupe les derniers 3,6 mm de la casquette. La [façade monochrome](impression/02-Facade.stl) est une alternative. Imprimer les deux inserts TPU séparément. Les [réparations](impression/reparation/) concernent le modèle de 76 mm.

## Monter et tester

Suivre la [notice](Montage.txt), le [patron du joint EPDM](Gabarit-joints.svg) et le [montage interactif](vues/Montage-cables.html). Tester la cuve vide hors tension avant de monter la carte. Brancher le Micverse sur USB et l’alimentation sur COM.

[Vue éclatée](vues/Atlas-station-audio.html) · [Passage des câbles](vues/Passage.png) · [Rangement du cordon](vues/Rangement.png) · [Diagnostic ESP32-S3](../esp32-s3/)

## Régénérer les fichiers

Depuis ce dossier, avec les [dépendances Python](../../sources/requirements.txt) et Edge, installer Poppler (`pdftoppm` dans le PATH) puis exécuter dans l’ordre les commandes suivantes. Le générateur AMS utilise les modèles de machine de Bambu Studio installé sous Windows et le profil PETG du [projet X1C de la parabole](../parabole/impression/BirdyGo-Atlas-Parabole-250-orientable-X1C.3mf).

```sh
python sources/build.py
python sources/ams.py
python sources/images.py
python sources/cables.py
python sources/marine.py
```

Pour reconstruire uniquement l’éditeur à partir des modèles présents dans le dépôt, installer [fflate](https://github.com/101arrowz/fflate) à côté du générateur Apollon, dont l’éditeur réutilise les fonctions d’export. Depuis ce dossier, lancer les commandes suivantes.

```sh
npm install --prefix ../../cadres/cadre/sources --no-save manifold-3d@4.0.0 fflate@0.8.2
python sources/editor.py
```
