# Build your Atlas

[Home](README.en.md) · [Explore the project](https://birdygo.app/atlas/) · [3D workshop](birdygo-atlas/) · [Français](README.fr.md)

Start with the Windows demo to try the wallpaper. To see the birds heard in your garden, set up the server first. You can add the frame and audio station independently.

## Try Atlas on Windows

![Windows screen for choosing between the offline demo and Mon Atlas](docs/assets/atlas-windows.png)

Download [BirdyGo Atlas for Windows 10 or 11 x64](https://birdygo.app/atlas/windows/birdygo-atlas.exe). The portable app is unsigned. [Verify its checksum](https://birdygo.app/atlas/guide/#verification), then move it to a folder where you can save files. To add a Start menu shortcut, use the [installer](applications/windows/#installation-avec-le-msi).

1. Launch the app and choose **Démo hors ligne** (offline demo). It includes twelve simulated bird scenes.
2. Select **Appliquer au bureau** (apply to desktop). A bird icon appears next to the clock. Select **Actualiser maintenant** (refresh now) to advance to the next scene.
3. When your server is ready, click the bird and choose **Source → Mon Atlas**. Enter the address you use to open Atlas in your browser.

[Settings, previewing without changing your wallpaper and uninstalling the app](applications/windows/README.md)

## Try Atlas without a Raspberry Pi

The server demo runs on Linux or WSL with [uv](https://docs.astral.sh/uv/). It uses simulated bird detections. In a terminal, start the simulator.

```sh
git clone https://github.com/bNjtHub/birdygo-atlas.git
cd birdygo-atlas
uv sync --locked
uv run fugleramme-fake-detector
```

Open a second terminal at the repository root and run `uv run fugleramme-dev`. Open the [illustrated page](http://localhost:8080/) or [settings](http://localhost:8080/admin). When you are done, press Ctrl+C in each terminal to stop both processes.

## Docker quick start

For live detections, you need a computer, compatible NAS or Raspberry Pi running Docker Compose, an audio source and a trusted local network. If you already run BirdNET-Go, follow the [container guide](docs/container.md) to connect it to Atlas.

1. On the repository home page, select **Code → Download ZIP** and extract the archive. Open a terminal in the folder containing `Dockerfile`.
2. Download and start the servers. To build Atlas from source, add `--build` to the first command. The two services use ports 8185 and 8186.

   ```sh
   docker compose -f birdygo-atlas/deploiement/compose.yaml up -d
   docker compose -f birdygo-atlas/deploiement/compose.yaml ps
   ```

3. Open [BirdNET-Go](http://localhost:8186/) and configure the audio source. The Compose file does not pass the host’s USB microphone through to the container. Choose the [audio station stream](#audio-station) or follow the [Linux USB instructions](docs/container.md).
4. Wait for the first detection, then open [Atlas](http://localhost:8185/). Check that the [PNG image](http://localhost:8185/collage.png) loads. On another device, replace `localhost` with the server’s hostname or IP address.
5. To stop the services without deleting your data, run `docker compose -f birdygo-atlas/deploiement/compose.yaml stop`. To restart them, replace `stop` with `start`.

Keep the interface and audio stream on your trusted network. Do not expose these ports to the internet. For an Inky display connected directly over SPI, follow the [Raspberry Pi guide](docs/install.md).

## Frame

[Parts checklist](https://birdygo.app/atlas/cadre/#materiel) · [Workshop](https://birdygo.app/atlas/cadre/) · [Detailed instructions](birdygo-atlas/cadres/cadre/) · [Compatible displays](docs/hardware.md)

The 3D model fits a 30 × 40 cm portrait frame, the [13.3-inch Seeed Spectra 6 kit with XIAO EE02 board](https://www.seeedstudio.com/XIAO-ePaper-DIY-Kit-EE02-for-13-3-Spectratm-6-E-Ink.html?sensecap_affiliate=wDRQgtG&referring_service=link) (affiliate link). Start with USB-C power. The battery and wall mounts are optional. Test them with your own setup before use.

1. **Configuration.** Choose the power source, cover and stand. The 3D view buttons are below the colour options.
2. **[Cales](https://birdygo.app/atlas/cadre/#cales) (spacers).** Measure the inside recess of the frame and the display itself. The four engraved PETG spacers have a fixed thickness of 0.80 mm. Check the fit before printing all four corners.
3. **[Mon cadre](https://birdygo.app/atlas/cadre/#mon-cadre) (my frame).** Measure the backing board separately. To adapt the USB-C base, select **Personnalisé** (custom) and check for obstructions in 3D.
4. **[Matériel](https://birdygo.app/atlas/cadre/#materiel) (parts).** Check off the parts you have. The backing board becomes opaque once you check the frame, display and spacers.
5. **[Gabarits](https://birdygo.app/atlas/cadre/#gabarits) (templates).** Print at 100% scale. Measure the 100 mm reference line and test the ribbon cable opening on scrap cardboard.
6. **[Fichiers 3D](https://birdygo.app/atlas/cadre/#fichiers) (3D files).** Under **Boîtier** (enclosure), choose the standard or notched base to suit the backing board. Both print plates that include the AMS cover have fixed dimensions. For other measurements, check the custom base in 3D before downloading it separately. For a colour logo, open the 3MF in Bambu Studio. The STL has an engraved logo.
7. **[Impression](https://birdygo.app/atlas/cadre/#impression) (printing).** Test one spacer with a mock display. Face the engraving upwards and check that the frame closes without force.
8. **[Montage](https://birdygo.app/atlas/cadre/#montage) (assembly).** Fit the longer spacers at the top with the ribbon cable at the bottom. Disconnect power before connecting the cable and avoid putting pressure on the glass.

### Show the illustrated page on the display

In the Atlas admin interface, enable the external display in the frame settings. For the EE02 client that reads `/frame.e6`, keep **13.3 inches (1600 × 1200)**. The stream sent to the board is already 1200 × 1600 pixels. The **1200 × 1600** option only affects `/frame.png`. Set the frame orientation with **Rotation**, then choose the refresh interval. Open `/frame.png` in your browser and check that your server provides `/frame.e6`. Install the [compatible client](https://github.com/fugleramme/clients) on the EE02 following the instructions for your board revision. Enter the local server address. The microphone firmware below is for a different board. [Formats and settings](docs/screens.md#on-an-external-e-ink-panel).

## Audio station

[Parts checklist](https://birdygo.app/atlas/station-audio/#materiel) · [Workshop](https://birdygo.app/atlas/station-audio/) · [Full assembly instructions](birdygo-atlas/micros/station-audio/Montage.txt) · [Firmware and commands](birdygo-atlas/micros/esp32-s3/)

1. **Test on the bench first.** Use a 57 × 28 mm ESP32-S3 N16R8 board without pin headers, a 12.1 mm Micverve USB microphone and a 5 V USB supply on **COM**. The USB host port must power the microphone. Check the exact board revision. Do not connect the power supplies together.
2. **Set up audio.** Back up the board before flashing it. Follow the [PlatformIO instructions](birdygo-atlas/micros/esp32-s3/#build) and verify the 15-second recording over the serial port. The default firmware uses serial mode.
3. **Enable Wi-Fi and live streaming.** Follow the [Wi-Fi setup instructions](birdygo-atlas/micros/esp32-s3/#wi-fi-test) and set `ATLAS_RTSP_CLIENT` to the BirdNET-Go receiver’s address before compiling. Keep your password, key, backups and `wifi_local.h` private. Reserve an IP address for the station on your router.
4. **Check reception.** In BirdNET-Go, add an RTSP source over TCP using `rtsp://STATION_ADDRESS:8554/stream`. Replace `STATION_ADDRESS` with the board’s address. Check for a data rate of about 96 kB/s and a first detection. The audio stream is unencrypted. [Streaming guide](birdygo-atlas/micros/esp32-s3/#birdnet-go-live-audio).
5. **Print the enclosure.** Measure both cable jackets and choose the finish. Test the rails, microphone clip on the notched tab and inserts before printing the full enclosure body. Feed TPU from an external spool. Print [both TPU 95A gaskets](birdygo-atlas/micros/station-audio/impression/Joint-TPU-X1C.3mf) together and [fit just one profile in the enclosure](https://birdygo.app/atlas/station-audio/#joints). Alternatively, print the [2 mm EPDM gasket template](birdygo-atlas/micros/station-audio/Joint-EPDM-A4.pdf) at 100% scale and cut the gasket.
6. **Assemble in a sheltered location.** [Check the closure without the electronics](https://birdygo.app/atlas/station-audio/#montage). Wait until everything is dry before installing the board. The prototype has no verified IP rating. Keep the enclosure accessible so you can check for moisture.

## Troubleshooting

| Symptom | What to check first |
| --- | --- |
| The illustrated page is empty | Check BirdNET-Go detections, the clock and the server connection. View the logs with `docker compose -f birdygo-atlas/deploiement/compose.yaml logs --tail=80`. |
| The wallpaper stays the same | Open `/collage.png` on that PC. Check the output folder and **Source** setting. If the server is unavailable, the last image stays on screen. |
| The frame receives nothing | Check the external display settings, screen size and EE02 client. Atlas uses port 8185 and the detector uses 8186. |
| No audio | Check the **USB** and **COM** ports, the serial recording and the addresses of the station and receiver. |
| Parts do not fit | Check the PDF print scale, dimensions, material and test prints. Do not force the parts together. |

## Customise the frame

[Decorations and seasons](docs/birdygo-render.md) · [Local gallery](docs/birdygo-gallery.md) · [Other displays](docs/screens.md) · [Other audio builds](birdygo-atlas/micros/) · [Full manual](docs/index.md) · [Licences and credits](README.en.md#license)

Atlas builds on [Fugleramme](https://github.com/arnegiacomo/fugleramme). Commands and environment variables keep their original names.
