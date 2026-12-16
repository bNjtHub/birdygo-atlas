# Parabole de 250 mm et abris

[Atelier](../../) · [Impression](impression/) · [Vues](vues/) · [Sources](sources/)

## Version orientable pour poteau carré

Le [projet 3MF pour Bambu Studio et la X1 Carbon](impression/BirdyGo-Atlas-Parabole-250-orientable-X1C.3mf) contient les quatre quartiers de la parabole de 250 mm, le bras du MicVerve et les trois pièces de la fixation à deux pivots. Les deux plateaux sont tranchés pour une buse de 0,4 mm en PETG, avec des couches de 0,20 mm. Bambu Studio estime le total à 7 h 09 et 226 g.

[Télécharger l’aperçu 3D autonome](vues/BirdyGo-parabole-250-assemblage.html) et ouvrir le fichier dans un navigateur. Dans **Fixation arrière**, les curseurs **Direction** et **Inclinaison** permettent de voir les deux pivots en mouvement. Le modèle montre un poteau de 40 × 40 mm et un débattement de ±25° en direction et ±15° en inclinaison. La tenue au vent reste à valider sur le montage imprimé.

Pour monter la fixation, prévoir deux colliers inox de 8 mm de large, une vis M5 × 30 pour la direction, une M5 × 25 pour l’inclinaison, quatre rondelles M5 et deux écrous frein M5. Pour les quartiers et le bras micro, prévoir six M3 × 12, deux M3 × 20 pour la jonction portant la fixation, deux M3 × 14 et dix écrous M3.

![Fixation sur poteau carré](vues/BirdyGo-bras-discret-arriere.png)

## Variantes fixes et abris

Pour une fixation fixe, imprimer quatre [quartiers](impression/BirdyGo-parabole-250-quart.stl), un [bras porte-micro](impression/BirdyGo-parabole-250-bras.stl) et le support adapté au [poteau carré](impression/BirdyGo-parabole-250-support-carre.stl) ou au [poteau rond de 40 mm](impression/BirdyGo-parabole-250-support-discret.stl).

L’[abri ouvert avec clip de câble](impression/BirdyGo-Atlas-abri-clip-cable.stl) et l’[abri à réflecteur de 55 mm](impression/BirdyGo-Atlas-abri-parabolique.stl) sont deux modèles distincts de la parabole de 250 mm.

Pour régénérer les variantes fixes depuis le dossier de l’atelier, lancer les scripts de `micros/parabole/sources/` dans cet ordre : `atlas-cable-guide.py`, `atlas-parabole.py`, `atlas-parabole-250.py`, `bras-discret.py`, `bras-poteau-carre.py`, puis `preview-parabole250.py`.
