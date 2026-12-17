# Station audio V1 · USB-C sous abri sec

[Atelier](../../) · [Impression](impression/) · [Vues](vues/) · [Sources](sources/)

Pour le modèle à casquette vissée et inserts TPU, voir [Station audio](../station-audio/).

[Journal de montage et mesures du 50 Hz](../esp32-s3/Journal.md) · [Code ESP32-S3](../esp32-s3/src/) · [Sources du boîtier](sources/)

Brancher l’alimentation 5 V sur COM et le Micverve sur USB. Le firmware de diagnostic enregistre 15 secondes sur demande, puis transfère le son en Wi-Fi ou par COM. Pour les vues interactives, télécharger le fichier HTML et l’ouvrir dans un navigateur avec WebGL.

[Vue 3D](vues/Atlas-station-audio-v1.html) · [Clips de la visière](vues/Clips-visiere.png) · [STL et gabarits](impression/) · [Montage](Montage.txt) · [Diagnostic audio par Wi-Fi ou COM](../esp32-s3/README.md)

![Micverve sous visière et guides intégrés au dos](vues/Apercu.png)

Le prototype mural de 76 × 120 × 86,4 mm se place sous abri sec. La visière se clipse sur le capot et se libère depuis l’intérieur. Vérifier la pince sur la languette de 2 mm, la place de la bonnette et les dimensions des deux cordons avant impression. Pour reconstruire les pièces et la vue 3D, lancer `python sources/build.py`, puis `python sources/images.py` pour l’aperçu avec Edge et Playwright.
