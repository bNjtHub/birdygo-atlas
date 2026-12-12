# Galerie des compositions

La galerie conserve la première composition du jour qui contient un oiseau illustré. Elle reprend la page couleur du kiosque, avec son format et ses réglages d’affichage. Le cadre enregistre cette page même si aucun navigateur n’est ouvert. La date suit le fuseau horaire du cadre.

Bougez la souris ou touchez l’écran du kiosque pour faire apparaître l’icône **Galerie des compositions**. Choisissez une date pour ouvrir l’image en taille réelle. La composition du jour apparaît dans la galerie le lendemain. Les jours sans oiseau illustré restent absents.

## Activer la galerie

La galerie est désactivée par défaut. Pour l’activer, définissez `FUGLERAMME_GALLERY=1` dans l’environnement du service et redémarrez-le.

- **Docker Compose BirdyGo Atlas.** Ajoutez `FUGLERAMME_GALLERY=1` dans le fichier `.env` à côté de `compose.yaml`, puis exécutez `docker compose up -d birdygo-atlas` depuis ce dossier.
- **Raspberry Pi avec systemd.** Exécutez `sudo systemctl edit fugleramme-frame` et ajoutez les lignes suivantes. Enregistrez puis exécutez `sudo systemctl restart fugleramme-frame`.

  ```ini
  [Service]
  Environment=FUGLERAMME_GALLERY=1
  ```

## Accès et conservation

La galerie et ses images suivent le réglage de connexion de l’administration. Si l’administration exige un mot de passe, il faut ouvrir une session pour voir la galerie. Sinon, toute personne qui peut atteindre le kiosque peut aussi consulter les compositions archivées.

Le cadre enregistre uniquement les images PNG dans le dossier `gallery` à côté de `settings.json`. Sous Docker, ce dossier est `/data/gallery`. La galerie affiche les 30 jours précédents et le cadre retire les images plus anciennes. Désactiver la galerie coupe l’accès et suspend la collecte et l’expiration. Les fichiers déjà enregistrés restent sur l’appareil.
