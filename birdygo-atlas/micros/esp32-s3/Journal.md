# Journal de montage et de mesures du 16 décembre 2026

La question de départ était de savoir si une station extérieure sur Wi-Fi pouvait enregistrer les oiseaux avec moins de ronflement à 50 Hz. Le prototype fonctionne par prises de 15 secondes sur demande. Ces mesures précèdent le [flux continu vers BirdNET-Go](README.md#birdnet-go-live-audio).

## Du Raspberry Pi à l’ESP32-S3

Les essais sur Raspberry Pi 3 B+ ont porté sur les alimentations secteur et batterie, les câbles, les micros, l’isolateur USB réglé sur 12 Mbit/s, le Wi-Fi et une lampe LED à détecteur placée à 20 ou 30 cm. La lampe pouvait être éteinte tout en restant alimentée. Faute de mesures comparables conservées ici, on ne peut attribuer le bruit à un facteur unique. Le prototype actuel reste en très basse tension, sans arrivée secteur dans le boîtier.

Le premier montage [Compact V2](../compact-v2/) prévoit un INMP441 numérique sur I²S. Les plans et le schéma de câblage restent disponibles. Les mesures ci-dessous concernent exclusivement le **Micverve USB-C intégré**.

## Montage testé

| Élément | Détail |
|---|---|
| Carte | Hailege ESP32-S3 N16R8, flash 16 Mo, PSRAM 8 Mo, 57 × 28 × 1,55 mm |
| COM | Alimentation USB 5 V et programmation par liaison série |
| USB natif | Micverve seul, interface 3302:336a, CX31993+MAX97220 PRO, UAC2 |
| Réseau | Wi-Fi 2,4 GHz vers le réseau local, ordinateur de contrôle en Ethernet |
| Audio | 720 000 échantillons, mono 48 kHz, PCM signé 16 bits, contrôle CRC32 |

La carte ne détectait aucun périphérique avec le port COM seul alimenté. Sur cet exemplaire, le cavalier USB-OTG était ouvert. Les mesures entre ses pastilles donnaient 240 kΩ puis 4,1 MΩ en inversant les pointes et 0,267 V dans un sens en mode diode. Les tensions par rapport à GND étaient respectivement de 1,17 et 4,8 V avec COM alimenté, puis 5,2 et 4,8 V avec USB seul alimenté. Après fermeture du cavalier, le S3 a reconnu le micro et enregistré une première prise par COM.

**Cette modification concerne la carte testée.** Vérifier le schéma de la révision exacte avant toute intervention. Avec ce cavalier fermé, réserver USB au micro et alimenter uniquement par COM. Ne jamais connecter deux sources.

Le premier firmware réseau redémarrait après attribution de l’adresse IP. La version testée réserve 8 192 octets à la pile de la tâche d’événements et affiche l’adresse depuis la tâche principale. Le Wi-Fi reste actif pendant la capture en PSRAM. Le transfert commence ensuite. Le micro ne se lance pas au démarrage.

## Mesures en intérieur

| Source d’alimentation du S3 | 50 Hz | 100 Hz | 150 Hz |
|---|---:|---:|---:|
| USB du PC | −71,24 | −97,68 | −85,62 |
| USB Oukitel, prise 1 | −78,91 | −101,96 | −86,63 |
| USB Oukitel, prise 2 | −80,29 | −105,23 | −90,41 |

Les valeurs sont en dBFS. La station Oukitel était débranchée du secteur, sortie 230 V coupée. Le pic à 50 Hz a baissé de 7,67 et 9,05 dB par rapport au PC. Il reste mesurable. Ces trois captures Wi-Fi ne contiennent aucun échantillon à pleine échelle. La première prise de mise au point par COM avait saturé et reste exclue de cette comparaison.

## Mesure dehors sous abri

La carte a retrouvé le Wi-Fi après une interruption pendant le déplacement. Une prise de contrôle au retour de la connexion a donné −65,82 dBFS à 50 Hz. La prise de 15 secondes déclenchée après confirmation de l’emplacement extérieur, sur Oukitel hors secteur et sortie 230 V coupée, a donné les résultats suivants.

| 50 Hz | 100 Hz | 150 Hz | 200 Hz |
|---:|---:|---:|---:|
| −64,92 dBFS | −92,94 dBFS | −99,15 dBFS | −93,31 dBFS |

![Niveaux du 50 Hz selon le lieu et l’alimentation](../station-audio-v1/Mesures-50Hz.svg)

Le transfert a passé le contrôle CRC et aucun échantillon n’a atteint la pleine échelle. Le 50 Hz dépasse les deux prises intérieures sur batterie de 13,99 et 15,37 dB. Le changement de lieu, l’environnement sonore et la disposition des câbles restent des facteurs possibles. Cette comparaison ne permet pas de trancher entre bruit acoustique et perturbation électrique. Le boîtier était encore en impression.

Pour isoler l’effet du lieu, refaire une prise à quelques mètres du point initial avec la même alimentation et les mêmes câbles, puis revenir au premier emplacement. Pour mesurer l’effet du boîtier, enregistrer avant et après montage à position et orientation constantes.

## Station extérieure sur secteur, masse raccordée, 19 décembre 2026

Configuration conservée pour les prochains essais. Prise Wi-Fi brute de 15 secondes à 16 h 58, sans filtre sur la capture, CRC valide et aucun échantillon à pleine échelle. Le réglage du flux BirdNET-Go est resté inchangé.

| 50 Hz | 100 Hz | 150 Hz | 200 Hz |
|---:|---:|---:|---:|
| −79,98 dBFS | −95,60 dBFS | −95,65 dBFS | −114,86 dBFS |

Le niveau à 50 Hz est inférieur de 15,06 dB à celui du précédent essai extérieur sur Oukitel. Les conditions diffèrent entre les deux prises. On ne peut pas attribuer cet écart à la seule masse. Sur cette même capture brute, une simulation du filtre du firmware donne −114,09 dBFS à 50 Hz.

## Refaire une mesure

1. Suivre la [préparation du firmware](README.md). Utiliser un réseau local de confiance. La clé de commande et la clé Wi-Fi sont distinctes.
2. Conserver la position du micro, le gain, le câble et l’environnement sonore pour comparer deux alimentations. En extérieur, noter le vent, la présence de la bonnette, l’abri et les équipements voisins. Garder les circuits au sec.
3. Depuis ce dossier, remplacer HOST par l’adresse de la carte et KEYFILE par le chemin local de la clé de commande.

~~~sh
python capture_wifi.py HOST --key KEYFILE
python capture_wifi.py HOST --key KEYFILE --record prise.wav
python levels.py prise.wav
~~~

Le script [levels.py](levels.py) nécessite NumPy. Il retire la moyenne, applique une fenêtre de Hann aux 15 secondes et corrige son gain. Il affiche l’amplitude crête à chaque fréquence fixe et le maximum dans une bande de ±1 Hz. Le tableau utilise les fréquences fixes. Une variation du bruit ambiant ou de la fréquence du réseau peut modifier la comparaison. Les fichiers audio restent en local.

## Boîtier en cours d’impression

[Vue du montage](../station-audio-v1/vues/Apercu.png) · [Clips de la visière](../station-audio-v1/vues/Clips-visiere.png) · [Notice](../station-audio-v1/Montage.txt)

Le dos reçoit la carte et les deux guides de cordons. La visière s’enclenche dans la façade. La pince du micro prend appui sur la languette de 2 mm. Pour déposer la visière, ouvrir le capot et pincer les deux crochets vers le centre. La station est prévue pour un mur sous avancée de toit, à l’abri des projections et de la condensation.

Le premier tirage complet est lancé. Les réglages proposés pour une buse de 0,4 mm sont le PETG, des couches de 0,20 mm, quatre parois, cinq couches pleines en haut et en bas et 20 % de remplissage gyroïde. Conserver l’orientation des STL et vérifier les ponts dans l’aperçu du trancheur. Après refroidissement, contrôler les clips, la fermeture sans pincement des câbles et le dégagement de la bonnette. Les contrôles numériques ne valident ni la tenue mécanique réelle ni l’étanchéité.

## 20 décembre 2026 - Sifflement à 6 501,9 Hz, essais en pause

La tonalité est présente dans le signal USB brut et après filtrage à 50 Hz. Sur secteur avec la masse branchée, elle atteint environ −88 dBFS. Son origine reste à déterminer.

Sur 135 essais hors ligne avec neuf chants et le modèle BirdNET v2.4, la suppression ciblée a conservé le premier choix du modèle, mais le meilleur score a franchi le seuil de 50 % dans sept cas. Garder le flux de détection inchangé.

À la reprise, comparer deux prises brutes de 15 secondes sur secteur puis sur batterie USB, avec le même micro, la même masse et le même emplacement. Si le pic persiste, tester le micro directement sur PC. Réserver la correction aux copies d’écoute en attendant.
