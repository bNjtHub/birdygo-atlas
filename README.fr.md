# Construire son Atlas

[Accueil](README.md) · [Voir le projet](https://birdygo.app/atlas/) · [Atelier 3D](birdygo-atlas/) · [English](GUIDE.en.md)

Pour essayer le fond d’écran, commence par la démo Windows. Pour afficher les oiseaux de ton jardin, commence par le serveur. Tu pourras ensuite ajouter un cadre et une station audio indépendamment.

## Essayer sur Windows

![Fenêtre de choix entre la démo hors ligne et Mon Atlas](docs/assets/atlas-windows.png)

Télécharge [BirdyGo Atlas pour Windows 10 ou 11 x64](https://birdygo.app/atlas/windows/birdygo-atlas.exe). Cette version portable est non signée. [Vérifie son empreinte](https://birdygo.app/atlas/guide/#verification), puis place-le dans un dossier où tu peux écrire. Pour un raccourci dans le menu Démarrer, utilise plutôt l’[installeur](applications/windows/#installation-avec-le-msi).

1. Lance le programme et choisis **Démo hors ligne**. Douze scènes d’oiseaux simulées sont intégrées.
2. Clique sur **Appliquer au bureau**. L’oiseau apparaît près de l’horloge. **Actualiser maintenant** passe à la scène suivante.
3. Quand ton serveur sera prêt, clique sur l’oiseau puis **Source → Mon Atlas**. Renseigne l’adresse qui ouvre Atlas dans ton navigateur.

[Réglages, aperçu sans changer le bureau et désinstallation](applications/windows/README.md)

## Essayer sans Raspberry Pi

La démo du serveur fonctionne avec Linux ou WSL et [uv](https://docs.astral.sh/uv/). Les oiseaux proviennent de détections simulées. Depuis un premier terminal, lance le simulateur.

```sh
git clone https://github.com/bNjtHub/birdygo-atlas.git
cd birdygo-atlas
uv sync --locked
uv run fugleramme-fake-detector
```

Dans un second terminal à la racine du dépôt, lance `uv run fugleramme-dev`. Ouvre [la planche](http://localhost:8080/) ou [les réglages](http://localhost:8080/admin). Arrête les deux commandes avec Ctrl+C quand tu as terminé.

## Démarrage rapide avec Docker

Pour les vraies détections, prévois un ordinateur, un NAS compatible ou un Raspberry Pi avec Docker Compose, une source audio et un réseau local de confiance. Si tu as déjà BirdNET-Go, utilise le [guide du conteneur](docs/container.md) pour le relier à Atlas.

1. Sur la page d’accueil de ce dépôt, choisis **Code → Download ZIP**, puis décompresse le projet. Ouvre un terminal dans le dossier contenant `Dockerfile`.
2. Télécharge et démarre les serveurs. Pour construire Atlas depuis le code, ajoute `--build` à la première commande. Les deux services utilisent les ports 8185 et 8186.

   ```sh
   docker compose -f birdygo-atlas/deploiement/compose.yaml up -d
   docker compose -f birdygo-atlas/deploiement/compose.yaml ps
   ```

3. Ouvre [BirdNET-Go](http://localhost:8186/) et configure la source audio. Le fichier Compose ne transmet pas directement le micro USB de l’hôte. Choisis le [flux de la station](#station) ou suis les [instructions USB pour Linux](docs/container.md).
4. Attends une première détection, puis ouvre [Atlas](http://localhost:8185/). Vérifie que [la planche PNG](http://localhost:8185/collage.png) s’affiche. Sur une autre machine, remplace `localhost` par le nom ou l’adresse du serveur.
5. Pour arrêter sans supprimer les données, utilise `docker compose -f birdygo-atlas/deploiement/compose.yaml stop`. Pour reprendre, remplace `stop` par `start`.

L’interface et le flux audio doivent rester sur ton réseau de confiance. N’ouvre pas ces ports sur Internet. Pour utiliser un écran Inky relié directement en SPI, suis plutôt le [guide Raspberry Pi](docs/install.md).

## Cadre

[Matériel à cocher](https://birdygo.app/atlas/cadre/#materiel) · [Atelier](https://birdygo.app/atlas/cadre/) · [Notice détaillée](birdygo-atlas/cadres/cadre/) · [Écrans compatibles](docs/hardware.md)

Le modèle 3D est prévu pour un cadre 30 × 40 cm en portrait, le [kit Seeed Spectra 6 de 13,3 pouces avec carte XIAO EE02](https://www.seeedstudio.com/XIAO-ePaper-DIY-Kit-EE02-for-13-3-Spectratm-6-E-Ink.html?sensecap_affiliate=wDRQgtG&referring_service=link) (lien affilié). Commence en USB-C. La batterie et les fixations murales sont optionnelles et restent à tester sur ton montage.

1. **Configuration.** Choisis l’alimentation, le capot et le pied. Les boutons de vue 3D sont sous les couleurs.
2. **[Cales](https://birdygo.app/atlas/cadre/#cales).** Mesure le logement intérieur et la dalle. Les quatre cales PETG gravées ont une épaisseur fixe de 0,80 mm. Vérifie les appuis avant d’imprimer les quatre coins.
3. **[Mon cadre](https://birdygo.app/atlas/cadre/#mon-cadre).** Mesure le fond arrière séparément. Pour adapter le socle USB-C, sélectionne **Personnalisé** et vérifie les obstacles en 3D.
4. **[Matériel](https://birdygo.app/atlas/cadre/#materiel).** Coche les éléments réunis. Le fond devient opaque une fois le cadre, la dalle et les cales cochés.
5. **[Gabarits](https://birdygo.app/atlas/cadre/#gabarits).** Imprime le patron à 100 %. Vérifie le témoin de 100 mm, puis essaie le passage de la nappe sur un carton.
6. **[Fichiers 3D](https://birdygo.app/atlas/cadre/#fichiers).** Dans **Boîtier**, choisis le socle standard ou celui avec encoche selon ton fond. Les deux plateaux avec capot AMS ont des dimensions fixes. Pour d’autres mesures, vérifie le socle personnalisé en 3D avant de télécharger la pièce seule. Pour le logo en couleur, ouvre le 3MF dans Bambu Studio. Le STL reste gravé.
7. **[Impression](https://birdygo.app/atlas/cadre/#impression).** Essaie une cale sur une dalle factice. Place la gravure vers le haut et contrôle la fermeture sans forcer.
8. **[Montage](https://birdygo.app/atlas/cadre/#montage).** Place les cales longues en haut, nappe en bas. Raccorde hors tension et sans effort sur le verre.

### Afficher la planche sur la dalle

Dans l’administration d’Atlas, active l’écran externe dans les réglages du cadre. Pour le client EE02 qui lit `/frame.e6`, garde **13,3 pouces (1600 × 1200)**. Le flux envoyé à la carte fait déjà 1200 × 1600 pixels. Le choix **1200 × 1600** concerne uniquement la sortie `/frame.png`. Règle l’orientation du cadre avec **Rotation**, puis choisis le rythme de rafraîchissement. Vérifie `/frame.png` dans le navigateur et la disponibilité de `/frame.e6` sur ton serveur. Sur la carte EE02, utilise le [client compatible](https://github.com/fugleramme/clients) selon les instructions de ta révision de carte. Renseigne le serveur du réseau local. Le micrologiciel du micro ci-dessous est destiné à une autre carte. [Formats et réglages](docs/screens.md#on-an-external-e-ink-panel).

## Station

[Matériel à cocher](https://birdygo.app/atlas/station-audio/#materiel) · [Atelier](https://birdygo.app/atlas/station-audio/) · [Notice complète](birdygo-atlas/micros/station-audio/Montage.txt) · [Firmware et commandes](birdygo-atlas/micros/esp32-s3/)

1. **Teste d’abord sur la table.** Prévois une carte ESP32-S3 N16R8 de 57 × 28 mm sans barrettes, un micro USB Micverve de 12,1 mm et une alimentation USB 5 V sur COM. Le port USB hôte doit alimenter le micro. Vérifie la révision exacte de la carte. Ne relie pas les alimentations entre elles.
2. **Prépare le son.** Sauvegarde la carte avant de la programmer. Suis les [instructions PlatformIO](birdygo-atlas/micros/esp32-s3/#build) puis vérifie la capture de 15 secondes sur le port série. Le firmware par défaut fonctionne en série.
3. **Active le Wi-Fi et le direct.** Suis la [configuration Wi-Fi](birdygo-atlas/micros/esp32-s3/#wi-fi-test) et ajoute l’adresse du récepteur BirdNET-Go dans `ATLAS_RTSP_CLIENT` avant la compilation. Garde le mot de passe, la clé, les sauvegardes et `wifi_local.h` privés. Réserve une adresse pour la station dans ta box.
4. **Teste la réception.** Dans BirdNET-Go, ajoute une source RTSP en TCP avec `rtsp://ADRESSE_STATION:8554/stream`. Remplace `ADRESSE_STATION` par l’adresse de la carte. Vérifie le débit d’environ 96 ko/s et une première détection. Le son circule en clair. [Guide du flux](birdygo-atlas/micros/esp32-s3/#birdnet-go-live-audio).
5. **Imprime le boîtier.** Mesure les deux gaines, choisis la finition et essaie les rails, la pince du micro sur la languette crantée et les inserts avant la cuve complète. Imprime le TPU sur bobine externe. Imprime les [deux joints en TPU 95A](birdygo-atlas/micros/station-audio/impression/Joint-TPU-X1C.3mf) ensemble puis [monte un seul profil dans la cuve](https://birdygo.app/atlas/station-audio/#joints), ou découpe le [joint EPDM de 2 mm](birdygo-atlas/micros/station-audio/Joint-EPDM-A4.pdf) à 100 %.
6. **Assemble sous abri.** [Vérifie la fermeture sans électronique](https://birdygo.app/atlas/station-audio/#montage). Monte la carte après séchage complet. Le prototype n’a aucun indice IP validé. Préserve l’accès au boîtier pour les contrôles d’humidité.

## En cas de problème

| Symptôme | Premier contrôle |
| --- | --- |
| Planche vide | Vérifie la détection dans BirdNET-Go, l’heure et la liaison du serveur. Consulte les journaux avec `docker compose -f birdygo-atlas/deploiement/compose.yaml logs --tail=80`. |
| Le PC ne change pas de fond | Ouvre `/collage.png` depuis ce PC. Vérifie le dossier d’écriture et le mode **Source**. Un serveur indisponible laisse la dernière image en place. |
| Le cadre ne reçoit rien | Vérifie l’écran externe, sa taille et le client EE02. Ne confonds pas le port 8185 d’Atlas et le port 8186 du détecteur. |
| Aucun son | Vérifie les ports **USB** et **COM**, la capture série, puis les adresses de la station et du récepteur. |
| Les pièces ne s’ajustent pas | Vérifie l’échelle réelle des PDF, les cotes, le matériau et les impressions d’essai avant de forcer. |

## Personnaliser le cadre

[Décor et saisons](docs/birdygo-render.md) · [Galerie locale](docs/birdygo-gallery.md) · [Autres écrans](docs/screens.md) · [Autres montages audio](birdygo-atlas/micros/) · [Manuel complet](docs/index.md) · [Licences et crédits](README.md#crédits-et-licences)

Atlas s’appuie sur [Fugleramme](https://github.com/arnegiacomo/fugleramme). Les commandes et les variables d’environnement gardent leur nom d’origine.
