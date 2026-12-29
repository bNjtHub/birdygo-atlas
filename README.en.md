<h1 align="center">
  <img src="src/fugleramme/web/static/birdygo-atlas.svg" width="270" alt="BirdyGo Atlas">
</h1>
<p align="center">
  <a href="README.md"><img src="docs/assets/flag-fr.svg" width="18" height="12" alt=""> Français</a> ·
  <strong><img src="docs/assets/flag-gb.svg" width="18" height="12" alt=""> English</strong>
</p>
<p align="center"><strong>From song to illustration.</strong></p>
<p align="center">
  <a href="https://birdygo.app/atlas/?lang=en">Explore the project</a> ·
  <a href="GUIDE.en.md">Step-by-step guide</a> ·
  <a href="birdygo-atlas/">3D workshop</a>
</p>

A blackbird sings and a tit answers. [BirdNET-Go](https://github.com/tphakala/birdnet-go) identifies their calls. BirdyGo Atlas brings the birds heard in your garden together on an illustrated page that changes throughout the day. Each species appears as a historical illustration. View the page in a browser, on a TV or on a Raspberry Pi with an Inky Impression display.

[![An illustrated page featuring a tit, a robin and a nuthatch](applications/windows/demo/1.png)](https://birdygo.app/atlas/?lang=en)

## Where to start

| Your project | What you need | First step |
| --- | --- | --- |
| Try Atlas on a PC | Windows 10 or 11 x64 | [Portable 0.6.0 (.exe)](https://birdygo.app/atlas/windows/birdygo-atlas.exe) · [Installer (.msi)](https://birdygo.app/atlas/windows/BirdyGo-Atlas-0.6.0-x64.msi) · [Windows guide](GUIDE.en.md#try-atlas-on-windows) |
| Display your garden birds | A computer running Docker and an audio source for BirdNET-Go | [Install Atlas](GUIDE.en.md#docker-quick-start) |
| Build a frame | [13.3-inch Seeed kit with EE02 board](https://www.seeedstudio.com/XIAO-ePaper-DIY-Kit-EE02-for-13-3-Spectratm-6-E-Ink.html?sensecap_affiliate=wDRQgtG&referring_service=link) (affiliate link) and a 30 × 40 cm frame | [Check the parts](https://birdygo.app/atlas/cadre/?lang=en#materiel) · [Assemble the frame](GUIDE.en.md#frame) |
| Build an audio station | An ESP32-S3 with USB host support and a Micverve microphone | [Check the parts](https://birdygo.app/atlas/station-audio/?lang=en#materiel) · [Set up audio](GUIDE.en.md#audio-station) |

On [Windows](https://birdygo.app/atlas/?lang=en#windows), **Démo hors ligne** cycles through twelve simulated scenes without a microphone or server. Choose **Mon Atlas** to connect to your own installation. The installer adds Atlas to the Start menu and opens the app by default when setup finishes. Its self-signed certificate may trigger a Windows warning. The portable EXE is unsigned. [Verify the SHA-256 checksum](https://birdygo.app/atlas/guide/?lang=en#verification).

## What Atlas adds

| A few visitors | A busy garden |
| --- | --- |
| ![A small group of illustrated birds](docs/assets/few.png) | ![A collage of many garden birds](docs/assets/many.png) |

These two examples come from [Fugleramme](https://github.com/arnegiacomo/fugleramme), the project by Arne Giacomo Munthe-Kaas that Atlas builds on. [bNjtHub](https://github.com/bNjtHub) maintains this edition. The public source snapshot includes Fugleramme through [cc03d82](https://github.com/arnegiacomo/fugleramme/commit/cc03d82a226db721022f9777ca3ffcd45e644d77). Commands and environment variables keep their original names.

- **Natural layout and seasons.** Flying birds tend to the top of the page, perched birds to the middle and waterbirds to the bottom. Optional decorations follow the local season and hemisphere. [Layout guide in French](docs/birdygo-render.md)
- **Local gallery.** Save the first illustrated page of each day and browse the previous 30 days. Set `FUGLERAMME_GALLERY=1` before starting the frame. [Gallery guide in French](docs/birdygo-gallery.md)
- **Bilingual 3D workshop.** Check [the four spacers and ribbon cable clearance](https://birdygo.app/atlas/cadre/?lang=en#cales) on the back of the frame. Explore the [microphone shelters, mounts and 250 mm reflector](birdygo-atlas/README.md).
- **Two silent videos.** [Frame and audio station in 3D · 15 s](https://birdygo.app/atlas/atlas-3d.mp4) · [Build photos · 17 s](https://birdygo.app/atlas/atlas.mp4)
- **13.3-inch EE02 display.** If your frame runs Fugleramme and shows “wrong size” in portrait mode, read the [USB-C update guide](https://birdygo.app/atlas/guide/?lang=en#ee02) before using the [firmware and patch](birdygo-atlas/firmware/ee02/). For a new board, start with [initial setup](https://birdygo.app/atlas/guide/?lang=en#cadre).

## In the workshop

| [E-ink frame](https://birdygo.app/atlas/cadre/?lang=en) | [Audio station](https://birdygo.app/atlas/station-audio/?lang=en) |
| --- | --- |
| [![Frame on its stand](birdygo-atlas/projet/cadre.png)](https://birdygo.app/atlas/cadre/?lang=en) | [![Complete station with visor, microphone and windscreen](birdygo-atlas/projet/station-audio.png)](https://birdygo.app/atlas/station-audio/?lang=en) |
| [Instructions](birdygo-atlas/cadres/cadre/) · [Frame guide (PDF)](https://birdygo.app/atlas/print-en/Frame-guide-A4.pdf) · [A4 window mount template](https://birdygo.app/atlas/print-en/Window-mount-A4.pdf) · [Parts](birdygo-atlas/cadres/cadre/impression/) | [Instructions](birdygo-atlas/micros/station-audio/) · [TPU gasket](birdygo-atlas/micros/station-audio/impression/Joint-TPU-X1C.3mf) · [EPDM gasket (PDF)](https://birdygo.app/atlas/print-en/EPDM-gasket-A4.pdf) · [Firmware](birdygo-atlas/micros/esp32-s3/) |

| The frame and the owl | Stand and enclosure | Assembled station | Sheltered installation |
| --- | --- | --- | --- |
| [![Atlas frame displaying a tawny owl](birdygo-atlas/projet/photos/cadre-chouette.webp)](birdygo-atlas/projet/photos/cadre-chouette.webp) | [![Openwork stand and EE02 board cover](birdygo-atlas/projet/photos/pied-et-boitier.webp)](birdygo-atlas/projet/photos/pied-et-boitier.webp) | [![Microphone and windscreen under the blue and yellow visor](birdygo-atlas/projet/photos/station-audio.webp)](birdygo-atlas/projet/photos/station-audio.webp) | [![Station mounted on a wooden post under the eaves](birdygo-atlas/projet/photos/station-sous-abri.webp)](birdygo-atlas/projet/photos/station-sous-abri.webp) |

### Gather your parts

In the [frame](https://birdygo.app/atlas/cadre/?lang=en#materiel) and [audio station](https://birdygo.app/atlas/station-audio/?lang=en#materiel) editors, check off the parts you already have. Each part changes from translucent grey to its actual colour. Your browser saves the checklist. To inspect a detail, open **3D views** under **Setup**.

### Fit the enclosure to the frame backing

| [Back of the frame and oval stand](https://birdygo.app/atlas/cadre/?lang=en) | [USB-C enclosure with a four-colour logo](https://birdygo.app/atlas/cadre/?lang=en#materiel) |
| --- | --- |
| ![Central stand with oval cutouts and USB-C cable](birdygo-atlas/projet/cadre-dos.png) | ![Navy cover, four push buttons, switch and LED light pipe](birdygo-atlas/projet/boitier-ee02.png) |

In [My frame](https://birdygo.app/atlas/cadre/?lang=en#mon-cadre), keep **Standard** if the base clears the fasteners. Otherwise, choose **Custom**, measure the backing board and mark the rivets or hooks. Check for collisions in 3D, then print the [A4 template](https://birdygo.app/atlas/cadre/?lang=en#gabarits) at 100% scale. Check the 100 mm line before cutting.

The [four PETG spacers](birdygo-atlas/cadres/cadre/impression/Cales-PETG/) fit without adhesive. Under [Spacers](https://birdygo.app/atlas/cadre/?lang=en#cales), download the print plate for the 0.80 mm spacers. If the backing leaves a gap, lay a sheet of paper flat behind the spacers, keeping the ribbon cable clear. Remove the paper if the frame resists closing. The [four-post base for a 290 × 390 mm backing board](birdygo-atlas/cadres/cadre/impression/Boitier-EE02/Personnalise-290x390/) has a notch for a rivet 38 mm from the right edge and 118 mm from the bottom. Check both measurements before using it.

### Clip the microphone under the visor

Attach the microphone clip to the tab built into the visor. In the [station editor](https://birdygo.app/atlas/station-audio/?lang=en), choose **Clip** to hide the windscreen or **Stop** to see the teeth from the side. Check the clip, board and gasket under [Fit tests](https://birdygo.app/atlas/station-audio/?lang=en#gabarits) before downloading the [station print plates](https://birdygo.app/atlas/station-audio/?lang=en#fichiers).

[![Clip teeth in the grooves with the stop below the jaws](birdygo-atlas/micros/station-audio/vues/Retenue.png)](https://birdygo.app/atlas/station-audio/?lang=en#montage)

Try the [clip test piece](birdygo-atlas/micros/station-audio/impression/Test-pince-X1C.3mf) at 100% scale before printing the [visor on its own](birdygo-atlas/micros/station-audio/impression/Casquette-X1C.3mf). The six grooves are based on estimates from a photo of the clip. Test the grip over a table with the cable slack and the windscreen fitted.

You can build the two prototypes independently. Check the dimensions and print the test pieces before printing a full plate. Install the station under shelter. It has no verified water resistance rating.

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

Download and start Atlas with Docker Compose in the repository root. Add `--build` to build it from source.

```sh
docker compose -f birdygo-atlas/deploiement/compose.yaml up -d
```

Open [Atlas](http://localhost:8185/) and set up an audio source in [BirdNET-Go](http://localhost:8186/). This example uses French labels and Paris time. For a USB microphone on Linux, use the [container guide](docs/container.md). Keep both services on a trusted network.

## Further reading

- [Getting started and troubleshooting](GUIDE.en.md) · [Displays, TV and macOS](docs/screens.md) · [Raspberry Pi installation](docs/install.md)
- [Bambu Studio files](birdygo-atlas/impression/) · [Other audio builds](birdygo-atlas/micros/) · [Local gallery](docs/birdygo-gallery.md)
- [Server](src/fugleramme/) · [Windows app](applications/windows/) · [Documentation](docs/index.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Contribute

[Report an issue](https://github.com/bNjtHub/birdygo-atlas/issues/new/choose) with your hardware, operating system and steps to reproduce it. Please remove credentials and precise locations from logs. See [Contributing](CONTRIBUTING.md) for the development setup and tests.

## Credits and licensing

- BirdyGo name, logo and brand visuals: all rights reserved by [BirdyGo](https://birdygo.app/mentions-legales).
- The build for [WALLY](https://makerworld.com/en/models/3807186-wally-your-daily-epaper-frame#profileId-4390800) by pixelwave inspired the ribbon cable routing on the back of the Atlas frame.
- Code: MIT - see [`LICENSE`](LICENSE).
- Detection ([BirdNET-Go](https://github.com/tphakala/birdnet-go), installed separately as a container): CC BY-NC-SA 4.0, non-commercial only. BirdNET model by the Cornell Lab of Ornithology and Chemnitz University of Technology, taxonomy data powered by eBird.org.
- Bird images: each style folder carries its own terms and sources, and its manifest links the plate every file was cut from. `classic` is CC BY-SA 4.0, as are the demo pages - see [`assets/artwork/classic/ATTRIBUTION.md`](assets/artwork/classic/ATTRIBUTION.md).
- Label fonts (`assets/fonts/`): SIL OFL 1.1 - see [`assets/fonts/ATTRIBUTION.md`](assets/fonts/ATTRIBUTION.md).
- Bird sizes (`assets/bird_sizes.csv`): body mass from AVONET (Tobias et al. 2022, Ecology Letters, [doi:10.1111/ele.13898](https://doi.org/10.1111/ele.13898)), and from BIRDBASE (Şekercioğlu et al. 2025, Scientific Data, [doi:10.1038/s41597-025-05615-3](https://doi.org/10.1038/s41597-025-05615-3)) for the species AVONET has no row for. Both use CC BY 4.0. Each row names its source.
- BirdNET scientific-name aliases (`assets/birdnet_aliases.json`): [OpenFauna](https://github.com/tphakala/openfauna)'s compiled taxonomic alias map, CC BY-SA 4.0 - see [`assets/ATTRIBUTION.md`](assets/ATTRIBUTION.md).
- Bird labels (`assets/bird_labels.txt`): the birds among the labels of BirdNET v2.4, BirdNET+ v3.0 and Perch v2, the newer two Apache 2.0 - see [`assets/ATTRIBUTION.md`](assets/ATTRIBUTION.md#bird-labels).
- Kiosk icons (`src/fugleramme/web/static/`): cut from a von Wright plate, CC BY-SA 4.0 - see [`assets/ATTRIBUTION.md`](assets/ATTRIBUTION.md#kiosk-icons).
- Docs search (`docs/assets/fuse.min.js`): [Fuse.js](https://www.fusejs.io/) by Kiro Risk, Apache 2.0.

[Data and fonts](assets/ATTRIBUTION.md) · [App icons](applications/windows/icons/)
