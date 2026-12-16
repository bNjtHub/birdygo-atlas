<h1 align="center">
  <img src="src/fugleramme/web/static/birdygo-atlas.svg" width="285" alt="BirdyGo Atlas">
</h1>

<p align="center"><strong>Les oiseaux de votre jardin, illustrés au fil de leurs chants.</strong></p>

<p align="center">
  <a href="#installer-atlas">Installer Atlas</a> ·
  <a href="#application-windows">Application Windows</a> ·
  <a href="#choisir-son-écran">Écrans</a> ·
  <a href="#fabriquer-le-cadre-et-le-micro">Atelier 3D</a> ·
  <a href="docs/index.md">Documentation</a>
</p>

<p align="center">
  <a href="docs/install.md"><img src="docs/assets/hero.jpg" width="38%" alt="Cadre à encre électronique posé devant une fenêtre, avec les oiseaux du jardin"></a>
  <a href="docs/assets/many.png"><img src="docs/assets/many.png" width="59.8%" alt="Planche naturaliste composée à partir de nombreuses espèces détectées"></a>
</p>

Un merle chante, puis une mésange lui répond. [BirdNET-Go](https://github.com/tphakala/birdnet-go) reconnaît leurs chants. **BirdyGo Atlas** rassemble les espèces entendues dans une même planche, à partir d’illustrations naturalistes anciennes. La composition évolue avec les visites et s’adapte à la forme de votre écran.

## Application Windows

**[Télécharger BirdyGo Atlas 0.4.6 pour Windows x64 (.exe)](https://github.com/bNjtHub/birdygo-atlas/releases/download/windows-0.4.6/birdygo-atlas.exe)** · [Notes de version et empreinte SHA-256](https://github.com/bNjtHub/birdygo-atlas/releases/tag/windows-0.4.6)

**Les oiseaux de votre Atlas sur le bureau du PC.** L’application [BirdyGo Atlas pour Windows 10 et 11](examples/windows/) récupère la composition de votre serveur à l’adresse `/collage.png`. Un fondu accompagne les changements. Si le serveur est indisponible, la dernière image reste affichée.

1. Placez `atlas.txt` à côté de `birdygo-atlas.exe`. Inscrivez-y l’adresse que vous utilisez pour ouvrir Atlas dans votre navigateur, par exemple `http://atlas.local:8185`.
2. Lancez l’application. Cliquez sur l’oiseau près de l’horloge pour actualiser l’image ou choisir la fréquence de mise à jour.

[Installation et démarrage automatique](examples/windows/README.md) · [Code du client](examples/windows/src/main.rs) · [Réglages et animations](docs/screens.md#on-windows-10-and-11)

## Choisir son écran

<p align="center">
  <a href="docs/screens.md#as-a-desktop-wallpaper-andor-screensaver-macos"><img src="docs/assets/macos-desktop.jpg" width="39.8%" alt="Une composition Atlas en fond d’écran sur Mac"></a>
  <a href="docs/screens.md#on-a-samsung-frame-tv"><img src="docs/assets/samsung-frame-room.jpg" width="58%" alt="Une planche d’oiseaux sur un téléviseur mural Samsung The Frame"></a>
</p>

| Support | Affichage | Guide |
| --- | --- | --- |
| **macOS** | Fond d’écran et écran de veille Photos avec les cinq dernières compositions | [Configurer le Mac](docs/screens.md#as-a-desktop-wallpaper-andor-screensaver-macos) · [Voir la vidéo](docs/assets/macos-screen-saver.mp4) |
| **Tablette, téléphone ou ordinateur** | Galerie dans le navigateur, sur le réseau local | [Ouvrir la page](docs/screens.md#from-another-device) |
| **Téléviseur** | Affichage mural sur Samsung The Frame ou en HDMI avec un Pi | [The Frame](docs/screens.md#on-a-samsung-frame-tv) · [HDMI](docs/screens.md#on-hdmi-raspberry-pi-os-desktop) |
| **Papier électronique** | Cadre piloté par Raspberry Pi ou écran externe compatible | [Installer sur Pi](docs/install.md) · [Écrans externes](docs/screens.md#on-an-external-e-ink-panel) |

<details>
<summary><strong>Configurer l’écran de veille sur Mac</strong></summary>

Dans les réglages d’Atlas, dissociez le format web de celui du cadre et choisissez la résolution de votre écran. Depuis la racine du dépôt, lancez le [script macOS](examples/wallpaper-macos.sh) avec l’adresse de votre serveur Atlas.

```sh
sh examples/wallpaper-macos.sh http://atlas.local:8185
```

Le script actualise le fond d’écran toutes les 15 minutes. Dans **Réglages Système → Économiseur d’écran**, choisissez **Photos**, puis sélectionnez le dossier `~/Pictures/Fugleramme` dans les options. Les cinq dernières images défilent pendant la veille.

[Voir les réglages en image](docs/assets/macos-screen-saver.jpg)

</details>

## Installer Atlas

**Vous avez déjà BirdNET-Go ?** [Connecter Atlas à votre détecteur](docs/container.md). Pour découvrir les illustrations sans micro, vous pouvez aussi utiliser [une station publique BirdWeather](docs/operations.md#using-birdweather-instead-of-birdnet-go).

### Démarrage rapide avec Docker

Le [fichier Compose](birdygo-atlas/deploiement/compose.yaml) démarre Atlas et BirdNET-Go ensemble. Depuis la racine du dépôt, construisez l’image Atlas localement.

```sh
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d --build
```

1. Ouvrez [BirdNET-Go sur le port 8186](http://localhost:8186) pour configurer la source audio.
2. Ouvrez [Atlas sur le port 8185](http://localhost:8185) pour voir la composition. Depuis un autre appareil, remplacez `localhost` par l’adresse du serveur.

Pour un panneau directement raccordé au Raspberry Pi en SPI, suivez le [guide d’installation sur Pi](docs/install.md). Le conteneur sert la version web.

<details>
<summary>Utiliser l’image privée ou choisir une version Docker</summary>

Avec un accès à `ghcr.io/bnjthub/birdygo-atlas`, téléchargez l’image préconstruite.

```sh
docker login ghcr.io
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d
```

Sans réglage, Compose suit `latest`. Pour conserver une version précise, choisir une [version serveur](https://github.com/bNjtHub/birdygo-atlas/releases) dont le tag commence par `v` et inscrire son numéro sans le `v` dans `birdygo-atlas/deploiement/.env`, par exemple `ATLAS_VERSION=1.2.3`. Depuis la racine du dépôt, exécuter les commandes suivantes pour une installation existante.

```sh
cd birdygo-atlas/deploiement
docker compose pull birdygo-atlas
docker compose up -d --no-deps --no-build birdygo-atlas
```

Pour revenir en arrière, remettre le numéro précédent dans ce fichier et relancer les deux commandes Docker. Les volumes restent en place et BirdNET-Go continue de tourner. Sauvegarder les données avant toute mise à jour qui modifie leur format.

</details>

## Composer sa galerie

[![Planche annotée avec les noms des espèces à côté de chaque illustration](docs/assets/names-beside.jpg)](docs/birdygo-render.md)

- **Disposition naturelle.** Dans **Admin → Affichage → Disposition**, choisissez **Naturelle** pour placer de préférence les oiseaux en vol en haut de la planche et les oiseaux au sol en bas. [Découvrir les décors saisonniers](docs/birdygo-render.md)
- **Une planche par jour.** La galerie locale conserve la première composition illustrée de chaque journée. Elle devient consultable le lendemain. [Activer la galerie](docs/birdygo-gallery.md)

## Fabriquer le cadre et le micro

<table>
  <tr>
    <td width="50%" align="center"><a href="birdygo-atlas/cadres/apollon/"><img src="birdygo-atlas/cadres/apollon/vues/Face.png" width="37%" alt="Simulation du cadre Apollon en portrait avec un rougegorge"></a></td>
    <td width="50%" align="center"><a href="birdygo-atlas/micros/micverse-pluie/"><img src="birdygo-atlas/micros/micverse-pluie/vues/Atlas-AMS-4.png" width="61%" alt="Boîtier blanc et marine avec son micro sous la casquette"></a></td>
  </tr>
  <tr>
    <td valign="top"><strong>Cadre Apollon</strong><br>Un cadre Nielsen de 30 × 40 cm pour une dalle Seeed EE02 de 13,3 pouces.<br><br><a href="birdygo-atlas/cadres/apollon/Guide-Apollon-A4.pdf">Gabarit A4</a> · <a href="birdygo-atlas/cadres/apollon/impression/">STL et 3MF</a> · <a href="birdygo-atlas/cadres/apollon/vues/Montage.html">Montage 3D</a></td>
    <td valign="top"><strong>Micverse Pluie</strong><br>Un boîtier à imprimer pour le micro USB et l’ESP32-S3. À installer sous abri, sans indice IP validé.<br><br><a href="birdygo-atlas/micros/micverse-pluie/impression/AMS-4/BirdyGo-Atlas-AMS.3mf">Projet AMS</a> · <a href="birdygo-atlas/micros/micverse-pluie/Montage.txt">Notice</a> · <a href="birdygo-atlas/micros/micverse-pluie/vues/Montage-cables.html">Câblage 3D</a></td>
  </tr>
</table>

Le [firmware ESP32-S3](birdygo-atlas/micros/esp32-s3/) sert au diagnostic. Il enregistre **15 secondes sur demande** puis transfère la prise par Wi-Fi ou par port série. [Code embarqué](birdygo-atlas/micros/esp32-s3/src/) · [Capture Wi-Fi](birdygo-atlas/micros/esp32-s3/capture_wifi.py) · [Mesures à 50 Hz](birdygo-atlas/micros/esp32-s3/Journal.md)

[Explorer tout l’atelier](birdygo-atlas/) · [Film du cadre Apollon](birdygo-atlas/cadres/apollon/vues/BirdyGo-Atlas-9x16.mp4) · [Film de l’abri AGPTEK](birdygo-atlas/medias/BirdyGo-Atlas-teaser-silencieux.mp4)

## Origine et maintenance

BirdyGo Atlas est une adaptation de [Fugleramme](https://github.com/arnegiacomo/fugleramme) d’Arne Giacomo par [bNjtHub](https://github.com/bNjtHub). Les variables d’environnement gardent le préfixe `FUGLERAMME_`.

[Manuel local](docs/index.md) · [Documentation de Fugleramme](https://fugleramme.arnegiacomo.dev) · [Mises à jour du Pi](docs/birdygo-updates.md) · [Contribuer](CONTRIBUTING.md)

<details>
<summary>Publier une version</summary>

Le numéro doit être identique dans `pyproject.toml` et `src/fugleramme/__init__.py`. Régénérer `uv.lock` avec `uv lock` après un changement de version. Une fois le code vérifié sur `main`, pousser le tag correspondant, par exemple `v1.2.3`. Le workflow `image` lance les tests, publie l’image AMD64 et ARM64 avec les étiquettes de version, de commit et `latest`, puis crée la version GitHub pour le Pi. Un lancement manuel sur une branche publie uniquement l’étiquette de commit `sha-…`.

</details>

<details>
<summary>Mettre à jour depuis Fugleramme</summary>

Le [workflow Fugleramme](https://github.com/bNjtHub/birdygo-atlas/actions/workflows/upstream.yml) vérifie la source chaque lundi à 05 h 23 UTC ou sur demande depuis `main`. En présence de nouveautés, il prépare une branche `sync/fugleramme-…` et vérifie les différences. Pour les illustrations et la documentation seules, il lance aussi la suite de tests. Si le code ou la configuration change, examiner la branche avant d’ouvrir la pull request qui lancera les tests dans le dépôt privé.

Le résumé du workflow fournit le lien de comparaison. Choisir **Create a merge commit** pour garder l’historique commun. Une fusion par squash ferait réapparaître les mêmes changements au contrôle suivant.

En cas de conflit ou de modification des workflows, la synchronisation s’arrête avant publication. Pour examiner la fusion localement, ajouter d’abord le dépôt source s’il manque dans `git remote -v`.

```sh
git remote add upstream https://github.com/arnegiacomo/fugleramme.git
```

Depuis une copie à jour de `main`, créer une branche de travail.

```sh
git fetch upstream
git switch -c integration-fugleramme
git merge upstream/main
```

Résoudre les conflits éventuels, puis relancer les tests.

</details>

## Licences et crédits

- Code: MIT - see [`LICENSE`](LICENSE).
- Detection ([BirdNET-Go](https://github.com/tphakala/birdnet-go), installed
  separately as a container): CC BY-NC-SA 4.0, non-commercial only. BirdNET model
  by the Cornell Lab of Ornithology and Chemnitz University of Technology,
  taxonomy data powered by eBird.org.
- Bird images: each style folder carries its own terms and sources, and its
  manifest links the plate every file was cut from. `classic` is
  CC BY-SA 4.0 - see
  [`assets/artwork/classic/ATTRIBUTION.md`](assets/artwork/classic/ATTRIBUTION.md).
- Label fonts (`assets/fonts/`): SIL OFL 1.1 - see
  [`assets/fonts/ATTRIBUTION.md`](assets/fonts/ATTRIBUTION.md).
- Bird sizes (`assets/bird_sizes.csv`): body mass from AVONET (Tobias et al.
  2022, Ecology Letters, [doi:10.1111/ele.13898](https://doi.org/10.1111/ele.13898)),
  and from BIRDBASE (Şekercioğlu et al. 2025, Scientific Data,
  [doi:10.1038/s41597-025-05615-3](https://doi.org/10.1038/s41597-025-05615-3))
  for the species AVONET has no row for. Both CC BY 4.0; each row names its source.
- BirdNET scientific-name aliases (`assets/birdnet_aliases.json`):
  [OpenFauna](https://github.com/tphakala/openfauna)'s compiled taxonomic alias
  map, CC BY-SA 4.0 - see [`assets/ATTRIBUTION.md`](assets/ATTRIBUTION.md).
- Bird labels (`assets/bird_labels.txt`): the birds among the labels of
  BirdNET v2.4, BirdNET+ v3.0 and Perch v2, the newer two Apache 2.0 - see
  [`assets/ATTRIBUTION.md`](assets/ATTRIBUTION.md#bird-labels).
- Kiosk icons (`src/fugleramme/web/static/`): cut from a von Wright plate,
  CC BY-SA 4.0 - see [`assets/ATTRIBUTION.md`](assets/ATTRIBUTION.md#kiosk-icons).
- Docs search (`docs/assets/fuse.min.js`): [Fuse.js](https://www.fusejs.io/) by
  Kiro Risk, Apache 2.0.
