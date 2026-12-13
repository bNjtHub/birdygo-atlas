# Mises à jour de BirdyGo Atlas sur Raspberry Pi

> Le dépôt public démarre sans version publiée. Les instructions de mise à jour ci-dessous nécessitent une première version stable. Le service actuel demande un jeton même pour un dépôt public. Pour essayer Atlas dès maintenant, utilisez le [guide Docker](container.md).

L’onglet **Système** de l’administration affiche la dernière version stable publiée dans le dépôt public [BirdyGo Atlas](https://github.com/bNjtHub/birdygo-atlas-oss/releases). Sur un Pi installé avec le service systemd, choisissez **Vérifier**, puis **Installer**. L’installation automatique est désactivée par défaut.

## Configurer le jeton du service

Créez un [jeton GitHub à permissions fines](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens#creating-a-fine-grained-personal-access-token). Sélectionnez uniquement le dépôt `bNjtHub/birdygo-atlas-oss` et accordez **Contents → Read-only**. Utilisez un jeton distinct par appareil pour pouvoir le remplacer ou le révoquer séparément.

Connectez-vous au Pi avec le compte qui exécute `fugleramme-frame`, généralement celui qui a installé le cadre. Saisissez le jeton à l’invite suivante. Le terminal masque sa saisie.

```bash
install -d -m 700 ~/.config/birdygo-atlas
(
  read -rsp 'Jeton GitHub de BirdyGo Atlas : ' birdygo_token
  printf '\n'
  if [ -n "$birdygo_token" ]; then
    birdygo_token_file=$(mktemp "$HOME/.config/birdygo-atlas/update-token.XXXXXX")
    printf '%s\n' "$birdygo_token" > "$birdygo_token_file"
    mv -f -- "$birdygo_token_file" "$HOME/.config/birdygo-atlas/update-token"
  fi
)
```

Le jeton reste dans `~/.config/birdygo-atlas/update-token`, en dehors du dépôt et des réglages de l’administration. Pour le remplacer, répétez ces commandes puis cliquez sur **Vérifier**. Si GitHub répond que le dépôt ou la version est introuvable, vérifiez l’expiration du jeton, son accès à **Contents** et la présence d’une version stable sur GitHub.

## Installer ou reprendre une installation existante

Pour une première installation, suivez le [guide d’installation](install.md). Si votre Pi utilise encore une version dont l’administration consulte Fugleramme, installez d’abord une version récente de BirdyGo Atlas depuis le dépôt public. La mise à jour automatique utilisera ensuite ce dépôt.

Pour reprendre une installation existante sans refaire la configuration, récupérez le tag exact indiqué sur la page des versions. Remplacez `vX.Y.Z` dans les commandes par ce tag. Dans l’invite Git HTTPS, utilisez votre nom d’utilisateur GitHub et saisissez le jeton comme mot de passe.

```bash
cd ~/fugleramme
git -c credential.helper= fetch --depth 1 https://github.com/bNjtHub/birdygo-atlas-oss.git tag vX.Y.Z
git checkout --detach refs/tags/vX.Y.Z
uv sync --locked --extra panel
sudo systemctl restart fugleramme-frame
```

La mise à jour depuis l’administration conserve le service, les réglages et les données de détection. Elle redémarre le cadre une fois la version installée.

## Conteneur Docker

Mettez à jour le conteneur depuis son hôte avec Docker Compose. Suivez le [guide Docker](container.md) pour reconstruire l’image.
