# Abri AGPTEK pour micro-cravate

[Atelier](../../) · [Impression](impression/) · [Vues](vues/) · [Sources](sources/)

![Casquette avec le micro clipsé et le logo sur la façade](vues/BirdyGo-Atlas-montage-3D.png)

## Imprimer la casquette

| Fichier | Usage |
|---|---|
| [3MF en cinq couleurs](impression/BirdyGo-Atlas-casquette-5-couleurs.3mf) | Version conseillée. Associer les cinq pièces colorées aux filaments dans le trancheur. |
| [STL avec le logo en façade](impression/BirdyGo-Atlas-casquette-facade.stl) | Impression monochrome avec le logo sous la vis de droite. |
| [STL colorisé](impression/BirdyGo-Atlas-casquette-couleur.stl) | Variante binaire VisCAM. Certains logiciels ignorent les couleurs. |
| [STL sans logo](impression/casquette-AGPTEK-murale.stl) | Casquette seule avec languette pour la pince. |
| [Logo sur le toit](impression/BirdyGo-Atlas-casquette.stl) et [plaque indépendante](impression/BirdyGo-Atlas-plaque.stl) | Premières variantes. |

La pièce mesure 104 × 80 × 78 mm. Le STL est orienté dos au plateau. Les deux trous de fixation de Ø 4,8 mm ont un entraxe de 70 mm. La pince du micro-cravate AGPTEK saisit la languette de 2 mm. Vérifier la pince et l’encombrement de la bonnette réelle avant impression. Le rendu du micro est indicatif.

## Logos et aperçus

- [Logo couleur](../../logos/BirdyGo-Atlas.svg), [signature horizontale à incruster](../../logos/BirdyGo-Atlas-signature.svg) et [version sur deux lignes](../../logos/BirdyGo-Atlas-incrustation.svg).
- [Montage interactif en couleur](vues/BirdyGo-Atlas-montage-3D.html) et [détail du clipsage](vues/clipsage-agptek.html). Télécharger le HTML et l’ouvrir dans un navigateur avec WebGL.
- [Gros plan du relief](vues/BirdyGo-Atlas-detail-3D.png) et [vue de la façade](vues/BirdyGo-Atlas-facade.png).

## Vidéos verticales

- [Teaser final silencieux](../../medias/BirdyGo-Atlas-teaser-silencieux.mp4) · 9,6 s · 1080 × 1920. La première image montre la casquette. Le logo apparaît, puis le micro se clipse. Le mouvement de caméra accompagne les trois étapes.
- [Première version avec voix française](../../medias/BirdyGo-Atlas-teaser-vertical.mp4) · 8 s · 1080 × 1920.

## Montage réseau

Le Pi 3 sous Raspberry Pi OS Lite 64 bits utilise la carte son USB MOSWAG et le micro AGPTEK en TRRS. Installer [BirdNET-Go Remote Mic](https://github.com/tphakala/birdnet-go-remote-mic) sur le Pi, lancer son service, puis ouvrir son interface HTTPS sur le port 8443. Activer la carte USB en mono, 48 kHz, et copier son URL RTSP dans les sources audio de BirdNET-Go.

## Régénérer les pièces

Depuis le dossier de l’atelier, lancer les scripts avec Python.

| Objet | Scripts dans `micros/agptek/sources/`, dans l’ordre |
|---|---|
| Géométrie, logo et modèles imprimables | `canopy.py`, `atlas-mark.py`, `atlas-front.py`, `atlas-colorprint.py` |
| Visuels | `hood-render.py`, `atlas-front-render.py`, `build-preview.py`, `atlas-scene.py`, `render-views.py` |
| Vidéos | `atlas-film.py` (voix) ou `atlas-film-sequence.py` (silencieux), après `atlas-scene.py` |
