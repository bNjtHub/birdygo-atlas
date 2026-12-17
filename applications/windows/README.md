# BirdyGo Atlas pour Windows 10 et 11

[Projet Atlas](https://birdygo.app/atlas/#windows) · [Guide de fabrication](../../README.fr.md) · [Code Rust](src/main.rs)

**[Télécharger la version portable 0.5.0 pour Windows x64](https://github.com/bNjtHub/birdygo-atlas-oss/releases/download/windows-0.5.0/birdygo-atlas.exe)** · [Notes et empreinte SHA-256](https://github.com/bNjtHub/birdygo-atlas-oss/releases/tag/windows-0.5.0)

L’application met à jour le fond d’écran du PC. Elle ne capte aucun son. Tu peux commencer avec des oiseaux simulés et connecter ton propre serveur plus tard.

![Exemple de planche du mode démo](demo/1.png)

## Premier lancement

1. Place `birdygo-atlas.exe` dans un dossier à toi, par exemple `Documents\BirdyGo Atlas`. Le programme y écrit ses réglages et son image.
2. Le fichier est portable et non signé. Compare son empreinte avec `SHA256SUMS.txt` sur la page de la version avant de l’exécuter. Dans PowerShell, utilise `Get-FileHash .\birdygo-atlas.exe -Algorithm SHA256`.
3. Ouvre l’application, choisis une source et clique sur **Appliquer au bureau**. **Annuler** ferme la première fenêtre sans toucher au fond d’écran.
4. Clique sur l’oiseau près de l’horloge, parfois rangé dans les icônes masquées, puis sur **Source** pour changer de mode.

## Démo hors ligne

Six planches simulées sont intégrées. Aucun micro, compte, NAS ou accès à Internet n’est nécessaire. **Actualiser maintenant** affiche la planche suivante. Le rythme automatique est de 15 minutes par défaut. Choisis 1, 5, 15, 30 ou 60 minutes dans le menu.

## Mon Atlas

1. Démarre [ton serveur](../../README.fr.md#démarrage-rapide-avec-docker) puis ouvre son adresse depuis le PC. Vérifie que le chemin `/collage.png` renvoie une image PNG. Avec Docker sur le même PC, essaie `http://localhost:8185/collage.png`.
2. Dans **Source → Mon Atlas**, saisis l’adresse du serveur, par exemple `http://localhost:8185`. Depuis un autre PC, remplace `localhost` par le nom ou l’adresse de la machine qui héberge Atlas. Les sous-dossiers sont acceptés.
3. Applique et vérifie que le bureau correspond à la planche du serveur. Si celui-ci est indisponible, l’image en place reste affichée. La démo ne prend jamais le relais automatiquement.

Un autre projet peut servir sa propre image à l’adresse `/collage.png` sous l’URL choisie. Le client accepte un PNG de 32 Mio maximum accessible sans authentification. Utilise uniquement un serveur de confiance. Garde le serveur domestique sur le réseau local et ne place aucun secret dans l’URL.

## Réglages, aperçu et arrêt

Les fichiers restent à côté du programme. `atlas.txt` contient l’adresse ou le mot `demo` suivi, le cas échéant, de la dernière adresse sur une seconde ligne. Garde ce fichier privé. Les anciens fichiers à une ligne restent compatibles. `minutes.txt` et `preferences.txt` conservent les réglages. `BirdyGo.png` est le fond d’écran courant.

Pour enregistrer uniquement un aperçu, lance `.\birdygo-atlas.exe --preview` dans PowerShell. Le programme écrit `preview.png` sans modifier le bureau. Sans configuration, il utilise une planche de démo.

Pour un démarrage automatique, ouvre `shell:startup` dans l’Explorateur et ajoute un raccourci vers le programme. Pour arrêter, choisis **Quitter**, retire ce raccourci et choisis ton fond d’écran dans **Paramètres → Personnalisation → Arrière-plan**.

## Compiler depuis les sources

Sur Windows, installe Rust et les outils de compilation Visual Studio avec le SDK Windows. Depuis la racine du dépôt, lance les commandes suivantes.

```powershell
cd applications/windows
cargo test --locked
cargo build --release --locked
```

Le fichier est dans `target/release/birdygo-atlas.exe`. Pour régénérer les six planches à la racine du dépôt, utilise `uv run python applications/windows/demo/generate.py`. Les fichiers PNG sont embarqués à la compilation.

Planches composées avec le moteur de [Fugleramme](https://github.com/arnegiacomo/fugleramme) et ses [illustrations Classic](../../assets/artwork/classic/ATTRIBUTION.md) sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Crédits des icônes](icons/README.md).
