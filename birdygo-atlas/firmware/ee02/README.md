# BirdyGo Atlas EE02

[Guide en français](https://birdygo.app/atlas/guide/?lang=fr#ee02) · [English guide](https://birdygo.app/atlas/guide/?lang=en#ee02)

[Atlas-EE02-portrait.bin](Atlas-EE02-portrait.bin) · [SHA-256](SHA256SUMS.txt)

Application only for the Seeed XIAO ESP32-S3 Plus EE02 with the 13.3-inch Spectra 6 panel. The client determines the expected 1200 × 1600 header dimensions before restoring the selected rotation. USB serial diagnostics run at 115200 baud. The server still uses 1600 × 1200 in portrait mode.

Use the [Fugleramme installer](https://fugleramme.github.io/clients/) for first setup. Back up your board first. Only use the application update on the matching Fugleramme layout with the active app at 0x10000. It contains no bootloader, partition table or Wi-Fi settings. Do not write it at offset zero or use it for the EE04.

## Build from source

Apply [the patch](portrait.patch) to [Fugleramme clients](https://github.com/fugleramme/clients/tree/6cab20221a813cb8e5c864550bb3a216a4eb5cac/xiao-arduino) under the [MIT license](LICENSE). Use Arduino ESP32 3.3.12 with Seeed_GFX 2.0.3, CRC32 2.0.1, UrlEncode 1.0.1 and WiFiManager 2.0.17.

From this directory with Arduino CLI and those dependencies installed, run

```sh
git clone https://github.com/fugleramme/clients.git
git -C clients checkout 6cab20221a813cb8e5c864550bb3a216a4eb5cac
git -C clients apply ../portrait.patch
arduino-cli compile --fqbn esp32:esp32:XIAO_ESP32S3_Plus:PSRAM=opi --build-property compiler.cpp.extra_flags=-DBOARD=BOARD_EE02 --output-dir out clients/xiao-arduino
```

The application is `out/xiao-arduino.ino.bin`. Builds can differ in timestamps and source paths. Use the supplied checksum for the distributed file only.
