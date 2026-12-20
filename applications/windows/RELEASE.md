## Du chant à l’image.

Télécharge **birdygo-atlas.exe** sous Windows 10 ou 11 x64 et place-le dans un dossier où tu peux écrire. La version portable ne nécessite aucune installation. Elle est non signée.

* **Démo hors ligne** fait défiler douze scènes illustrées sans micro, compte ou serveur.
* **Mon Atlas** affiche la planche de ton serveur. Entre son adresse HTTP ou HTTPS sans identifiants. Le client lit `/collage.png`. En cas de coupure, la dernière image reste affichée.
* Clique sur l’oiseau près de l’horloge puis sur **Source** pour changer de mode. La fréquence se règle de 1 à 60 minutes.

**Nouveau en 0.6.0** : avec un serveur Atlas à jour, le fond d’écran suit la taille et l’orientation de ton écran, même si le cadre reste en portrait.

Pour installer ou mettre à jour avec un raccourci dans le menu Démarrer, lance **BirdyGo-Atlas-0.6.0-x64.msi**. Il remplace l’ancienne version et garde tes réglages. Son certificat est autosigné : Windows peut afficher un avertissement. Son empreinte est dans **BirdyGo-Atlas-0.6.0-x64.msi.sha256**.

Pour vérifier le fichier, compare le résultat de `Get-FileHash .\birdygo-atlas.exe -Algorithm SHA256` dans PowerShell avec **SHA256SUMS.txt**. Pour un aperçu sans changer le bureau, lance `.\birdygo-atlas.exe --preview`.

[Guide Windows](https://github.com/bNjtHub/birdygo-atlas/tree/windows-0.6.0/applications/windows) · [Projet Atlas](https://birdygo.app/atlas/#windows)

Le code est sous licence MIT. Les douze planches ont été composées avec le moteur de Fugleramme et ses [illustrations Classic](https://github.com/bNjtHub/birdygo-atlas/blob/windows-0.6.0/assets/artwork/classic/ATTRIBUTION.md) sous [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Icônes et licences](https://github.com/bNjtHub/birdygo-atlas/tree/windows-0.6.0/applications/windows/icons).
