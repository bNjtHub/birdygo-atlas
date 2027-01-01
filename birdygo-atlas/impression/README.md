# BirdyGo Atlas · Projets X1 Carbon

Ouvrir le fichier 3MF **comme projet** dans Bambu Studio pour charger les réglages de tranchage. Les estimations correspondent à une buse de 0,4 mm et une plaque PEI texturée. Pour les projets avec socle, elles datent d’un socle plus petit : prévoir environ 13 g de PETG en plus.

## Cadre avec pied renforcé

Choisir une seule variante selon les pièces à imprimer. Les trois projets utilisent le même pied ovale.

| Projet 3MF | Plateau 1 | Plateaux suivants |
|---|---|---|
| [Socle + pied](Socle-Pied-X1C.3mf) | Socle USB-C et pied en PETG bleu marine · 276 g, environ 8 h 30 | 2 · Plaque logo AMS |
| [Pied + logo](Pied-Logo-X1C.3mf) | Pied et plaque logo AMS · 245 g, environ 8 h 26 | Aucun |
| [Cadre renforcé](Cadre-Renforce-X1C.3mf) | Socle USB-C | 2 · Pied, 3 · Plaque logo AMS, 4 · Quatre cales PETG |

- **Socle + pied** et **Pied + logo** utilisent quatre parois et un remplissage gyroïde à 15 %. Garder les supports localisés dans les ovales.
- **Cadre renforcé** utilise cinq parois et un remplissage gyroïde à 20 %. Son pied s’imprime sans supports.

Les trois projets prévoient six couches supérieures et inférieures. Garder le pied sur le flanc et le décor de la plaque contre le plateau. Pour le logo, associer les PETG dans l’ordre **bleu marine, blanc, turquoise, jaune**.

## Projets standard

| Projet 3MF | Pièces | Plateaux | Durée | Filament |
|---|---:|---:|---:|---:|
| [Cadre et station · A et B](BirdyGo-Atlas-Complet-X1C.3mf) | 18 | 6 | 25 h 13 | 578 g |
| [Station audio · A et B](BirdyGo-Atlas-Station-audio-AB-X1C.3mf) | 11 | 4 | 12 h 36 | 280 g |
| [Cadre USB-C](BirdyGo-Atlas-Cadre-X1C.3mf) | 7 | 4 | 13 h 19 | 304 g |
| [Station audio · A](BirdyGo-Atlas-Station-audio-X1C.3mf) | 10 | 4 | 12 h 25 | 279 g |
| [Station audio · B](BirdyGo-Atlas-Station-audio-B-X1C.3mf) | 10 | 4 | 12 h 25 | 279 g |

### Ordre des plateaux

| Plateau | Projet complet | Cadre seul | Station seule |
|---|---|---|---|
| 1 | Cuve, plateau câble, deux rails | Socle USB-C | Cuve, plateau câble, deux rails |
| 2 | Façade de la station et logo du pied | Pied ovale | Façade de la station |
| 3 | Casquette avec supports | Logo du pied | Casquette avec supports |
| 4 | Socle USB-C | Quatre cales PETG | Joints A et B et deux passe-câbles TPU (version AB) |
| 5 | Pied ovale | | |
| 6 | Joints A et B et deux passe-câbles TPU | | |
| 7 | Quatre cales PETG | | |

Associer les PETG dans l’ordre **bleu marine, blanc, turquoise, jaune**. Vérifier les profils et les purges selon les bobines. Pour les joints et passe-câbles uniquement, sélectionner **TPU 95A sur bobine externe**, hors AMS. Trancher et vérifier chaque plateau avant envoi.

### Cuve rainurée en PETG

Pour remplacer uniquement la cuve, ouvre le [projet Cuve-X1C](../micros/station-audio/impression/Cuve-X1C.3mf). Il contient uniquement la cuve, sur un plateau. [Voir la rainure](https://birdygo.app/atlas/station-audio/#rainure).

### Joints de la station en TPU 95A

Les deux joints de 76 × 122 mm se trouvent sur le **plateau 4 de la station AB** et le **plateau 6 du projet cadre et station**. Les versions A et B de la station restent disponibles pour imprimer un seul profil.

Pour imprimer uniquement les deux joints, ouvre le [plateau X1C des joints](../micros/station-audio/impression/Joint-TPU-X1C.3mf). Prévois environ 30 min et 2,55 g de TPU 95A sur bobine externe. Repère A à gauche et B à droite avant de les décoller. [Voir les profils dans la rainure](https://birdygo.app/atlas/station-audio/#joints). Monte un seul joint à la fois. Pour la mousse EPDM, retire les deux joints TPU avant de trancher.

## Avant impression

- **Cadre** · Le socle USB-C standard de ces projets mesure 201 × 89 mm et va avec le [capot gravé](../cadres/cadre/impression/Boitier-EE02/Capot.stl) ou le [capot AMS](../cadres/cadre/impression/Boitier-EE02/Capot-Atlas-AMS.3mf), à imprimer à part avec les boutons et la glissière. Un capot de 169 mm vient d’un ancien socle et ne s’y visse pas. Le [pied ovale de 56 mm](https://birdygo.app/atlas/cadre/#pied) est prévu pour une baguette de 30 mm, un fond en retrait de 19 mm et une inclinaison de 9°. Conserver son orientation sur le flanc, sans supports. Tester la stabilité à vide et le coulissement du [logo encastré](../cadres/cadre/README.md#pied-ovale-et-logo-birdygo).
- **Cales** · PETG de 0,80 mm, quatre couches de 0,20 mm, gravures vers le haut. Si le fond laisse du jeu, ajouter une feuille de papier à plat derrière les cales en laissant la nappe libre. Retirer la feuille si la fermeture force.
- **Station** · Vérifier la pince sur le [gabarit X1C](../micros/station-audio/impression/Test-pince-X1C.3mf). Prévoir trois liens souples pour le cordon. Vérifier le Micverve de 12,1 mm et les gaines de 2,3 mm (micro), 3,6 mm (USB-C) et 2,5 mm (masse). Les [gabarits d’essai](../micros/station-audio/impression/gabarits/) et le [joint EPDM](../micros/station-audio/Joint-EPDM-A4.pdf) sont séparés. Suivre la [notice de montage](../micros/station-audio/Montage.txt).
