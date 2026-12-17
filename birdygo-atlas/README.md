# L’atelier BirdyGo Atlas

[Retour au projet](../README.md) · [Stations audio](micros/) · [Installation Docker](deploiement/compose.yaml) · [Guides de l’application](../docs/index.md)

## Construire le cadre Apollon

[Notice du cadre Nielsen 30 × 40 cm](cadres/apollon/) · [Guide A4 et gabarit à taille réelle](cadres/apollon/Guide-Apollon-A4.pdf) · [Vue 3D hors ligne](cadres/apollon/vues/Montage.html)

[Éditeur 3D et export des pièces](cadres/apollon/vues/Editeur-Apollon.html) · [Socle carte seule](cadres/apollon/impression/Socle-USB-C.stl) · [Capot commun](cadres/apollon/impression/Capot.stl)

Pour la version avec batterie de la dalle Seeed EE02 de 13,3 pouces, commencer par le [socle](cadres/apollon/impression/01-Socle.3mf), puis le [capot et les deux clips](cadres/apollon/impression/02-Capot-et-clips.3mf). Le [plateau complet X1C](cadres/apollon/impression/Atlas-V1-X1C.3mf) réunit les mêmes pièces. Ces fichiers géométriques demandent de choisir le profil d’impression dans Bambu Studio.

Pour le montage classique hors éditeur, imprimer aussi les [quatre cales e-ink](cadres/apollon/impression/03-Cales-EInk.3mf) et suivre le [plan de pose](cadres/apollon/vues/Cales-EInk.svg). Le kit de l’éditeur contient déjà ses propres cales ajourées.

## Capter le son avec un ESP32-S3

1. **Fabriquer la station** avec le [Micverse Pluie](micros/micverse-pluie/). Ouvrir le [projet Bambu Studio AMS](micros/micverse-pluie/impression/AMS-4/BirdyGo-Atlas-AMS.3mf) ou consulter les [STL et gabarits](micros/micverse-pluie/impression/).
2. **Monter le micro et les câbles** en suivant la [notice](micros/micverse-pluie/Montage.txt) et la [vue 3D du câble de 1,50 m](micros/micverse-pluie/vues/Montage-cables.html).
3. **Préparer et tester la carte** avec le [projet PlatformIO et les scripts de capture](micros/esp32-s3/). Le diagnostic enregistre 15 secondes sur demande. Consulter le [journal des mesures à 50 Hz](micros/esp32-s3/Journal.md).

[![Boîtier Micverse Pluie, façade blanche et casquette marine](micros/micverse-pluie/vues/Atlas-AMS-4.png)](micros/micverse-pluie/)

## Autres montages audio

| Matériel | Dossier |
|---|---|
| Micverse USB-C, première façade de 76 mm | [Boîtier à clips](micros/micverse/) · [Pièces de réparation](micros/micverse-pluie/impression/reparation/) |
| Micro numérique INMP441 sur bus I²S | [Compact V2 et câblage](micros/compact-v2/) |
| Micro-cravate AGPTEK avec Raspberry Pi | [Abri mural et montage réseau](micros/agptek/) |
| Réflecteur sur poteau | [Parabole de 250 mm et fixations](micros/parabole/) |

## Retrouver les fichiers

Chaque modèle regroupe les pièces dans `impression/`, les aperçus et les pages HTML dans `vues/` et les générateurs dans `sources/`. Télécharger les pages HTML et les ouvrir dans un navigateur avec WebGL.

- [Logos et motifs vectoriels](logos/) · [Vidéos et comparaisons audio](medias/)
- [Bibliothèques et polices communes](sources/) · [Dépendances Python](sources/requirements.txt)

Pour les captures avec Chromium, installer le navigateur avec `python -m playwright install chromium`. Les aperçus Micverse utilisent Microsoft Edge sous Windows. Les dimensions des modèles sont en millimètres.

L’oiseau et la palette proviennent de [BirdyGo](https://birdygo.app/). Le visualiseur embarque [Three.js r160](sources/LICENSE-three.txt). Le lettrage utilise [Nunito](sources/LICENSE-Nunito.txt).
