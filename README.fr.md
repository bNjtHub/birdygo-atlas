# BirdyGo Atlas

BirdyGo Atlas est la galerie naturaliste de BirdyGo. Elle illustre les oiseaux identifiés par BirdNET-Go à partir des chants captés dans le jardin. Chaque oiseau détecté est affiché avec une vraie illustration ancienne, sur un écran ou un cadre e-ink.

<p align="center">
  <a href="birdygo-atlas/outputs/BirdyGo-Atlas-teaser-silencieux.mp4"><img src="birdygo-atlas/outputs/BirdyGo-Atlas-teaser-apercu.gif" width="270" alt="La caméra dévoile la casquette BirdyGo Atlas, son logo en façade puis le micro qui vient se clipser."></a>
  <br>
  <a href="birdygo-atlas/outputs/BirdyGo-Atlas-teaser-silencieux.mp4">Voir le teaser en pleine résolution · 9,6 s</a>
</p>

## Essayer sans Raspberry Pi

Utilisez Linux ou WSL pour cette démonstration. L’administration utilise les permissions et le formatage des dates sous Unix.

Installez [uv](https://docs.astral.sh/uv/), puis lancez le simulateur dans un premier terminal à la racine du dépôt.

```sh
uv sync --locked
uv run fugleramme-fake-detector
```

Dans un second terminal, exécutez `uv run fugleramme-dev` et ouvrez [le cadre](http://localhost:8080/). Les oiseaux affichés proviennent de détections simulées.

## Démarrage rapide avec Docker

Depuis la racine du dépôt, construisez Atlas et démarrez les deux services.

```sh
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d --build
```

Ouvrez [Atlas](http://localhost:8185/) et configurez la source audio dans [BirdNET-Go](http://localhost:8186/). Cet exemple ne transmet pas le micro USB de l’hôte. Pour un micro sous Linux, voir le [guide Docker](docs/container.md).

## Personnaliser le cadre

- [Composition naturelle et saisons](docs/birdygo-render.md) pour adapter le décor et la disposition des oiseaux.
- [Galerie locale](docs/birdygo-gallery.md) pour conserver les compositions des jours précédents. Avec Docker, ajouter `FUGLERAMME_GALLERY=1` au fichier `birdygo-atlas/deploiement/.env` puis relancer Compose.

## Atelier

Le dossier [birdygo-atlas](birdygo-atlas/README.md) contient la casquette imprimable, les logos, les aperçus 3D, les teasers et l’installation du micro.

## Basé sur Fugleramme

BirdyGo Atlas est un fork de [Fugleramme](https://github.com/arnegiacomo/fugleramme) d’Arne Giacomo, adapté par [bNjtHub](https://github.com/bNjtHub). Le code vient de ce projet.

Pour le matériel, la configuration et le détail du fonctionnement, voir la [documentation en ligne](https://fugleramme.arnegiacomo.dev) ou le dossier [docs/](docs/index.md) de ce dépôt. Ces textes sont en anglais.

Les variables d’environnement gardent leur préfixe `FUGLERAMME_`.

[Licences et crédits](README.md#license)
