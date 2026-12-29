# Microsoft Store listing

Texts and answers for Partner Center. The first line of each description names the server, because Store policy 10.2.4 wants a dependency disclosed there.

| Field | Value |
| --- | --- |
| Product type | MSIX app |
| Price | Free |
| Category | Personalization |
| Privacy policy | https://github.com/bNjtHub/birdygo-atlas/blob/main/applications/windows/PRIVACY.md |
| Website | https://birdygo.app/atlas/ |
| Support | https://github.com/bNjtHub/birdygo-atlas/issues |
| Device family | Windows 10 and 11 desktop, x64 |
| Generative AI | No |

## Français

**Description**

L'application fonctionne tout de suite avec ses douze planches hors ligne. Afficher les oiseaux de ton jardin est une option pour bricoleurs : il faut installer chez toi ton propre serveur BirdyGo Atlas, gratuit, avec Docker et un micro, en suivant le guide de birdygo.app/atlas.

BirdyGo Atlas transforme le fond d'écran de ton PC en planche d'ornithologie. Les oiseaux y sont dessinés à partir d'illustrations naturalistes anciennes.

Les douze planches se succèdent sans compte ni connexion. Si tu as ton propre serveur Atlas, le fond d'écran montre les oiseaux entendus récemment dans ton jardin et se met à jour tout seul.

Choisis parmi quatre dispositions : classique, bureau Windows, panorama ou planche ornithologique avec sa légende. Règle le rythme, de 1 à 60 minutes, depuis l'oiseau près de l'horloge.

L'application n'écoute rien et ne collecte aucune donnée. Le code est libre.

Illustrations du projet Fugleramme, sous licence CC BY-SA 4.0.

**Short description**: Des oiseaux en fond d'écran, dessinés comme dans une planche ancienne.

**Features**

- Douze planches d'oiseaux hors ligne
- Quatre dispositions du fond d'écran
- En option, les oiseaux de ton jardin avec ton propre serveur Atlas
- Aucun compte, aucune publicité, aucune collecte de données

**Search terms**: oiseaux, fond d'écran, nature, ornithologie, jardin, illustration, BirdyGo

## English

**Description**

The app works right away with its twelve offline plates. Showing the birds of your garden is an option for makers: you have to run your own free BirdyGo Atlas server at home, with Docker and a microphone, following the guide at birdygo.app/atlas.

BirdyGo Atlas turns your PC's wallpaper into an ornithology plate. Its birds come from old natural history illustrations.

The twelve plates follow one another with no account and no connection. If you run your own Atlas server, the wallpaper shows the birds heard recently in your garden and updates by itself.

Pick one of four layouts: classic, Windows desktop, panorama or a bird plate with its key. Set the pace, from 1 to 60 minutes, from the bird near the clock.

The app does not listen to anything and collects no data. The code is open source.

Illustrations from the Fugleramme project, under CC BY-SA 4.0.

**Short description**: Birds as your wallpaper, drawn like an old plate.

**Features**

- Twelve offline bird plates
- Four wallpaper layouts
- Optional: the birds of your garden, with your own Atlas server
- No account, no ads, no data collection

**Search terms**: birds, wallpaper, nature, ornithology, garden, illustration, BirdyGo

## Notes for certification

No account or server is needed to test the app.

1. Start BirdyGo Atlas. Keep "Offline demo" selected and click "Apply wallpaper". The wallpaper changes only after this click.
2. Click the bird icon near the clock, which may be among the hidden icons. The menu refreshes the picture and changes the layout, the pace and the source. "Quit" is in the same menu.

"My Atlas" is optional, for users who run their own server from the project's guide. It downloads one PNG picture from that server, whose address the user types in. We do not run a public server. The offline plates, the four layouts and the pace all work without it.

The app has no main window. It lives in the notification area.

## Why the app needs runFullTrust

BirdyGo Atlas is a classic Win32 desktop app written in Rust. It needs full trust to set the desktop wallpaper through the Windows desktop API and to show its icon and menu in the notification area. It installs no driver or service and never asks for administrator rights.
