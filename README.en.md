<h1 align="center">
  <img src="src/fugleramme/web/static/birdygo-atlas.svg" width="270" alt="BirdyGo Atlas">
</h1>
<p align="center">
  <a href="README.md"><img src="docs/assets/flag-fr.svg" width="18" height="12" alt=""> Français</a> ·
  <strong><img src="docs/assets/flag-gb.svg" width="18" height="12" alt=""> English</strong>
</p>
<p align="center"><strong>From song to illustration.</strong></p>

<p align="center">
  <a href="https://birdygo.app/atlas/">Explore the project</a> ·
  <a href="README.fr.md">Guide en français</a> ·
  <a href="birdygo-atlas/README.md">Hardware and print files</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

BirdyGo Atlas turns the birds heard in your garden into an illustrated field guide that changes throughout the day. [BirdNET-Go](https://github.com/tphakala/birdnet-go) identifies calls. Atlas matches each species to a historical illustration and arranges the birds on a single page for a browser, a TV or a Raspberry Pi with an Inky Impression display.

| A few visitors | A busy garden |
| --- | --- |
| ![A small group of illustrated birds](docs/assets/few.png) | ![A collage of many garden birds](docs/assets/many.png) |

These examples come from [Fugleramme](https://github.com/arnegiacomo/fugleramme), the project by Arne Giacomo that Atlas builds on. [bNjtHub](https://github.com/bNjtHub) maintains this edition. The public source snapshot includes Fugleramme through [69cefd5](https://github.com/arnegiacomo/fugleramme/commit/69cefd5b457136771545f75d56337d3e0a589591). Commands and environment variables keep their original names.

## Try the wallpaper or build the hardware

- [Windows 10 and 11 x64 downloads](https://birdygo.app/atlas/#windows) include an unsigned portable EXE and a test MSI with a self-signed certificate. Windows may show a warning. [Check the files](applications/windows/) before opening them. Start with twelve offline bird scenes or connect your own server.
- [Frame workshop](https://birdygo.app/atlas/cadre/) and [audio station workshop](https://birdygo.app/atlas/station-audio/) with checklists, 3D views, templates and print files. [Assembly notes](birdygo-atlas/README.md) are in French.

## What Atlas adds

- **Natural layout and seasons.** Flying birds tend to the top of the page, perched birds to the middle and waterbirds to the bottom. Optional decorations follow the local season and hemisphere. [Layout guide in French](docs/birdygo-render.md)
- **Local gallery.** Save the first illustrated page of each day and browse the previous 30 days. Set `FUGLERAMME_GALLERY=1` before starting the frame. [Gallery guide in French](docs/birdygo-gallery.md)
- **French interface and printable hardware.** Explore the [microphone shelters, mounts and 250 mm reflector](birdygo-atlas/README.md) or [watch the silent assembly preview](birdygo-atlas/outputs/BirdyGo-Atlas-teaser-silencieux.mp4).

## Try it without a microphone

Use Linux or WSL for the local demo. The admin interface depends on Unix file permissions and date formatting.

With [uv](https://docs.astral.sh/uv/) installed, run the simulated detector in one terminal.

```sh
git clone https://github.com/bNjtHub/birdygo-atlas.git
cd birdygo-atlas
uv sync --locked
uv run fugleramme-fake-detector
```

In a second terminal in the same directory, run `uv run fugleramme-dev`. Open [the frame](http://localhost:8080/) or [the settings](http://localhost:8080/admin). Stop both processes with Ctrl+C.

## Run with BirdNET-Go

Build from source with Docker Compose in the repository root.

```sh
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d --build
```

Open [Atlas](http://localhost:8185/) and set up an audio source in [BirdNET-Go](http://localhost:8186/). This example uses French labels and Paris time. For a USB microphone on Linux, use the [container guide](docs/container.md). Keep both services on a trusted network.

## Contribute

[Report an issue](https://github.com/bNjtHub/birdygo-atlas/issues/new/choose) with your hardware, operating system and steps to reproduce it. Please remove credentials and precise locations from logs. See [Contributing](CONTRIBUTING.md) for the development setup and tests.

## License

- BirdyGo name, logo and brand visuals: all rights reserved by [BirdyGo](https://birdygo.app/mentions-legales).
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
