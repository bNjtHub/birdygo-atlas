## Du chant à l’image.

Télécharge **birdygo-atlas.exe** sous Windows 10 ou 11 x64 et place-le dans un dossier où tu peux écrire. La version portable ne nécessite aucune installation. Elle est non signée.

* **Démo hors ligne** fait défiler douze scènes illustrées sans micro, compte ou serveur.
* **Mon Atlas** affiche la planche de ton serveur. Entre son adresse HTTP ou HTTPS sans identifiants. Le client lit `/collage.png`. En cas de coupure, la dernière image reste affichée.
* Clique sur l’oiseau près de l’horloge puis sur **Source** pour changer de mode. La fréquence se règle de 1 à 60 minutes.

## Choisir une disposition

Clique sur l’oiseau près de l’horloge, puis sur **Disposition du fond**. Choisis une vue pour voir son aperçu. **Appliquer** enregistre ton choix sur ce PC. La flèche de retour et Échap permettent de quitter sans modifier le fond.

- **Classique** conserve la vue du serveur ou les illustrations originales de la démo.
- **Bureau Windows** laisse de la place à gauche pour les icônes et en bas pour la barre des tâches.
- **Panorama** répartit les oiseaux sans agrandir le dernier visiteur.
- **Planche ornitho.** numérote les illustrations et regroupe les noms dans une légende.

Les quatre vues fonctionnent en démo hors ligne. Avec **Mon Atlas**, les trois nouvelles vues nécessitent un serveur compatible avec le paramètre `wallpaper` (image `sha-ebabd3f` ou ultérieure). Si ton serveur est plus ancien, choisis **Classique**. **Simuler le fondu** se trouve dans **Préférences**.

Avec un serveur Atlas à jour, le fond d’écran suit la taille et l’orientation de ton écran, même si le cadre reste en portrait.

Pour installer ou mettre à jour avec un raccourci dans le menu Démarrer, lance **BirdyGo-Atlas-0.7.0-x64.msi**. Il remplace l’ancienne version et garde tes réglages. Son certificat est autosigné : Windows peut afficher un avertissement. Son empreinte est dans **BirdyGo-Atlas-0.7.0-x64.msi.sha256**.

Pour vérifier le fichier, compare le résultat de `Get-FileHash .\birdygo-atlas.exe -Algorithm SHA256` dans PowerShell avec **SHA256SUMS.txt**. Pour un aperçu sans changer le bureau, lance `.\birdygo-atlas.exe --preview`.

[Guide Windows](https://github.com/bNjtHub/birdygo-atlas/tree/windows-0.7.0/applications/windows) · [Projet Atlas](https://birdygo.app/atlas/#windows)

Le code est sous licence MIT. Les planches de démo ont été composées avec le moteur de Fugleramme et ses [illustrations Classic](https://github.com/bNjtHub/birdygo-atlas/blob/windows-0.7.0/assets/artwork/classic/ATTRIBUTION.md) sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Icônes et licences](https://github.com/bNjtHub/birdygo-atlas/tree/windows-0.7.0/applications/windows/icons).
