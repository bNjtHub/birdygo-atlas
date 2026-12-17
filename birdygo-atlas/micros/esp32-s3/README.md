# ESP32-S3 · Station audio

[Atelier](../../) · [Firmware](src/main.c) · [PlatformIO](platformio.ini) · [Boîtier et montage](../station-audio/)

| Outil PC | Fonction |
|---|---|
| [provision.py](provision.py) | Saisie locale du Wi-Fi via COM |
| [capture_wifi.py](capture_wifi.py) | Diagnostic et capture sur le réseau local |
| [capture.py](capture.py) | Diagnostic et capture par port série |
| [levels.py](levels.py) | Analyse du fichier WAV |

The ESP32-S3 N16R8 uses its native USB port as a full-speed host and its COM port as a 921600 baud serial bridge. The default build is serial only. The firmware accepts the Micverve interface with VID 3302 and PID 336A. Audio starts on a recording request or when the configured RTSP receiver requests playback.

[Montage et mesures du 50 Hz](Journal.md) · [Station audio](../station-audio/) · [Original enclosure](../station-audio-v1/)

## Build

Use PlatformIO Core 6.2 with Python 3.12. On Windows, copy this directory to a short path without spaces. Run `pio run -e s3`. Keep the original flash backup outside the repository. Uploading the bootloader, partition table and application replaces the current firmware.

## Test

Power the board through COM. The USB host port must provide 5 V to the microphone. Two USB-C sockets alone do not guarantee this. Do not bridge the power pins or inject power from another USB supply.

With pyserial installed, run `python capture.py COM9` to check PSRAM, the attached USB device and audio input interfaces. Replace COM9 with the serial bridge port if needed. The commands do not change Windows audio settings.

- USB=0 means the host sees no attached device. Check the physical connection and host power.
- USB=1 with both UAC values at zero means no compatible microphone interface has been reported yet. Check the interface descriptors.
- A nonzero UAC value identifies a candidate input. It does not confirm streaming.

Run `python capture.py COM9 --record test.wav` for a 15-second recording. The board keeps the first channel at 48 kHz in PSRAM, then sends 16-bit PCM over COM. The client checks length and CRC before saving. Choose a new filename for each take. Power cycling clears the in-memory recording.

The native USB port runs at full speed. Audio formats available on a high-speed PC may be unavailable here. Wi-Fi mode transfers a complete clip after capture.

## Wi-Fi test

Use only a trusted LAN. Commands use an HMAC-SHA256 challenge with a device key. The audio itself is unencrypted. Do not forward TCP port 48150. Keep the binary, key and flash dumps private.

Before building in a private directory, create a random device key and local header once, from the firmware directory.

    from pathlib import Path
    import secrets

    key = secrets.token_hex(32)
    with (Path.home() / "atlas.key").open("x") as f:
        f.write(key)
    Path("src/wifi_local.h").write_text(f'#define ATLAS_KEY "{key}"')

Build with the header in place. Upload with `pio run -e s3 -t upload --upload-port COM9` after backing up the board. Then run `python provision.py COM9` with tkinter and pyserial. Enter the 2.4 GHz WPA2 network details locally. The ESP32 stores them in flash (unencrypted NVS). The IP is also printed by the serial status command. Power the board through COM only. With the OTG jumper closed, reserve USB for the microphone.

Run `python capture_wifi.py HOST --key KEYFILE` to check readiness. Add `--record take.wav` for a 15-second clip. Replace HOST with the current DHCP address and KEYFILE with the path to the device key. Use a new filename on each take.

## BirdNET-Go live audio

Follow the Wi-Fi build instructions above. To enable RTSP, add the receiver's
IPv4 address to the private `src/wifi_local.h` before compiling. For example,
if BirdNET-Go runs in Docker, use the NAS address as seen by the ESP32.

    #define ATLAS_RTSP_CLIENT "192.168.1.10"

Reserve the station's Wi-Fi MAC address in the router's DHCP settings so
the URL stays valid after a reboot. In BirdNET-Go audio settings add an
RTSP source with `rtsp://STATION_IP:8554/stream`, select TCP and enable it.
For example, after the station receives its reserved address `192.168.1.197`,
use `rtsp://192.168.1.197:8554/stream`. If only the station address changes,
edit the source URL in BirdNET-Go. No firmware update is needed.
Check for mono PCM L16 at 48 kHz and about 96 kB/s. The receiver opens
the microphone on PLAY. Only one receiver can listen at a time. Stop the
source before probing it again. The address restriction is not authentication.
Use a trusted LAN only. Never expose port 8554 to the internet.

The 50 Hz filter starts enabled on each boot. Change it without interrupting
the stream using the authenticated diagnostic client.

    python capture_wifi.py HOST --key KEYFILE --live-filter off
    python capture_wifi.py HOST --key KEYFILE --live-filter on

During playback a diagnostic recording reads from the same USB session.
Its `--raw` option only affects the saved clip. It does not change the live filter.

## 50 Hz filter

Both capture tools request a 50 Hz notch by default (Q = 20 at 48 kHz).
The board filters each sample before storing it and resets the filter at the
start of each take. Add `--raw` to bypass it for one recording.

    python capture_wifi.py HOST --key KEYFILE --record filtered.wav
    python capture_wifi.py HOST --key KEYFILE --record raw.wav --raw
    python levels.py raw.wav filtered.wav

Keep the microphone and power supply in place for both takes. Compare the
nearby peaks because mains frequency can drift. The same options work with
`python capture.py COM9`. Older firmware only supports raw capture (command
`r`). Flash the new build over COM before requesting filtered audio (`f`).

## Spectrum

With NumPy installed, run `python levels.py take.wav` on an original capture. The script prints full-scale sample counts, fixed-frequency amplitudes and the strongest bin within 1 Hz of each harmonic.
