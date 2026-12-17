# Atlas project page

The page at `/atlas/` shares the BirdyGo site's fonts and audio clips. The web editors live at `/atlas/cadre/` and `/atlas/station-audio/`. The standalone HTML editors remain usable offline.

With NumPy and Pillow installed, from this repository's root, run the following command against a staging copy of the complete BirdyGo `fork/site` directory before deploying the site.

```sh
git archive --format=zip -1 --prefix=birdygo-atlas/ -o /tmp/birdygo-atlas.zip origin/publication/atlas
python3 birdygo-atlas/projet/build.py /path/to/staging --windows /path/to/portable --sources /tmp/birdygo-atlas.zip
```

Use the public snapshot only. The portable folder contains the Windows release files `birdygo-atlas.exe` and `SHA256SUMS.txt`. The build verifies the checksum before copying them. The guide, sources and Windows downloads are served directly from the project site.

Serve the staging directory at the root of a web server. Check the four sound samples, both hardware lists, the 3D views and the three PDFs. The old links such as `/atlas/#materiel` and `/atlas/#gabarits` should open the corresponding frame panel. Check the links to the five sections of `/atlas/guide/` and both downloads.

The two silent previews and their posters are rendered from the 3D editors. To refresh after a model change, serve staging on localhost port 4367 and run `python3 previews.py cadre` and `python3 previews.py station-audio` here with Playwright, Chromium and FFmpeg installed. Run build.py again to copy the new assets.

## Workshop checks

On a small screen and a desktop, open each editor at its root and at `#materiel`, `#gabarits`, `#impression`, `#fichiers` and `#montage`. Check the 3D shortcuts during assembly and the next and previous buttons. Adjust a dimension, download a kit and inspect its contents. Reload a checklist to check that the browser remembers the selected items.

The desktop app embeds the static cover from `applications/windows/welcome.png`. To regenerate it, render `applications/windows/welcome.html` against the staging site at 330 × 530 CSS pixels with 2× pixel density. The logo, paper, bird and fonts are the ones used on the project page.
