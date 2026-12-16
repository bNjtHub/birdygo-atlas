# BirdyGo Atlas pour Windows 10 et 11

[Accueil](../../README.md) · [Code Rust](src/main.rs) · [Guide des écrans](../../docs/screens.md#on-windows-10-and-11)

Le client Windows affiche sur le bureau la planche d’oiseaux produite par votre serveur Atlas. Il fonctionne pendant la session Windows, y compris lorsque vous utilisez le PC.

## Connecter le PC à Atlas

[Télécharger birdygo-atlas.exe pour Windows x64](https://github.com/bNjtHub/birdygo-atlas/releases/download/windows-0.4.6/birdygo-atlas.exe) · [Version 0.4.6](https://github.com/bNjtHub/birdygo-atlas/releases/tag/windows-0.4.6)

L’exécutable est portable et non signé. Pour vérifier le téléchargement, comparez le résultat de `Get-FileHash .\birdygo-atlas.exe -Algorithm SHA256` dans PowerShell avec l’empreinte publiée dans `SHA256SUMS.txt`.

1. Vérifiez dans le navigateur du PC que votre serveur affiche une image à l’adresse `http://atlas.local:8185/collage.png`. Remplacez le nom et le port par ceux de votre installation. Utilisez un serveur de confiance qui permet de consulter l’image sans authentification.
2. Placez `birdygo-atlas.exe` dans un dossier où vous pouvez écrire. Créez dans ce dossier un fichier texte UTF-8 nommé `atlas.txt`. Vérifiez que Windows n’a pas ajouté une deuxième extension `.txt`.
3. Écrivez sur une seule ligne l’adresse de votre Atlas, sans identifiant ni mot de passe. Le programme ajoute lui-même `/collage.png`.

```text
http://atlas.local:8185
```

Pour vérifier le rendu avant de modifier le bureau, ouvrez PowerShell dans ce dossier et lancez la commande suivante. Le client écrit `preview.png` à côté du programme.

```powershell
.\birdygo-atlas.exe --preview
```

## Utiliser le client

Lancez `birdygo-atlas.exe` puis cliquez sur l’oiseau près de l’horloge. Le menu permet de télécharger la composition, de régler la fréquence, les notifications et le fondu. Le fichier `BirdyGo.png` contient le fond d’écran courant.

Pour démarrer à l’ouverture de session, ouvrez `shell:startup` dans l’Explorateur et placez-y un raccourci vers le programme. Laissez `atlas.txt` à côté de l’exécutable. Pour arrêter les mises à jour, quittez le programme depuis son menu et retirez le raccourci.

## Compiler depuis les sources

Le dépôt contient les sources du client. Sous Windows, installez [Rust](https://rustup.rs/) et le SDK Windows pour MSVC, ou les outils `windres` et `ar` pour GNU. Depuis la racine du dépôt, exécutez les commandes suivantes.

```powershell
cd applications/windows
cargo test --locked
cargo build --release --locked
```

Copiez `target/release/birdygo-atlas.exe` dans le dossier choisi pour l’application.
