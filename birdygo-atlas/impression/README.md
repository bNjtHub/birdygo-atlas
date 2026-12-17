# BirdyGo Atlas · Projets X1 Carbon

Ouvrir le fichier 3MF **comme projet** dans Bambu Studio pour charger les réglages de tranchage. Les estimations correspondent à une buse de 0,4 mm et une plaque PEI texturée.

## Cadre avec pied renforcé

Choisir une seule variante selon les pièces à imprimer. Les trois projets utilisent le même pied ovale.

| Projet 3MF | Plateau 1 | Plateaux suivants |
|---|---|---|
| [Socle + pied](Socle-Pied-X1C.3mf) | Socle USB-C et pied en PETG bleu marine · 276 g, environ 8 h 30 | 2 · Plaque logo AMS |
| [Pied + logo](Pied-Logo-X1C.3mf) | Pied et plaque logo AMS · 245 g, environ 8 h 26 | Aucun |
| [Cadre renforcé](Cadre-Renforce-X1C.3mf) | Socle USB-C | 2 · Pied, 3 · Plaque logo AMS, 4 · Quatre cales TPU 95A sur bobine externe |

Avant de trancher le pied, vérifier dans **Strength** les 5 parois, les 6 couches supérieures et inférieures et le remplissage Gyroid à 20 %. Conserver les couches de 0,20 mm, le générateur Arachne et la première couche à 15 mm/s. Imprimer le pied sur le flanc sans supports et la plaque avec le logo contre le plateau. Pour le logo, associer les PETG dans l’ordre **bleu marine, blanc, turquoise, jaune**.

## Projets standard

| Projet 3MF | Pièces | Plateaux | Durée | Filament |
|---|---:|---:|---:|---:|
| [Cadre et station](BirdyGo-Atlas-Complet-X1C.3mf) | 17 | 6 | 25 h 02 | 577 g |
| [Cadre USB-C](BirdyGo-Atlas-Cadre-X1C.3mf) | 7 | 4 | 13 h 19 | 304 g |
| [Station audio · A](BirdyGo-Atlas-Station-audio-X1C.3mf) | 10 | 4 | 12 h 25 | 279 g |
| [Station audio · B](BirdyGo-Atlas-Station-audio-B-X1C.3mf) | 10 | 4 | 12 h 25 | 279 g |

### Ordre des plateaux

| Plateau | Projet complet | Cadre seul | Station seule |
|---|---|---|---|
| 1 | Cuve, plateau câble, deux rails, tirette | Socle USB-C | Cuve, plateau câble, deux rails, tirette |
| 2 | Façade de la station et logo du pied | Pied ovale | Façade de la station |
| 3 | Casquette avec supports | Logo du pied | Casquette avec supports |
| 4 | Socle USB-C | Quatre cales TPU | Joint et deux passe-câbles TPU |
| 5 | Pied ovale | | |
| 6 | Quatre cales, joint et deux passe-câbles TPU | | |

Associer les PETG dans l’ordre **bleu marine, blanc, turquoise, jaune**. Vérifier les profils et les purges selon les bobines. Pour le dernier plateau de chaque projet, sélectionner **TPU 95A sur bobine externe**, hors AMS. Trancher et vérifier chaque plateau avant envoi.

### Cuve rainurée en PETG

Pour remplacer uniquement la cuve, ouvre le [projet Cuve-X1C](../micros/station-audio/impression/Cuve-X1C.3mf). Le plateau 1 sert à tester la rainure avec le petit joint de 32 mm. Le plateau 2 contient la cuve seule. Elle est aussi incluse dans les projets station, complet et AMS. [Voir le montage de la rainure](https://birdygo.app/atlas/station-audio/#rainure).

### Joint de la station en TPU 95A

Ouvre le [comparatif X1C](../micros/station-audio/impression/Joint-TPU-X1C.3mf). Le plateau 1 contient le même gabarit vissé en PETG que Cuve-X1C. Sur le plateau 2, imprime les deux essais de 32 mm en TPU 95A sur bobine externe. Repère A à gauche et B à droite. [Compare les deux profils](https://birdygo.app/atlas/station-audio/#essai) avec les quatre vis des rails de 3 × 10 mm, puis récupère les vis.

Pour le joint entier, imprime le plateau 3 (A) ou 4 (B) du comparatif, ou le dernier plateau de la station correspondante avec les inserts. Le projet complet cadre + station contient A. Si tu as choisi B avec ce projet, retire le joint A du plateau 6 et imprime B séparément. Si tu préfères la mousse EPDM, retire l’objet **09 Joint TPU 95A** avant de trancher. Ne superpose pas les deux joints.

## Avant impression

- **Cadre** · Réutiliser le capot arrière gravé. Si nécessaire, [imprimer le capot à part](../cadres/cadre/impression/Capot.stl). Le [pied ovale de 56 mm](https://birdygo.app/atlas/cadre/#pied) est prévu pour une baguette de 30 mm, un fond en retrait de 19 mm et une inclinaison de 9°. Conserver son orientation sur le flanc, sans supports. Tester la stabilité à vide et le coulissement du [logo encastré](../cadres/cadre/README.md#pied-ovale-et-logo-birdygo).
- **Cales** · Les quatre cales de 1,55 mm ont des lèvres de 0,50 mm pour une dalle supposée de 0,85 mm. Vérifier le jeu réel. Adapter les cotes dans [l’éditeur du cadre](https://birdygo.app/atlas/cadre/#mesures) si nécessaire.
- **Station** · Prévoir une vis pour plastique de 2 × 8 mm pour la butée de la tirette et trois liens souples pour le cordon. Vérifier le Micverve de 12,1 mm et les gaines de 3,6 et 5 mm. Les [gabarits d’essai](../micros/station-audio/impression/gabarits/) et le [joint EPDM](../micros/station-audio/Joint-EPDM-A4.pdf) sont séparés. Suivre la [notice de montage](../micros/station-audio/Montage.txt).
