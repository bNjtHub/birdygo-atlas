# L’atelier BirdyGo Atlas

![Casquette avec le micro clipsé et le logo sur la façade](outputs/BirdyGo-Atlas-montage-3D.png)

## Imprimer la casquette

| Fichier | Usage |
|---|---|
| [3MF en cinq couleurs](outputs/BirdyGo-Atlas-casquette-5-couleurs.3mf) | Version conseillée. Associer les cinq pièces colorées aux filaments dans le trancheur. |
| [STL avec le logo en façade](outputs/BirdyGo-Atlas-casquette-facade.stl) | Impression monochrome avec le logo sous la vis de droite. |
| [STL colorisé](outputs/BirdyGo-Atlas-casquette-couleur.stl) | Variante binaire VisCAM. Certains logiciels ignorent les couleurs. |
| [STL sans logo](outputs/casquette-AGPTEK-murale.stl) | Casquette seule avec languette pour la pince. |
| [Logo sur le toit](outputs/BirdyGo-Atlas-casquette.stl) et [plaque indépendante](outputs/BirdyGo-Atlas-plaque.stl) | Premières variantes. |

La pièce mesure 104 × 80 × 78 mm. Le STL est orienté dos au plateau. Les deux trous de fixation de Ø 4,8 mm ont un entraxe de 70 mm. La pince du micro-cravate AGPTEK saisit la languette de 2 mm. Vérifier la pince et l’encombrement de la bonnette réelle avant impression. Le rendu du micro est indicatif.

## Logos et aperçus

- [Logo couleur](outputs/BirdyGo-Atlas.svg), [signature horizontale à incruster](outputs/BirdyGo-Atlas-signature.svg) et [version sur deux lignes](outputs/BirdyGo-Atlas-incrustation.svg).
- [Montage interactif en couleur](outputs/BirdyGo-Atlas-montage-3D.html) et [détail du clipsage](outputs/clipsage-agptek.html). Télécharger le HTML et l’ouvrir dans un navigateur avec WebGL.
- [Gros plan du relief](outputs/BirdyGo-Atlas-detail-3D.png) et [vue de la façade](outputs/BirdyGo-Atlas-facade.png).

## Vidéos verticales

- [Teaser final silencieux](outputs/BirdyGo-Atlas-teaser-silencieux.mp4) · 9,6 s · 1080 × 1920. La première image montre la casquette. Le logo apparaît, puis le micro se clipse. Le mouvement de caméra accompagne les trois étapes.
- [Première version avec voix française](outputs/BirdyGo-Atlas-teaser-vertical.mp4) · 8 s · 1080 × 1920.

## Montage réseau

Le Pi 3 sous Raspberry Pi OS Lite 64 bits utilise la carte son USB MOSWAG et le micro AGPTEK en TRRS. Installer [BirdNET-Go Remote Mic](https://github.com/tphakala/birdnet-go-remote-mic) sur le Pi, lancer son service, puis ouvrir son interface HTTPS sur le port 8443. Activer la carte USB en mono, 48 kHz, et copier son URL RTSP dans les sources audio de BirdNET-Go.

Sur un serveur Docker, [l’exemple Compose](deploiement/compose.yaml) utilise l’image privée `ghcr.io/bnjthub/birdygo-atlas-oss:latest` et lance BirdNET-Go. Pour la télécharger, se connecter d’abord avec `docker login ghcr.io`, puis exécuter `docker compose -f birdygo-atlas/deploiement/compose.yaml up -d` à la racine du dépôt. Pour construire Atlas en local à la place, ajouter `--build` à cette commande. Atlas écoute sur le port 8185 et le détecteur sur le port 8186. L’exemple crée ses propres volumes. Pour migrer une installation existante, réutiliser ses volumes de données.

## Modifier les sources

Depuis ce dossier, installer les dépendances Python de [sources/requirements.txt](sources/requirements.txt) dans un environnement virtuel. Pour les vidéos ou les captures du navigateur, installer aussi Chromium avec `python -m playwright install chromium`.

| Objet | Scripts dans `sources/`, dans l’ordre |
|---|---|
| Géométrie, logo et modèles imprimables | `canopy.py`, `atlas-mark.py`, `atlas-front.py`, `atlas-colorprint.py` |
| Visuels | `hood-render.py`, `atlas-front-render.py`, `build-preview.py`, `atlas-scene.py`, `render-views.py` |
| Vidéos | `atlas-film.py` (voix) ou `atlas-film-sequence.py` (silencieux), après `atlas-scene.py` |

Lancer chaque script avec `python sources/nom-du-script.py`. Les fichiers livrables sont écrits dans `outputs/`. Le modèle géométrique est défini en millimètres.

L’oiseau et la palette proviennent de [BirdyGo](https://birdygo.app/). Le visualiseur embarque [Three.js r160](sources/LICENSE-three.txt). Le lettrage utilise [Nunito](sources/LICENSE-Nunito.txt).

## Parabole de 250 mm et abris de jardin

### Version orientable pour poteau carré

Le [projet 3MF pour Bambu Studio et la X1 Carbon](outputs/BirdyGo-Atlas-Parabole-250-orientable-X1C.3mf) contient les quatre quartiers de la parabole de 250 mm, le bras du MicVerve et les trois pièces de la fixation à deux pivots. Les deux plateaux sont tranchés pour une buse de 0,4 mm en PETG, avec des couches de 0,20 mm. Bambu Studio estime le total à 7 h 09 et 226 g.

[Télécharger l’aperçu 3D autonome](outputs/BirdyGo-parabole-250-assemblage.html) et ouvrir le fichier dans un navigateur. Dans **Fixation arrière**, les curseurs **Direction** et **Inclinaison** permettent de voir les deux pivots en mouvement. Le modèle montre un poteau de 40 × 40 mm et un débattement de ±25° en direction et ±15° en inclinaison. La tenue au vent reste à valider sur le montage imprimé.

Pour monter la fixation, prévoir deux colliers inox de 8 mm de large, une vis M5 × 30 pour la direction, une M5 × 25 pour l’inclinaison, quatre rondelles M5 et deux écrous frein M5. Pour les quartiers et le bras micro, prévoir six M3 × 12, deux M3 × 20 pour la jonction portant la fixation, deux M3 × 14 et dix écrous M3.

![Fixation sur poteau carré](outputs/BirdyGo-bras-discret-arriere.png)

### Variantes fixes et abris

Pour une fixation fixe, imprimer quatre [quartiers](outputs/BirdyGo-parabole-250-quart.stl), un [bras porte-micro](outputs/BirdyGo-parabole-250-bras.stl) et le support adapté au [poteau carré](outputs/BirdyGo-parabole-250-support-carre.stl) ou au [poteau rond de 40 mm](outputs/BirdyGo-parabole-250-support-discret.stl).

L’[abri ouvert avec clip de câble](outputs/BirdyGo-Atlas-abri-clip-cable.stl) et l’[abri à réflecteur de 55 mm](outputs/BirdyGo-Atlas-abri-parabolique.stl) sont deux modèles distincts de la parabole de 250 mm.

Pour régénérer les variantes fixes depuis ce dossier, lancer les scripts de `sources/` dans cet ordre : `atlas-cable-guide.py`, `atlas-parabole.py`, `atlas-parabole-250.py`, `bras-discret.py`, `bras-poteau-carre.py`, puis `preview-parabole250.py`.
