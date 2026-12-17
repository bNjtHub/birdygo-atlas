# BirdyGo Atlas · Projets X1 Carbon

Choisir **le projet complet ou les deux projets séparés**. Les trois fichiers s’ouvrent comme projets dans Bambu Studio. Les estimations de tranchage correspondent à une buse de 0,4 mm et une plaque PEI texturée.

| Projet 3MF | Pièces | Plateaux | Durée | Filament |
|---|---:|---:|---:|---:|
| [Cadre et station](BirdyGo-Atlas-Complet-X1C.3mf) | 16 | 6 | 24 h 36 | 570 g |
| [Cadre USB-C](BirdyGo-Atlas-Cadre-X1C.3mf) | 7 | 4 | 13 h 19 | 304 g |
| [Station audio](BirdyGo-Atlas-Station-audio-X1C.3mf) | 9 | 4 | 11 h 58 | 272 g |

## Ordre des plateaux

| Plateau | Projet complet | Cadre seul | Station seule |
|---|---|---|---|
| 1 | Cuve, plateau câble, deux rails, tirette | Socle USB-C | Cuve, plateau câble, deux rails, tirette |
| 2 | Façade de la station et logo du pied | Pied ovale | Façade de la station |
| 3 | Casquette avec supports | Logo du pied | Casquette avec supports |
| 4 | Socle USB-C | Quatre cales TPU | Deux passe-câbles TPU |
| 5 | Pied ovale | | |
| 6 | Quatre cales et deux passe-câbles TPU | | |

Associer les PETG dans l’ordre **bleu marine, blanc, turquoise, jaune**. Vérifier les profils et les purges selon les bobines. Pour le dernier plateau de chaque projet, sélectionner **TPU 95A sur bobine externe**, hors AMS. Trancher et vérifier chaque plateau avant envoi.

## Avant impression

- **Cadre** · Réutiliser le capot arrière gravé. Si nécessaire, [imprimer le capot à part](../cadres/cadre/impression/Capot.stl). Le [pied ovale de 56 mm](https://birdygo.app/atlas/#pied) est prévu pour une baguette de 30 mm, un fond en retrait de 19 mm et une inclinaison de 9°. Conserver son orientation sur le flanc, sans supports. Tester la stabilité à vide et le coulissement du [logo encastré](../cadres/cadre/README.md#pied-ovale-et-logo-birdygo).
- **Cales** · Les quatre cales de 1,55 mm ont des lèvres de 0,50 mm pour une dalle supposée de 0,85 mm. Vérifier le jeu réel. Adapter les cotes dans [l’éditeur du cadre](https://birdygo.app/atlas/#mesures) si nécessaire.
- **Station** · Vérifier le micro de 12,1 mm et les gaines de 3,6 et 5 mm. Les [gabarits d’essai](../micros/station-audio/impression/gabarits/) et le [joint EPDM](../micros/station-audio/Joint-EPDM-A4.pdf) sont séparés. Suivre la [notice de montage](../micros/station-audio/Montage.txt).
