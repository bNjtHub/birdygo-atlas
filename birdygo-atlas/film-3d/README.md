# Du chant à l’image

Ouvrir [index.html](index.html) depuis la copie locale du dépôt pour lire le film avec ses cinq chapitres. Le [MP4 de référence](atlas-face.mp4) dure 39 secondes en 1080 × 1920 à 24 images par seconde. Ce dossier est indépendant de la publication du site.

## Reprendre sur un autre PC

Garder le dépôt complet sur la branche `codex/video-presentation-3d`. Les deux éditeurs 3D et la police Nunito sont chargés depuis les autres dossiers du dépôt. Le rendu utilise la planche incluse dans `portrait.e6` et fonctionne sans NAS ni serveur web.

Depuis la racine du dépôt sous Windows avec Python 3.13 et Microsoft Edge installés, lancer ces commandes dans PowerShell.

```powershell
cd birdygo-atlas/film-3d
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe film.py demo
```

Ouvrir `render/sc.jpg` pour contrôler les 18 vues. Pour générer le film entier, lancer ensuite la commande suivante.

```powershell
.\.venv\Scripts\python.exe film.py
```

Le nouveau film est écrit dans `render/atlas-face.mp4`. Le MP4 de référence reste intact. Le rendu en une passe peut présenter de légères différences avec le montage de référence.

## Intentions de montage

- 0 à 16 s. Cadre entier et planche multi-oiseaux, rotation régulière sans zoom initial, éclaté au dos puis réassemblage.
- 16 à 31 s. Transition continue vers la station. Garder la façade et la bonnette visibles, avec un léger trois quarts pendant l’éclaté.
- 31 à 39 s. Retour à la planche et signature BirdyGo Atlas.

Les mouvements et les textes sont dans `film.py`. La musique et le mixage sont dans `score.py`. Les deux chants sont sous licence CC0 sur Xeno-canto, [mésange bleue de Lionel Triboulin](https://xeno-canto.org/1059369) et [rougegorge familier de Gobi](https://xeno-canto.org/996955). Les licences des polices figurent dans les fichiers OFL.

L’emplacement du film sur le site reste à décider avant toute publication.
