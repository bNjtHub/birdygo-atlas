<h1 align="center">
  <img src="src/fugleramme/web/static/birdygo-atlas.svg" width="270" alt="BirdyGo Atlas">
</h1>
<p align="center">
  <strong><img src="docs/assets/flag-fr.svg" width="18" height="12" alt=""> Français</strong> ·
  <a href="README.en.md"><img src="docs/assets/flag-gb.svg" width="18" height="12" alt=""> English</a>
</p>
<p align="center"><strong>Du chant à l’image.</strong></p>
<p align="center">
  <a href="https://birdygo.app/atlas/">Découvrir le projet</a> ·
  <a href="README.fr.md">Guide pas à pas</a> ·
  <a href="birdygo-atlas/">Atelier 3D</a>
</p>

Un merle chante, puis une mésange lui répond. BirdNET-Go reconnaît leurs chants. BirdyGo Atlas réunit les oiseaux entendus dans le jardin sur une planche illustrée qui évolue au fil de la journée.

[![Exemple de planche naturaliste avec une mésange, un rougegorge et une sittelle](applications/windows/demo/1.png)](https://birdygo.app/atlas/)

## Par où commencer ?

| Ton projet | Ce qu’il te faut | Première étape |
| --- | --- | --- |
| Essayer sur PC | Windows 10 ou 11 x64 | [Portable 0.5.1 (.exe)](https://birdygo.app/atlas/windows/birdygo-atlas.exe) · [Installeur de test (.msi)](https://birdygo.app/atlas/windows/BirdyGo-Atlas-0.5.1-x64-Test.msi) · [Guide Windows](applications/windows/) |
| Afficher les oiseaux du jardin | Une machine avec Docker et une source audio pour BirdNET-Go | [Installer Atlas](README.fr.md#démarrage-rapide-avec-docker) |
| Fabriquer un cadre | Une dalle Seeed de 13,3 pouces, une carte EE02 et un cadre 30 × 40 cm | [Vérifier le matériel](https://birdygo.app/atlas/cadre/#materiel) · [Monter le cadre](README.fr.md#cadre) |
| Construire une station audio | Un ESP32-S3 compatible USB hôte et un micro Micverve | [Vérifier le matériel](https://birdygo.app/atlas/station-audio/#materiel) · [Configurer le son](README.fr.md#station) |

Sur Windows, **Démo hors ligne** fait défiler douze scènes simulées, sans micro ni serveur. Choisis ensuite **Mon Atlas** pour utiliser ton installation. L’installeur de test ajoute Atlas au menu Démarrer. Sa signature locale peut déclencher un avertissement Windows. La version portable est non signée. [Vérifier l’empreinte SHA-256](https://birdygo.app/atlas/guide/#verification).

## Dans l’atelier

| [Le cadre à encre électronique](https://birdygo.app/atlas/cadre/) | [La station audio](https://birdygo.app/atlas/station-audio/) |
| --- | --- |
| [![Cadre sur pied](birdygo-atlas/projet/cadre.png)](https://birdygo.app/atlas/cadre/) | [![Station complète avec casquette, micro et bonnette](birdygo-atlas/projet/station-audio.png)](https://birdygo.app/atlas/station-audio/) |
| [Notice](birdygo-atlas/cadres/cadre/) · [Passe-partout A4](birdygo-atlas/cadres/cadre/Passe-partout-A4.pdf) · [Pièces](birdygo-atlas/cadres/cadre/impression/) | [Notice](birdygo-atlas/micros/station-audio/) · [Joint TPU](birdygo-atlas/micros/station-audio/impression/Joint-TPU-X1C.3mf) · [Joint EPDM](birdygo-atlas/micros/station-audio/Joint-EPDM-A4.pdf) · [Firmware](birdygo-atlas/micros/esp32-s3/) |

### Préparer le matériel

Dans les éditeurs [Cadre](https://birdygo.app/atlas/cadre/#materiel) et [Station audio](https://birdygo.app/atlas/station-audio/#materiel), coche ce que tu as déjà. Les pièces passent du gris translucide à leur couleur et les cases restent enregistrées dans ton navigateur. Pour examiner un détail, retrouve les **Vues 3D** dans **Configuration**.

### Adapter le cadre à son fond

| [Dos du cadre et pied ovale](https://birdygo.app/atlas/cadre/) | [Boîtier USB-C et logo quatre couleurs](https://birdygo.app/atlas/cadre/#materiel) |
| --- | --- |
| ![Pied central ajouré et câble USB-C](birdygo-atlas/projet/cadre-dos.png) | ![Capot bleu marine, quatre poussoirs, interrupteur et guide LED](birdygo-atlas/projet/boitier-ee02.png) |

Dans [Mon cadre](https://birdygo.app/atlas/cadre/#mon-cadre), garde **Standard** si le socle passe sous les fixations. Sinon, choisis **Personnalisé**, mesure le fond et place les rivets ou les crochets. Vérifie les conflits en 3D, puis imprime le [gabarit A4](https://birdygo.app/atlas/cadre/#gabarits) à 100 %. Contrôle le trait de 100 mm avant toute découpe.

Les [quatre cales PETG](birdygo-atlas/cadres/cadre/impression/Cales-PETG/) se posent sans adhésif. Dans [Cales](https://birdygo.app/atlas/cadre/#cales), télécharge le plateau PETG de 0,80 mm. Si le fond laisse du jeu, ajouter une feuille de papier à plat derrière les cales en laissant la nappe libre. Retirer la feuille si la fermeture force. Le [socle 290 × 390 mm à quatre plots](birdygo-atlas/cadres/cadre/impression/Boitier-EE02/Personnalise-290x390/) comporte une encoche pour le rivet droit à 38 mm du bord droit et 118 mm du bas. Vérifie ces deux mesures avant de l’utiliser.

### Fixer le micro sous la casquette

La pince du micro s’accroche à la languette intégrée à la casquette. Dans [l’éditeur de la station](https://birdygo.app/atlas/station-audio/), choisis **Pince** pour masquer la bonnette ou **Butée** pour voir les dents de profil. Vérifie la pince, la carte et le joint dans [Essais](https://birdygo.app/atlas/station-audio/#gabarits) avant de télécharger les [plateaux de la station](https://birdygo.app/atlas/station-audio/#fichiers).

[![Dents de la pince dans les rainures et butée sous les mâchoires](birdygo-atlas/micros/station-audio/vues/Retenue.png)](https://birdygo.app/atlas/station-audio/#montage)

Essaie le [gabarit de pince](birdygo-atlas/micros/station-audio/impression/Test-pince-X1C.3mf) à 100 % avant d’imprimer la [casquette seule](birdygo-atlas/micros/station-audio/impression/Casquette-X1C.3mf). Les six rainures sont estimées d’après la photo de la pince. Vérifie la tenue au-dessus d’une table, câble détendu et bonnette en place.

Les deux prototypes se construisent séparément. Vérifie les cotes et imprime les pièces d’essai avant de lancer un plateau complet. La station est prévue sous abri. Aucun indice d’étanchéité n’a été validé.

## Pour aller plus loin

- [Guide de démarrage et dépannage](README.fr.md) · [Écrans, téléviseur et macOS](docs/screens.md) · [Installation sur Raspberry Pi](docs/install.md)
- [Fichiers Bambu Studio](birdygo-atlas/impression/) · [Autres montages audio](birdygo-atlas/micros/) · [Galerie locale](docs/birdygo-gallery.md)
- [Serveur](src/fugleramme/) · [Appli Windows](applications/windows/) · [Documentation](docs/index.md) · [Contribuer](CONTRIBUTING.md) · [Sécurité](SECURITY.md)

## Crédits et licences

BirdyGo Atlas est adapté de [Fugleramme](https://github.com/arnegiacomo/fugleramme) d’Arne Giacomo Munthe-Kaas. Les commandes et les variables conservent le nom Fugleramme. Le code est sous [licence MIT](LICENSE). Les [illustrations Classic](assets/artwork/classic/ATTRIBUTION.md) et les planches de démonstration sont sous CC BY-SA 4.0. BirdNET-Go s’installe séparément et son modèle est réservé aux usages non commerciaux. La marque et le logo BirdyGo restent la propriété de BirdyGo.

[Licences détaillées et sources](README.en.md#license) · [Données et polices](assets/ATTRIBUTION.md) · [Icônes de l’application](applications/windows/icons/)
