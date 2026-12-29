<h1 align="center">
  <img src="src/fugleramme/web/static/birdygo-atlas.svg" width="270" alt="BirdyGo Atlas">
</h1>
<p align="center">
  <strong><img src="docs/assets/flag-fr.svg" width="18" height="12" alt=""> Français</strong> ·
  <a href="README.en.md"><img src="docs/assets/flag-gb.svg" width="18" height="12" alt=""> English</a>
</p>
<p align="center"><strong>Du chant à l’image.</strong></p>
<p align="center">
  <a href="https://birdygo.app/atlas/?lang=fr">Découvrir le projet</a> ·
  <a href="README.fr.md">Guide pas à pas</a> ·
  <a href="birdygo-atlas/">Atelier 3D</a>
</p>

Un merle chante, puis une mésange lui répond. [BirdNET-Go](https://github.com/tphakala/birdnet-go) reconnaît leurs chants. BirdyGo Atlas réunit les oiseaux entendus dans le jardin sur une planche illustrée qui évolue au fil de la journée. Chaque espèce est représentée par une illustration ancienne. La planche s’affiche dans un navigateur, sur un téléviseur ou sur un Raspberry Pi avec un écran Inky Impression.

[![Exemple de planche naturaliste avec une mésange, un rougegorge et une sittelle](applications/windows/demo/1.png)](https://birdygo.app/atlas/?lang=fr)

## Par où commencer ?

| Ton projet | Ce qu’il te faut | Première étape |
| --- | --- | --- |
| Essayer sur PC | Windows 10 ou 11 x64 | [Portable 0.6.0 (.exe)](https://birdygo.app/atlas/windows/birdygo-atlas.exe) · [Installeur (.msi)](https://birdygo.app/atlas/windows/BirdyGo-Atlas-0.6.0-x64.msi) · [Guide Windows](README.fr.md#essayer-sur-windows) |
| Afficher les oiseaux du jardin | Une machine avec Docker et une source audio pour BirdNET-Go | [Installer Atlas](README.fr.md#démarrage-rapide-avec-docker) |
| Fabriquer un cadre | [Kit Seeed 13,3 pouces avec carte EE02](https://www.seeedstudio.com/XIAO-ePaper-DIY-Kit-EE02-for-13-3-Spectratm-6-E-Ink.html?sensecap_affiliate=wDRQgtG&referring_service=link) (lien affilié) et un cadre 30 × 40 cm | [Vérifier le matériel](https://birdygo.app/atlas/cadre/?lang=fr#materiel) · [Monter le cadre](README.fr.md#cadre) |
| Construire une station audio | Un ESP32-S3 compatible USB hôte et un micro Micverve | [Vérifier le matériel](https://birdygo.app/atlas/station-audio/?lang=fr#materiel) · [Configurer le son](README.fr.md#station) |

Sur [Windows](https://birdygo.app/atlas/?lang=fr#windows), **Démo hors ligne** fait défiler douze scènes simulées, sans micro ni serveur. Choisis ensuite **Mon Atlas** pour utiliser ton installation. L’installeur ajoute Atlas au menu Démarrer et lance l’application par défaut à la fin de l’installation. Son certificat autosigné peut déclencher un avertissement Windows. La version portable est non signée. [Vérifier l’empreinte SHA-256](https://birdygo.app/atlas/guide/?lang=fr#verification).

## Les fonctions d’Atlas

| Quelques visiteurs | Un jardin animé |
| --- | --- |
| ![Un petit groupe d’oiseaux illustrés](docs/assets/few.png) | ![Une planche avec de nombreux oiseaux du jardin](docs/assets/many.png) |

Ces deux exemples viennent de [Fugleramme](https://github.com/arnegiacomo/fugleramme), le projet d’Arne Giacomo Munthe-Kaas dont BirdyGo Atlas est adapté. [bNjtHub](https://github.com/bNjtHub) maintient cette édition. Le code public reprend Fugleramme jusqu’au commit [cc03d82](https://github.com/arnegiacomo/fugleramme/commit/cc03d82a226db721022f9777ca3ffcd45e644d77). Les commandes et les variables d’environnement gardent leurs noms d’origine.

- **Composition et saisons.** Les oiseaux en vol se placent plutôt en haut de la planche, les oiseaux perchés au milieu et les oiseaux aquatiques en bas. Les décors facultatifs suivent la saison et l’hémisphère. [Guide de composition](docs/birdygo-render.md)
- **Galerie locale.** Conserve la première planche de chaque jour et parcours les 30 derniers jours. Définis `FUGLERAMME_GALLERY=1` avant de lancer le cadre. [Guide de la galerie](docs/birdygo-gallery.md)
- **Atelier 3D bilingue.** Vérifie [les quatre cales et le passage de la nappe](https://birdygo.app/atlas/cadre/?lang=fr#cales) au dos du cadre. Explore les [abris pour micro, les supports et la parabole de 250 mm](birdygo-atlas/README.md).
- **Deux vidéos sans son.** [Le cadre et la station en 3D · 15 s](https://birdygo.app/atlas/atlas-3d.mp4) · [Le montage en photos · 17 s](https://birdygo.app/atlas/atlas.mp4)
- **Écran EE02 de 13,3 pouces.** Si le cadre sous Fugleramme affiche « wrong size » en portrait, consulte le [guide de mise à jour par USB-C](https://birdygo.app/atlas/guide/?lang=fr#ee02) avant d’utiliser le [firmware et son correctif](birdygo-atlas/firmware/ee02/). Pour une carte neuve, commence par la [première installation](https://birdygo.app/atlas/guide/?lang=fr#cadre).

## Dans l’atelier

| [Le cadre à encre électronique](https://birdygo.app/atlas/cadre/?lang=fr) | [La station audio](https://birdygo.app/atlas/station-audio/?lang=fr) |
| --- | --- |
| [![Cadre sur pied](birdygo-atlas/projet/cadre.png)](https://birdygo.app/atlas/cadre/?lang=fr) | [![Station complète avec casquette, micro et bonnette](birdygo-atlas/projet/station-audio.png)](https://birdygo.app/atlas/station-audio/?lang=fr) |
| [Notice](birdygo-atlas/cadres/cadre/) · [Guide du cadre (PDF)](https://birdygo.app/atlas/Guide-cadre-A4.pdf) · [Passe-partout A4](https://birdygo.app/atlas/Passe-partout-A4.pdf) · [Pièces](birdygo-atlas/cadres/cadre/impression/) | [Notice](birdygo-atlas/micros/station-audio/) · [Joint TPU](birdygo-atlas/micros/station-audio/impression/Joint-TPU-X1C.3mf) · [Joint EPDM (PDF)](https://birdygo.app/atlas/station-audio/Joint-EPDM-A4.pdf) · [Firmware](birdygo-atlas/micros/esp32-s3/) |

| Le cadre et la chouette | Le pied et le boîtier | La station assemblée | La pose sous abri |
| --- | --- | --- | --- |
| [![Cadre Atlas affichant une chouette hulotte](birdygo-atlas/projet/photos/cadre-chouette.webp)](birdygo-atlas/projet/photos/cadre-chouette.webp) | [![Pied ajouré et capot de la carte EE02](birdygo-atlas/projet/photos/pied-et-boitier.webp)](birdygo-atlas/projet/photos/pied-et-boitier.webp) | [![Micro et bonnette sous la casquette jaune et bleue](birdygo-atlas/projet/photos/station-audio.webp)](birdygo-atlas/projet/photos/station-audio.webp) | [![Station fixée à un poteau en bois sous une avancée de toit](birdygo-atlas/projet/photos/station-sous-abri.webp)](birdygo-atlas/projet/photos/station-sous-abri.webp) |

### Préparer le matériel

Dans les éditeurs [Cadre](https://birdygo.app/atlas/cadre/?lang=fr#materiel) et [Station audio](https://birdygo.app/atlas/station-audio/?lang=fr#materiel), coche ce que tu as déjà. Les pièces passent du gris translucide à leur couleur et les cases restent enregistrées dans ton navigateur. Pour examiner un détail, retrouve les **Vues 3D** dans **Configuration**.

### Adapter le cadre à son fond

| [Dos du cadre et pied ovale](https://birdygo.app/atlas/cadre/?lang=fr) | [Boîtier USB-C et logo quatre couleurs](https://birdygo.app/atlas/cadre/?lang=fr#materiel) |
| --- | --- |
| ![Pied central ajouré et câble USB-C](birdygo-atlas/projet/cadre-dos.png) | ![Capot bleu marine, quatre poussoirs, interrupteur et guide LED](birdygo-atlas/projet/boitier-ee02.png) |

Dans [Mon cadre](https://birdygo.app/atlas/cadre/?lang=fr#mon-cadre), garde **Standard** si le socle passe sous les fixations. Sinon, choisis **Personnalisé**, mesure le fond et place les rivets ou les crochets. Vérifie les conflits en 3D, puis imprime le [gabarit A4](https://birdygo.app/atlas/cadre/?lang=fr#gabarits) à 100 %. Contrôle le trait de 100 mm avant toute découpe.

Les [quatre cales PETG](birdygo-atlas/cadres/cadre/impression/Cales-PETG/) se posent sans adhésif. Dans [Cales](https://birdygo.app/atlas/cadre/?lang=fr#cales), télécharge le plateau PETG de 0,80 mm. Si le fond laisse du jeu, ajoute une feuille de papier à plat derrière les cales en laissant la nappe libre. Retire la feuille si la fermeture force. Le [socle pour fond de 290 × 390 mm à quatre plots](birdygo-atlas/cadres/cadre/impression/Boitier-EE02/Personnalise-290x390/) comporte une encoche pour le rivet droit à 38 mm du bord droit et 118 mm du bas. Vérifie ces deux mesures avant de l’utiliser.

### Fixer le micro sous la casquette

La pince du micro s’accroche à la languette intégrée à la casquette. Dans [l’éditeur de la station](https://birdygo.app/atlas/station-audio/?lang=fr), choisis **Pince** pour masquer la bonnette ou **Butée** pour voir les dents de profil. Vérifie la pince, la carte et le joint dans [Essais](https://birdygo.app/atlas/station-audio/?lang=fr#gabarits) avant de télécharger les [plateaux de la station](https://birdygo.app/atlas/station-audio/?lang=fr#fichiers).

[![Dents de la pince dans les rainures et butée sous les mâchoires](birdygo-atlas/micros/station-audio/vues/Retenue.png)](https://birdygo.app/atlas/station-audio/?lang=fr#montage)

Essaie le [gabarit de pince](birdygo-atlas/micros/station-audio/impression/Test-pince-X1C.3mf) à 100 % avant d’imprimer la [casquette seule](birdygo-atlas/micros/station-audio/impression/Casquette-X1C.3mf). Les six rainures sont estimées d’après la photo de la pince. Vérifie la tenue au-dessus d’une table, câble détendu et bonnette en place.

Les deux prototypes se construisent séparément. Vérifie les cotes et imprime les pièces d’essai avant de lancer un plateau complet. La station est prévue sous abri. Aucun indice d’étanchéité n’a été validé.

## Essayer sans microphone

Pour la démo locale, utilise Linux ou WSL. L’interface d’administration dépend des permissions de fichiers et du formatage des dates propres à Unix.

Une fois [uv](https://docs.astral.sh/uv/) installé, lance le détecteur simulé dans un terminal.

```sh
git clone https://github.com/bNjtHub/birdygo-atlas.git
cd birdygo-atlas
uv sync --locked
uv run fugleramme-fake-detector
```

Dans un second terminal, depuis le même dossier, lance `uv run fugleramme-dev`. Ouvre [le cadre](http://localhost:8080/) ou [les réglages](http://localhost:8080/admin). Pour arrêter la démo, appuie sur Ctrl+C dans chaque terminal.

## Démarrer avec BirdNET-Go

Depuis la racine du dépôt, télécharge et démarre Atlas avec Docker Compose. Ajoute `--build` pour le construire depuis le code.

```sh
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d
```

Ouvre [Atlas](http://localhost:8185/) et configure une source audio dans [BirdNET-Go](http://localhost:8186/). Cet exemple utilise les noms français et l’heure de Paris. Pour un micro USB sous Linux, consulte le [guide des conteneurs](docs/container.md). Garde les deux services sur un réseau de confiance.

## Pour aller plus loin

- [Guide de démarrage et dépannage](README.fr.md) · [Écrans, téléviseur et macOS](docs/screens.md) · [Installation sur Raspberry Pi](docs/install.md)
- [Fichiers Bambu Studio](birdygo-atlas/impression/) · [Autres montages audio](birdygo-atlas/micros/) · [Galerie locale](docs/birdygo-gallery.md)
- [Serveur](src/fugleramme/) · [Appli Windows](applications/windows/) · [Documentation](docs/index.md) · [Contribuer](CONTRIBUTING.md) · [Sécurité](SECURITY.md)

## Contribuer

[Signale un problème](https://github.com/bNjtHub/birdygo-atlas/issues/new/choose) en précisant ton matériel, ton système et les étapes pour le reproduire. Retire les identifiants et les lieux précis des journaux. Le [guide de contribution](CONTRIBUTING.md) explique comment préparer l’environnement de développement et lancer les tests.

## Crédits et licences

- [BirdyGo](https://birdygo.app/mentions-legales) conserve tous les droits sur son nom, son logo et son identité visuelle.
- Le montage de [WALLY](https://makerworld.com/fr/models/3807186-wally-your-daily-epaper-frame#profileId-4390800) par pixelwave a inspiré le passage de la nappe au dos du cadre Atlas.
- Le code est sous [licence MIT](LICENSE).
- [BirdNET-Go](https://github.com/tphakala/birdnet-go) s’installe dans un conteneur séparé. Le modèle BirdNET du Cornell Lab of Ornithology et de l’université technique de Chemnitz est réservé aux usages non commerciaux sous CC BY-NC-SA 4.0. Les données taxonomiques proviennent d’eBird.org.
- Chaque dossier d’illustrations indique ses sources et ses conditions d’utilisation. Son manifeste renvoie à la planche d’origine de chaque oiseau. Les [illustrations Classic](assets/artwork/classic/ATTRIBUTION.md) et les planches de démonstration sont sous CC BY-SA 4.0.
- Les [polices des légendes](assets/fonts/ATTRIBUTION.md) (`assets/fonts/`) sont sous SIL OFL 1.1.
- Les masses des oiseaux (`assets/bird_sizes.csv`) viennent d’AVONET (Tobias et al. 2022, Ecology Letters, [doi:10.1111/ele.13898](https://doi.org/10.1111/ele.13898)) et, pour les espèces absentes, de BIRDBASE (Şekercioğlu et al. 2025, Scientific Data, [doi:10.1038/s41597-025-05615-3](https://doi.org/10.1038/s41597-025-05615-3)). Ces deux bases sont sous CC BY 4.0. Chaque ligne indique sa source.
- Les synonymes des noms scientifiques de BirdNET (`assets/birdnet_aliases.json`) viennent de la table taxonomique d’[OpenFauna](https://github.com/tphakala/openfauna), sous CC BY-SA 4.0. [Sources](assets/ATTRIBUTION.md)
- Les [noms d’oiseaux](assets/ATTRIBUTION.md#bird-labels) (`assets/bird_labels.txt`) proviennent des listes de BirdNET v2.4, BirdNET+ v3.0 et Perch v2. Les deux dernières sont sous licence Apache 2.0.
- Les [icônes du kiosque](assets/ATTRIBUTION.md#kiosk-icons) (`src/fugleramme/web/static/`) sont extraites d’une planche de von Wright sous CC BY-SA 4.0.
- La recherche documentaire (`docs/assets/fuse.min.js`) utilise [Fuse.js](https://www.fusejs.io/) de Kiro Risk sous licence Apache 2.0.

[Données et polices](assets/ATTRIBUTION.md) · [Icônes de l’application](applications/windows/icons/)
