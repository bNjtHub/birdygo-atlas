# BirdyGo Atlas

BirdyGo Atlas est la galerie naturaliste de BirdyGo. Elle illustre les oiseaux identifiés par BirdNET-Go à partir des chants captés dans le jardin. Chaque oiseau détecté est affiché avec une vraie illustration ancienne, sur un écran ou un cadre e-ink.

<p align="center">
  <a href="birdygo-atlas/outputs/BirdyGo-Atlas-teaser-silencieux.mp4"><img src="birdygo-atlas/outputs/BirdyGo-Atlas-teaser-apercu.gif" width="270" alt="La caméra dévoile la casquette BirdyGo Atlas, son logo en façade puis le micro qui vient se clipser."></a>
  <br>
  <a href="birdygo-atlas/outputs/BirdyGo-Atlas-teaser-silencieux.mp4">Voir le teaser en pleine résolution · 9,6 s</a>
</p>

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

## Atelier

Le dossier [birdygo-atlas](birdygo-atlas/README.md) contient la casquette imprimable, les logos, les aperçus 3D, les teasers et l’installation du micro.

## Basé sur Fugleramme

BirdyGo Atlas est un fork de [Fugleramme](https://github.com/arnegiacomo/fugleramme) d’Arne Giacomo, adapté par [bNjtHub](https://github.com/bNjtHub). Le code vient de ce projet.

Pour le matériel, la configuration et le détail du fonctionnement, voir la [documentation en ligne](https://fugleramme.arnegiacomo.dev) ou le dossier [docs/](docs/index.md) de ce dépôt. Ces textes sont en anglais.

Les variables d’environnement gardent leur préfixe `FUGLERAMME_`.

## Mettre à jour depuis Fugleramme

Le dépôt amont est déclaré comme remote `upstream`. Pour récupérer ses changements :

```sh
git fetch upstream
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
