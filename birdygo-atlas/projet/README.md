# Atlas project page

The page at `/atlas/` shares the BirdyGo site's fonts and audio clips. The web editors live at `/atlas/cadre/` and `/atlas/station-audio/`. The standalone HTML editors remain usable offline.

With NumPy, Pillow and fontTools installed, from this repository's root, run the following command against a staging copy of the complete BirdyGo `fork/site` directory before deploying the site.

```sh
python3 birdygo-atlas/projet/build.py /path/to/staging --windows /path/to/portable
```

The portable folder contains the Windows release files `birdygo-atlas.exe` and `SHA256SUMS.txt`. The build verifies the checksum before copying them. The site serves the guide and the Windows app. Always start with a fresh staging directory. The source code stays on GitHub. Add `--public-repo` only after verifying that the canonical repository is available without signing in.

To include the MSI alongside the portable EXE, add `--installer applications/windows/target/installer`. The build checks the MSI against its own SHA-256 manifest. The same directory can serve both arguments when it contains the release’s EXE, MSI and their two checksum files. Regenerate the bilingual wallpaper samples from the repository root with `uv run python birdygo-atlas/projet/wallpaper_previews.py`. Keep the published MSI and its exact digest together. See [Windows packaging](../../applications/windows/README.md) for the build instructions.

Serve the staging directory at the root of a web server. Check the four sound samples, both hardware lists, the 3D views and the guides and templates in both languages. The old links such as `/atlas/#materiel` and `/atlas/#gabarits` should open the corresponding frame panel. Check the links in `/atlas/guide/` and compare the SHA-256 digest of each Windows download with its release manifest.

The two silent previews and their posters are rendered from the 3D editors. The frame uses the Atlas collage renderer with the ten plates in `frame_artwork()`. To refresh after a model or artwork change, serve staging on localhost port 4367 and run `python3 previews.py cadre` or `python3 previews.py station-audio` here with Playwright, Chromium and FFmpeg installed. Run build.py again to copy the new assets.

## Workshop checks

On a small screen and a desktop, open each editor at its root and at `#materiel`, `#gabarits`, `#impression`, `#fichiers` and `#montage`. Check the 3D shortcuts during assembly and the next and previous buttons. Open the frame’s Cales view, check each part preview and download the standard and notched USB-C plates individually. For the audio station, check the microphone grommet and the two holes for USB-C and ground in the right grommet. Reload a checklist to check that the browser remembers the selected items.

The desktop app embeds the static cover from `applications/windows/welcome.png`. To regenerate it, render `applications/windows/welcome.html` against the staging site at 330 × 530 CSS pixels with 2× pixel density. The logo, paper, bird and fonts are the ones used on the project page.
