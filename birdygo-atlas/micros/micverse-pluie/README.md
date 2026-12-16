# Micverse Pluie · ESP32-S3

[Atelier](../../) · [Projet Bambu Studio](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) · [Vue 3D en quatre couleurs](vues/Atlas-AMS-4.html) · [Notice de montage](Montage.txt)

Prototype sous avancée de toit, alimenté en USB 5 V. Le micro et la bonnette restent exposés. Aucun indice IP validé.

![Logo de la façade AMS](vues/Atlas-AMS-4-Logo.png)

## Vérifier les ajustements

- **Carte** · [Test ESP32](impression/gabarits/Test-ESP32.stl) et deux [rails](impression/06-Rail-ESP32-x2.stl). [Voir les appuis](vues/ESP32.png).
- **Micro Ø 12,1 mm** · [Berceau d’essai](impression/gabarits/Test-Micverse-12_1.stl) et [tirette 07](impression/07-Tirette.stl). [Voir la fermeture](vues/Retenue.png).
- **Câbles** · [Gabarit PETG](impression/gabarits/Test-PETG-passe-cables.stl) et inserts TPU 95A [micro](impression/04-TPU-Micro-3_6.stl) et [alimentation](impression/05-TPU-Alim-5.stl). Les diamètres extérieurs de 3,6 et 5 mm restent à mesurer. Faire la fente à vide selon la notice.

## Imprimer le coffret

Ouvrir le [3MF](impression/AMS-4/BirdyGo-Atlas-AMS.3mf) comme projet dans Bambu Studio. Profil X1 Carbon, buse de 0,4 mm, plaque PEI texturée et PETG générique. Vérifier les profils de bobines et les volumes de purge, surtout du marine au blanc.

| Plateau | Contenu | Estimation Bambu Studio |
|---|---|---|
| 1 | Façade de 92 × 130 mm, décor contre le plateau | 1 h 47 · 48 g |
| 2 | Cuve, casquette avec supports, deux rails, tirette et plateau de câble | 6 h 43 · 203 g |

Associer les filaments du projet aux bobines de l’AMS dans cet ordre. Le décor mesure 0,6 mm de profondeur, soit trois couches de 0,2 mm.

| N° | PETG | Motif |
|---|---|---|
| 1 | Marine | Birdy, œil et pièces du plateau 2 |
| 2 | Blanc | Fond, aile et reflet de l’œil |
| 3 | Turquoise | Oiseau, Go et onde sonore |
| 4 | Jaune | Bec, plume, point et ATLAS |

Les [quatre STL de façade](impression/AMS-4/) s’importent ensemble comme un seul objet à quatre parties. La [façade monochrome](impression/02-Facade.stl) est une alternative. Imprimer les deux inserts TPU séparément. Les [réparations](impression/reparation/) concernent le modèle de 76 mm.

## Monter et tester

Suivre la [notice](Montage.txt), le [patron du joint EPDM](Gabarit-joints.svg) et le [montage interactif](vues/Montage-cables.html). Tester la cuve vide hors tension avant de monter la carte. Brancher le Micverse sur USB et l’alimentation sur COM.

[Vue éclatée](vues/Atlas-Micverse-Pluie.html) · [Passage des câbles](vues/Passage.png) · [Rangement du cordon](vues/Rangement.png) · [Diagnostic ESP32-S3](../esp32-s3/)

## Régénérer les fichiers

Depuis ce dossier, avec les [dépendances Python](../../sources/requirements.txt) et Edge, exécuter dans l’ordre les commandes suivantes. Le générateur AMS utilise les modèles de machine de Bambu Studio installé sous Windows et le profil PETG du [projet X1C de la parabole](../parabole/impression/BirdyGo-Atlas-Parabole-250-orientable-X1C.3mf).

```sh
python sources/build.py
python sources/ams.py
python sources/images.py
python sources/cables.py
python sources/marine.py --ams
```
