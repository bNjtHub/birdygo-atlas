# BirdyGo Atlas pour Windows 10 et 11

[Projet Atlas](https://birdygo.app/atlas/#windows) · [Guide de fabrication](../../README.fr.md) · [Code Rust](src/main.rs)

**[Télécharger la version portable 0.7.0 pour Windows x64](https://github.com/bNjtHub/birdygo-atlas/releases/download/windows-0.7.0/birdygo-atlas.exe)** · [Vérifier l’empreinte SHA-256](https://github.com/bNjtHub/birdygo-atlas/releases/tag/windows-0.7.0)

L’application met à jour le fond d’écran du PC. Elle ne capte aucun son. Tu peux commencer avec des oiseaux simulés et connecter ton propre serveur plus tard.

![Exemple de planche du mode démo](demo/1.png)

## Choisir une disposition

Clique sur l’oiseau près de l’horloge, puis sur **Disposition du fond**. Choisis une vue pour voir son aperçu. **Appliquer** enregistre ton choix sur ce PC. La flèche de retour et Échap permettent de quitter sans modifier le fond.

- **Classique** conserve la vue du serveur ou les illustrations originales de la démo.
- **Bureau Windows** laisse de la place à gauche pour les icônes et en bas pour la barre des tâches.
- **Panorama** répartit les oiseaux sans agrandir le dernier visiteur.
- **Planche ornitho.** numérote les illustrations et regroupe les noms dans une légende.

Les quatre vues fonctionnent en démo hors ligne. Avec **Mon Atlas**, les trois nouvelles vues nécessitent un serveur compatible avec le paramètre `wallpaper` (image `sha-ebabd3f` ou ultérieure). Si ton serveur est plus ancien, choisis **Classique**. **Simuler le fondu** se trouve dans **Préférences**.

## Installation avec le MSI

[Installeur (.msi)](https://github.com/bNjtHub/birdygo-atlas/releases/download/windows-0.7.0/BirdyGo-Atlas-0.7.0-x64.msi) · Windows 10 et 11 x64 · 0.7.0

Le MSI installe Atlas dans `%LOCALAPPDATA%\BirdyGo Atlas` pour ton compte et ajoute un raccourci au menu Démarrer. Clique sur **Terminer** pour ouvrir Atlas. Décoche **Lancer BirdyGo Atlas** si tu préfères l’ouvrir plus tard depuis le menu Démarrer. Suis ensuite les étapes 3 et 4 ci-dessous. Tu peux désinstaller Atlas dans les paramètres Windows. Les préférences et les images créées restent dans le dossier utilisateur. Pour mettre à jour, télécharge le nouveau MSI et lance-le : il remplace l’ancienne version au même endroit et garde l’adresse de ton serveur et tes réglages. Ferme Atlas avant, depuis l’oiseau près de l’horloge, si Windows le demande.

Le MSI et l’application qu’il contient utilisent un certificat autosigné. Windows peut afficher un avertissement. Vérifie le fichier téléchargé avec `Get-FileHash .\BirdyGo-Atlas-0.7.0-x64.msi -Algorithm SHA256`. Compare le résultat à [l’empreinte du MSI](https://github.com/bNjtHub/birdygo-atlas/releases/download/windows-0.7.0/BirdyGo-Atlas-0.7.0-x64.msi.sha256).

## Premier lancement de la version portable

1. Place `birdygo-atlas.exe` dans un dossier à toi, par exemple `Documents\BirdyGo Atlas`. Le programme y écrit ses réglages et son image.
2. Le fichier est portable et non signé. Compare son empreinte avec `SHA256SUMS.txt` sur GitHub avant de l’exécuter. Dans PowerShell, utilise `Get-FileHash .\birdygo-atlas.exe -Algorithm SHA256`.
3. Ouvre l’application, choisis une source et clique sur **Appliquer au bureau**. **Annuler** ferme la première fenêtre sans toucher au fond d’écran.
4. Clique sur l’oiseau près de l’horloge, parfois rangé dans les icônes masquées, puis sur **Source** pour changer de mode.

## Démo hors ligne

Douze planches simulées sont intégrées. Aucun micro, compte, NAS ou accès à Internet n’est nécessaire. **Actualiser maintenant** affiche la planche suivante. Le rythme automatique est de 15 minutes par défaut. Choisis 1, 5, 15, 30 ou 60 minutes dans le menu.

## Mon Atlas

1. Démarre [ton serveur](../../README.fr.md#démarrage-rapide-avec-docker) puis ouvre son adresse depuis le PC. Vérifie que le chemin `/collage.png` renvoie une image PNG. Avec Docker sur le même PC, essaie `http://localhost:8185/collage.png`.
2. Dans **Source → Mon Atlas**, saisis l’adresse du serveur, par exemple `http://localhost:8185`. Depuis un autre PC, remplace `localhost` par le nom ou l’adresse de la machine qui héberge Atlas. Les sous-dossiers sont acceptés.
3. Applique et vérifie que le bureau correspond à la planche du serveur. Si celui-ci est indisponible, l’image en place reste affichée. La démo ne prend jamais le relais automatiquement.

Le client demande `/collage.png?w=…&h=…` avec la taille de l’écran sans la barre des tâches. Un serveur Atlas récent dessine alors les oiseaux à ce format, en paysage même si le cadre et la vue web restent en portrait. Un serveur plus ancien ignore la taille : son image est centrée avec des marges. Un autre projet peut servir sa propre image à l’adresse `/collage.png` sous l’URL choisie. Le client accepte un PNG de 32 Mio maximum accessible sans authentification. Utilise uniquement un serveur de confiance. Garde le serveur domestique sur le réseau local et ne place aucun secret dans l’URL.

## Réglages, aperçu et arrêt

Avec **Mon Atlas**, **Actualiser maintenant** laisse le bureau intact si la planche affichée est déjà à jour. Pour voir la miniature et l’effet de transition, choisis **Préférences → Simuler le fondu**.

Les fichiers restent à côté du programme. `atlas.txt` contient l’adresse ou le mot `demo` suivi, le cas échéant, de la dernière adresse sur une seconde ligne. Garde ce fichier privé. Les anciens fichiers à une ligne restent compatibles. `minutes.txt` et `preferences.txt` conservent les réglages. `BirdyGo.png` est le fond d’écran courant.

Pour enregistrer uniquement un aperçu, lance `.\birdygo-atlas.exe --preview` dans PowerShell. Le programme écrit `preview.png` sans modifier le bureau. Sans configuration, il utilise une planche de démo.

Pour un démarrage automatique, ouvre `shell:startup` dans l’Explorateur et ajoute un raccourci vers le programme. Pour arrêter, choisis **Quitter**, retire ce raccourci et choisis ton fond d’écran dans **Paramètres → Personnalisation → Arrière-plan**.

[Confidentialité](PRIVACY.md)

## Compiler depuis les sources

Sur Windows, installe Rust et les outils de compilation Visual Studio avec le SDK Windows. Depuis la racine du dépôt, lance les commandes suivantes.

```powershell
cd applications/windows
cargo test --locked
cargo build --release --locked
```

Le fichier est dans `target/release/birdygo-atlas.exe`. Pour régénérer les quatre séries de douze planches à la racine du dépôt, utilise `uv run python applications/windows/demo/generate.py`. Les fichiers PNG sont embarqués à la compilation.

### Générer un installeur

Depuis `applications/windows`, utilise PowerShell 7 et les outils WiX 3.14.1. La CI construit aussi le MSI pour chaque étiquette `windows-*` et le joint à la release. Le script signe une copie de l’application et le MSI avec une clé temporaire. Chaque compilation produit une empreinte différente. La version portable reste intacte.

```powershell
./installer.ps1 -Portable ./target/release/birdygo-atlas.exe -WixTools C:/Wix/tools -TestSign
```

Le MSI et ses empreintes sont dans `target/installer`.

### Générer le paquet du Microsoft Store

Avec le SDK Windows, le script suivant crée un `.msix` dans `target/store`. Partner Center le reçoit sans signature : le Store le signe. Les trois valeurs se copient depuis la page d’identité du produit dans Partner Center. Sans elles, le script crée un paquet d’essai.

```powershell
./store/package.ps1 -Exe ./target/release/birdygo-atlas.exe -Identity <Name> -Publisher <CN=…> -PublisherName <nom affiché>
```

La version du Store garde ses réglages et son image dans `%LOCALAPPDATA%\Packages\<paquet>\LocalState`. Elle peut démarrer avec Windows si tu l’actives dans **Paramètres → Applications → Démarrage**. Le Store refuse les versions qui commencent par 0. Les textes de la fiche sont dans [store/LISTING.md](store/LISTING.md).

Planches composées avec le moteur de [Fugleramme](https://github.com/arnegiacomo/fugleramme) et ses [illustrations Classic](../../assets/artwork/classic/ATTRIBUTION.md) sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Crédits des icônes](icons/README.md).
