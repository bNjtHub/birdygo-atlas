# Compact V2 avec INMP441

[Atelier](../../) · [Impression](impression/) · [Vues](vues/) · [Sources](sources/)

[Montage I²S interactif](vues/Cablage-3D.html) · [Aperçu du câblage](vues/Cablage-3D.png) · [Sources](sources/)

Cette variante utilise les GPIO 4, 5 et 6 pour SCK, WS et SD. Elle nécessite un firmware I²S distinct du diagnostic USB Micverse.

![Façade, clips et passe-câble](vues/Apercu.png)

[Pièces à imprimer](impression/) · [Options](impression/options/) · [Vue 3D à ouvrir localement](vues/Atlas-S3-Compact.html) · [Câblage](vues/Cablage.png) · [Montage](Montage.txt)

Le prototype mural de 76 × 120 mm accueille un ESP32-S3 et un INMP441 sous abri sec. Avant de lancer les grandes pièces, vérifier le clipsage avec [Test-ESP32](impression/gabarits/Test-ESP32.stl) et [Test-Micro](impression/gabarits/Test-Micro.stl). La carte mesure 57 × 28 × 1,55 mm. Le micro mesure 0,9 mm d’épaisseur, 13,5 mm de diamètre et 14 mm au niveau des deux ergots de découpe.

Depuis ce dossier, lancer `python sources/build.py` pour reconstruire les STL et la vue 3D, puis `python sources/images.py` pour les images. Les dépendances figurent dans [requirements.txt](../../sources/requirements.txt). Les images utilisent Chromium avec Playwright et les polices Segoe UI de Windows.
