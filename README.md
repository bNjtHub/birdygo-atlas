# BirdyGo Atlas

BirdyGo Atlas est la galerie naturaliste de BirdyGo. Elle illustre les oiseaux identifiés par BirdNET-Go à partir des chants captés dans le jardin. Chaque oiseau détecté est affiché avec une vraie illustration ancienne, sur un écran ou un cadre e-ink.

<p align="center">
  <a href="birdygo-atlas/medias/BirdyGo-Atlas-teaser-silencieux.mp4"><img src="birdygo-atlas/medias/BirdyGo-Atlas-teaser-apercu.gif" width="270" alt="La caméra dévoile la casquette BirdyGo Atlas, son logo en façade puis le micro qui vient se clipser."></a>
  <br>
  <a href="birdygo-atlas/medias/BirdyGo-Atlas-teaser-silencieux.mp4">Voir le teaser en pleine résolution · 9,6 s</a>
</p>

[Installer Atlas](#démarrage-rapide-avec-docker) · [Fabriquer le cadre et la station audio](#atelier-et-matériel) · [Consulter les guides](docs/index.md)

## Démarrage rapide avec Docker

L’exemple [compose.yaml](birdygo-atlas/deploiement/compose.yaml) lance Atlas et BirdNET-Go. Atlas écoute sur le port 8185 et le détecteur sur le port 8186.

L’image est privée : `ghcr.io/bnjthub/birdygo-atlas`. Il faut d’abord se connecter.

```sh
docker login ghcr.io
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d
```

Pour construire l’image en local à la place :

```sh
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d --build
```

## Personnaliser le cadre

- [Fond d’écran Windows](docs/screens.md#on-windows-10-and-11) pour afficher le collage et régler la fréquence depuis l’icône près de l’horloge.
- [Composition naturelle et saisons](docs/birdygo-render.md) pour adapter le décor et la disposition des oiseaux.
- [Galerie locale](docs/birdygo-gallery.md) pour conserver les compositions des jours précédents. Avec Docker, ajouter `FUGLERAMME_GALLERY=1` au fichier `birdygo-atlas/deploiement/.env` puis relancer Compose.
- [Mises à jour du Raspberry Pi](docs/birdygo-updates.md) pour utiliser les versions privées de BirdyGo Atlas.

## Choisir une version Docker

Sans réglage, Compose suit `latest`. Pour conserver une version précise, choisir une [version publiée](https://github.com/bNjtHub/birdygo-atlas/releases) et inscrire son numéro sans le `v` dans `birdygo-atlas/deploiement/.env`, par exemple `ATLAS_VERSION=1.2.3`. Depuis la racine du dépôt, exécuter les commandes suivantes pour une installation existante.

```sh
cd birdygo-atlas/deploiement
docker compose pull birdygo-atlas
docker compose up -d --no-deps --no-build birdygo-atlas
```

Pour revenir en arrière, remettre le numéro précédent dans ce fichier et relancer les deux commandes Docker. Les volumes restent en place et BirdNET-Go continue de tourner. Sauvegarder les données avant toute mise à jour qui modifie leur format.

### Publier une version

Le numéro doit être identique dans `pyproject.toml` et `src/fugleramme/__init__.py`. Régénérer `uv.lock` avec `uv lock` après un changement de version. Une fois le code vérifié sur `main`, pousser le tag correspondant, par exemple `v1.2.3`. Le workflow `image` lance les tests, publie l’image AMD64 et ARM64 avec les étiquettes de version, de commit et `latest`, puis crée la version GitHub pour le Pi. Un lancement manuel sur une branche publie uniquement l’étiquette de commit `sha-…`.

## Atelier et matériel

| Projet | Accès direct |
|---|---|
| [Cadre Apollon, dalle EE02 de 13,3 pouces](birdygo-atlas/cadres/apollon/) | [Guide A4](birdygo-atlas/cadres/apollon/Guide-Apollon-A4.pdf) · [STL et 3MF](birdygo-atlas/cadres/apollon/impression/) · [Montage 3D](birdygo-atlas/cadres/apollon/vues/Montage.html) |
| [Station Micverse Pluie](birdygo-atlas/micros/micverse-pluie/) | [Projet Bambu Studio en quatre couleurs](birdygo-atlas/micros/micverse-pluie/impression/AMS-4/BirdyGo-Atlas-AMS.3mf) · [Montage et câbles](birdygo-atlas/micros/micverse-pluie/vues/Montage-cables.html) |
| [Capture audio ESP32-S3](birdygo-atlas/micros/esp32-s3/) | [Code embarqué](birdygo-atlas/micros/esp32-s3/src/) · [Test Wi-Fi de 15 secondes](birdygo-atlas/micros/esp32-s3/capture_wifi.py) · [Mesures à 50 Hz](birdygo-atlas/micros/esp32-s3/Journal.md) |

Le [catalogue de l’atelier](birdygo-atlas/) regroupe aussi le premier boîtier Micverse, le Compact V2, l’abri AGPTEK et la parabole de 250 mm.

## Basé sur Fugleramme

BirdyGo Atlas est un fork de [Fugleramme](https://github.com/arnegiacomo/fugleramme) d’Arne Giacomo, adapté par [bNjtHub](https://github.com/bNjtHub). Le code vient de ce projet.

Pour le matériel, la configuration et le détail du fonctionnement, voir la [documentation en ligne](https://fugleramme.arnegiacomo.dev) ou le dossier [docs/](docs/index.md) de ce dépôt. Ces textes sont en anglais.

Les variables d’environnement gardent leur préfixe `FUGLERAMME_`.

## Mettre à jour depuis Fugleramme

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

## License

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
