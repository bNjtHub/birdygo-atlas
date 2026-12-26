# L’atelier BirdyGo Atlas

[Retour au projet](../README.md) · [Stations audio](micros/) · [Installation Docker](deploiement/compose.yaml) · [Guides de l’application](../docs/index.md)

Dans les deux ateliers, **Matériel** propose les liens vers les articles identifiés. Les pièces restent transparentes pendant la rotation et passent en couleur quand tu les coches. Dans **Fichiers 3D** du cadre, choisis Boîtier, Pied ou Cales pour voir les pièces avant de les télécharger.

## Choisir un parcours

| Projet | Préparer | Construire | Mettre en service |
| --- | --- | --- | --- |
| Cadre | [Liste du matériel](https://birdygo.app/atlas/cadre/#materiel) | [Tutoriel 3D](https://birdygo.app/atlas/cadre/) | [Connecter la dalle](../README.fr.md#cadre) |
| Station audio | [Liste du matériel](https://birdygo.app/atlas/station-audio/#materiel) | [Tutoriel 3D](https://birdygo.app/atlas/station-audio/) | [Relier le micro](../README.fr.md#station) |
| Fond d’écran | PC Windows 10 ou 11 x64 | [Version portable ou installeur](https://birdygo.app/atlas/#windows) | [Brancher son Atlas](../applications/windows/#mon-atlas) |

Le cadre et la station audio se préparent en quatre étapes : **Choisir**, **Réunir**, **Imprimer** et **Monter**. Hors ligne, **Choisir** s’appelle **Réglages** et **Imprimer** s’appelle **Fichiers**. Les essais de la station sont dans **Gabarits**. Pour les premières versions de la casquette et du réflecteur, consulte le [guide des abris](ABRIS.md).

## Projets Bambu Studio

[Ensemble, cadre USB-C et station audio](impression/) · Trois projets X1 Carbon avec les pièces souples sur leur propre plateau. Le [pied ovale](https://birdygo.app/atlas/cadre/#pied) reçoit le logo en façade. Les deux projets avec cadre supposent que le capot est déjà imprimé.

## Construire le cadre

[![Cadre noir mat et palette de couleurs dans l’éditeur 3D](cadres/cadre/vues/Editeur-cadre.png)](https://birdygo.app/atlas/cadre/)

Dans **Configuration**, choisir séparément la couleur de la baguette et celle du pied. La plaque du logo reprend la teinte du pied.

[Éditeur 3D](https://birdygo.app/atlas/cadre/) · [Gabarits](https://birdygo.app/atlas/cadre/#gabarits) · [Patron du passe-partout](cadres/cadre/Passe-partout-A4.pdf)

[Notice du cadre Nielsen 30 × 40 cm](cadres/cadre/) · [Guide A4 et gabarit à taille réelle](cadres/cadre/Guide-cadre-A4.pdf) · [Vue 3D hors ligne](cadres/cadre/vues/Montage.html)

[Éditeur hors ligne](cadres/cadre/vues/Editeur-cadre.html) · [Socle standard + capot AMS](cadres/cadre/impression/Boitier-EE02/Atlas-Socle-Standard-et-Capot-AMS.3mf) · [Socle avec encoche et capot AMS](cadres/cadre/impression/Boitier-EE02/Atlas-Socle-Encoche-rivet-droit-290x390-et-Capot-AMS.3mf) · [Socle personnalisé](https://birdygo.app/atlas/cadre/#mon-cadre)

Pour la version avec batterie de la dalle Seeed EE02 de 13,3 pouces, commencer par le [socle](cadres/cadre/impression/01-Socle.3mf), puis le [capot et les deux clips](cadres/cadre/impression/02-Capot-et-clips.3mf). Le [plateau complet X1C](cadres/cadre/impression/Atlas-V1-X1C.3mf) réunit les mêmes pièces. Ces fichiers géométriques demandent de choisir le profil d’impression dans Bambu Studio.

Les [quatre cales PETG gravées](cadres/cadre/impression/Cales-PETG/) se posent sans colle. Dans **Cales**, télécharger le plateau de 0,80 mm. Si le fond laisse du jeu, ajouter une feuille de papier à plat derrière les cales en laissant la nappe libre. Retirer la feuille si la fermeture force.

## Construire la station audio

La casquette de 78 mm protège le haut du Micverve. Fixer la pince du micro sur la languette crantée, au-dessus de la butée. Le [projet X1C de la station](impression/BirdyGo-Atlas-Station-audio-X1C.3mf) réunit les trois plateaux PETG et le joint de façade avec les deux inserts sur un quatrième plateau en TPU hors AMS.

La [finition AMS](micros/station-audio/impression/AMS-4/) associe une façade bleu marine, un liseré turquoise et une casquette à bord jaune. [Voir le logo en détail](micros/station-audio/vues/Atlas-AMS-4-Logo.png).

[Éditeur 3D](https://birdygo.app/atlas/station-audio/) · [Gabarits](https://birdygo.app/atlas/station-audio/#gabarits) · [Cuve rainurée seule](micros/station-audio/impression/Cuve-X1C.3mf) · [Profils en 3D](https://birdygo.app/atlas/station-audio/#joints) · [Station X1C avec A et B](impression/BirdyGo-Atlas-Station-audio-AB-X1C.3mf) · [Deux joints TPU 95A](micros/station-audio/impression/Joint-TPU-X1C.3mf) · [Joint EPDM](micros/station-audio/Joint-EPDM-A4.pdf)

1. **Fabriquer la station** avec le [boîtier imprimé](micros/station-audio/). Utiliser [l’éditeur hors ligne](micros/station-audio/vues/Editeur-station-audio.html), ouvrir le [projet Bambu Studio AMS](micros/station-audio/impression/AMS-4/BirdyGo-Atlas-AMS.3mf) ou consulter les [STL et gabarits](micros/station-audio/impression/).
2. **Monter le micro et les câbles** en suivant la [notice](micros/station-audio/Montage.txt) et la [vue 3D du câble de 1,50 m](micros/station-audio/vues/Montage-cables.html).
3. **Préparer et tester la carte** avec le [projet PlatformIO et les scripts de capture](micros/esp32-s3/). Enregistrer 15 secondes avec ou sans le filtre 50 Hz et [comparer les mesures](micros/esp32-s3/Journal.md).
4. **[Relier la station à BirdNET-Go](../README.fr.md#station)** en RTSP sur TCP. Le filtre 50 Hz est actif par défaut et les prises de diagnostic restent disponibles pendant le direct.

[![Éditeur de la station audio avec la façade marine et la casquette à bord jaune](micros/station-audio/vues/Editeur-station-audio.png)](https://birdygo.app/atlas/station-audio/)

**Couleur du boîtier** permet de prévisualiser la cuve, la façade et la casquette dans la même teinte, en finition AMS ou monochrome. Pour l’impression, choisir la bobine dans Bambu Studio.

## Autres montages audio

| Matériel | Dossier |
|---|---|
| Micverve USB-C, première façade de 76 mm | [Boîtier à clips](micros/station-audio-v1/) · [Pièces de réparation](micros/station-audio/impression/reparation/) |
| Micro numérique INMP441 sur bus I²S | [Compact V2 et câblage](micros/compact-v2/) |
| Micro-cravate AGPTEK avec Raspberry Pi | [Abri mural et montage réseau](micros/agptek/) |
| Réflecteur sur poteau | [Parabole de 250 mm et fixations](micros/parabole/) |

## Retrouver les fichiers

Chaque modèle regroupe les pièces dans `impression/`, les aperçus et les pages HTML dans `vues/` et les générateurs dans `sources/`. Télécharger les pages HTML et les ouvrir dans un navigateur avec WebGL.

- [Logos et motifs vectoriels](logos/) · [Vidéos et comparaisons audio](medias/)
- [Bibliothèques et polices communes](sources/) · [Dépendances Python](sources/requirements.txt)

Pour les captures avec Chromium, installer le navigateur avec `python -m playwright install chromium`. Les aperçus Micverve utilisent Microsoft Edge sous Windows. Les dimensions des modèles sont en millimètres.

L’oiseau et la palette proviennent de [BirdyGo](https://birdygo.app/). Le visualiseur embarque [Three.js r160](sources/LICENSE-three.txt). Le lettrage utilise [Nunito](sources/LICENSE-Nunito.txt).
