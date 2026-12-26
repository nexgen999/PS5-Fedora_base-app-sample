# PS5 Fedora - Base — Documentation

Cette documentation complète la présentation du [README](../../README.md).
Elle est en français ; la version anglaise est dans [docs/en/guide.md](../en/guide.md).

Version de l'application : **0.0.1**.

Pour créer une nouvelle app à partir de la base, voir le guide
[Créer une nouvelle app](creer-une-app.md) et les règles pour l'assistant dans
[`AGENTS.md`](../../AGENTS.md).

## 1. Présentation

**PS5 Fedora - Base** est la base commune de toutes les futures applications
PS5 Fedora pour le bureau Fedora (GTK 4 / Libadwaita). Une nouvelle application
part de cette base et garde tout ce qui est commun : interface, Accueil à trois
onglets, terminal, mises à jour, langues, contrôle web, téléchargements,
visionneuse d'images, désinstallation et paquets.

Le dépôt contient aussi l'**application de démonstration** : elle utilise tous
les composants de la base. Elle sert à tout tester et à vérifier qu'une copie
de la base fonctionne.

## 2. Installation

### 2.1 En une ligne (recommandé)

Dans un terminal Fedora :

```bash
curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash
```

Puis lance l'application :

```bash
ps5-base
```

Ou depuis le menu des applications : **PS5 Fedora - Base**.

Ce que fait l'installateur :

- il copie l'application dans `~/.local/share/ps5-base` ;
- il crée le lien `~/.local/bin/ps5-base` ;
- il ajoute l'entrée du menu (`~/.local/share/applications`) et les icônes ;
- il installe les paquets manquants (Python 3, PyGObject, GTK 4, Libadwaita)
  avec `dnf` après la demande de mot de passe administrateur graphique
  (`pkexec`). Rien à chercher.

Seuls les fichiers de l'application sont copiés : le code, les langues, les
icônes, la page web, la version et la licence. Jamais la documentation.

### 2.2 Avec les paquets

- **RPM** : `ps5-base-<version>.rpm` (ou `ps5-base-latest.rpm`) dans les
  releases GitHub. Installation : `sudo dnf install ./ps5-base-0.0.1-1.fc41.noarch.rpm`.
- **AppImage légère** : `ps5-base-<version>-x86_64.AppImage`. Rends-la
  exécutable et lance-la. Elle contient l'application et utilise Python 3 et
  GTK 4 du système ; si un paquet manque, l'application l'installe. Si FUSE
  n'est pas installé, lance-la avec `--appimage-extract-and-run`.
- **Archive** : `ps5-base-<version>.tar.gz` avec `install.sh` à l'intérieur :
  `./install.sh` depuis le dossier décompressé.

### 2.3 Options de l'installateur

```text
--source DIR   installe depuis un dossier app/ donné
--uninstall    supprime l'application (garde les réglages)
--no-deps      n'installe aucun paquet système
-h, --help     affiche l'aide
```

## 3. Premier lancement

1. La fenêtre s'ouvre sur **Accueil → Informations**.
2. Au **premier lancement seulement**, une popup bilingue (français /
   anglais) demande la langue de l'application. Choisis une langue, puis
   clique sur **Continuer · Continue**.
   Si tu fermes la popup sans choisir, l'application prend la langue du
   système si elle existe, sinon l'anglais.
3. La langue se change ensuite dans **Accueil → Réglages → Langue**.
4. La page de contrôle web démarre automatiquement sur le port **8780**.

## 4. Interface

### 4.1 En-tête

- **Au centre** : l'icône et le titre de l'application.
- **À droite** : la version (`v0.0.1`), le bouton de mise à jour (icône de
  flèche), l'icône du terminal.

### 4.2 Barre latérale

Le premier élément est toujours **Accueil**. Viennent ensuite les pages de
l'application (ici : **Démo**, **Téléchargements**).

### 4.3 Accueil : trois onglets

- **Informations** : version, mode d'installation, langue, licence, adresse de
  la page web, accès web, notes de version, dépôt GitHub, désinstallation.
- **Mises à jour** : version installée, dernière version, état, boutons
  « Vérifier les mises à jour » et « Installer la mise à jour », réglages de
  mise à jour.
- **Réglages** : apparence, langue, application (démarrage, paramètres propres
  à l'app), contrôle web, compte.

### 4.4 Terminal

Clique sur l'icône terminal en haut à droite : la page **Terminal** s'ouvre en
plein écran, avec une flèche de retour. En haut, le journal coloré des commandes
et des téléchargements en direct ; en bas, un champ pour taper une commande
(flèches haut/bas pour l'historique). Boutons : arrêter, copier, effacer. Les
commandes tapées sur la page web s'affichent aussi dans ce terminal.

### 4.5 Barre de progression

En bas de la fenêtre, une barre suit les téléchargements et les tâches. Elle
apparaît quand une tâche tourne et reste visible même si le terminal est fermé.

### 4.6 Notes de version

Elles s'ouvrent **en plein écran dans l'application** (Accueil → Informations →
Notes de version, ou onglet Mises à jour). La flèche de retour revient à la
page précédente.

## 5. Langues

Langues fournies : anglais (langue principale), français, espagnol, allemand,
italien, portugais du Brésil, espagnol d'Argentine, russe, chinois simplifié,
japonais, arabe, turc, arabe du Maroc.

- Un fichier par langue dans `app/langs/<code>.json`.
- Une clé absente est lue en anglais.
- L'arabe s'affiche de droite à gauche (fenêtre et page web).
- Le changement de langue dans les Réglages s'applique tout de suite, dans la
  fenêtre et sur la page web.
- La documentation (README, CHANGELOG, ce guide) existe seulement en français
  et en anglais.

## 6. Mises à jour

- Au démarrage, si « Vérifier les mises à jour » est coché, l'application
  vérifie GitHub Releases (repli : `app/version.txt` de la branche `main`).
- Si une version plus récente existe et que « Installer automatiquement » est
  coché : téléchargement, installation, redémarrage sur la nouvelle version.
- Le bouton en haut à droite lance la vérification (ou l'installation si une
  version est disponible).
- Modes couverts : installation `~/.local` (archive), RPM (`dnf`), AppImage
  (remplacement du fichier).
- Les réglages de l'utilisateur sont toujours conservés.

## 7. Contrôle web

- Adresse : `http://<ip-du-pc>:8780/` (l'adresse exacte est dans **Accueil →
  Informations → Adresse de la page web**).
- Actif au premier lancement, sans mot de passe.
- Le port se change dans **Réglages → Contrôle web → Port web**. Chaque app a
  son port : Base 8780, System Manager 8781, Gaming Center 8782, Waydroid 8783,
  Desktop Themer 8784, Web-Server-Manager 8785, First-Run Assistant 8786.
- **Accès réseau** : « Réseau local » (défaut) ou « Cet ordinateur seulement ».
- **Compte facultatif** : Réglages → Compte (ou page web → Compte). Crée un
  nom d'utilisateur et un mot de passe pour protéger l'accès. Le mot de passe
  est stocké haché (PBKDF2-SHA256, 200 000 tours). Ensuite, la page demande la
  connexion ; « Retirer le mot de passe » remet l'accès libre.
- La page web a un style tableau de bord (type Synology / macOS), utilisable
  sur tablette : tableau de bord, réglages, actions, téléchargements, terminal,
  mises à jour, compte, application (dont désinstallation).
- Chaque changement fait sur la page web s'applique tout de suite dans la
  fenêtre, et l'inverse aussi.
- La page fonctionne seulement tant que l'application est ouverte.
- Si le port est bloqué par le pare-feu Fedora, ouvre-le par exemple avec :
  `sudo firewall-cmd --add-port=8780/tcp --permanent && sudo firewall-cmd --reload`.

## 8. Téléchargements

Page **Téléchargements** : ajoute une adresse `https://…`. Un téléchargement à
la fois. Boutons : pause, reprendre (reprise HTTP `Range`), annuler, retirer,
ouvrir le dossier. Les fichiers vont dans `~/Downloads/ps5-base/`. Un fichier
en cours est écrit en `.part` puis renommé à la fin : jamais de fichier
incomplet. L'historique est dans `~/.local/state/ps5-base/downloads.json`.

## 9. Visionneuse d'images

Page **Démo → Visionneuse d'images → Ouvrir**. Zoom avant / arrière, ajuster,
100 %, plein écran. Raccourcis : `+`, `-`, `0` (ajuster), `1` (100 %), `F11`
(plein écran).

## 10. Réglages

| Réglage | Effet |
| --- | --- |
| Thème | Clair, sombre ou système |
| Couleur d'accentuation | Système ou bleu, bleu-vert, vert, jaune, orange, rouge, rose, violet |
| Animations | Transitions de la fenêtre |
| Densité | Confortable ou compacte |
| Langue | Langue de l'interface et de la page web |
| Vérifier les mises à jour | Au démarrage ; installe aussi la mise à jour |
| Installer automatiquement | Sans question |
| Redémarrer après une mise à jour | Rouvre l'app sur la nouvelle version |
| Lancer au démarrage | Crée `~/.config/autostart/ps5-base.desktop` (désactivé par défaut) |
| Contrôle web | Active / désactive la page web |
| Accès réseau | Réseau local ou cet ordinateur seulement |
| Port web | 1024 à 65535 (défaut 8780) ; le serveur redémarre sur le nouveau port |
| Compte | Nom + mot de passe facultatifs |

Les réglages sont dans `~/.config/ps5-base/config.json`. Les paramètres propres
à l'application (ici : message, qualité, compteur, lecture automatique) sont
dans le même fichier et apparaissent aussi dans la fenêtre et sur la page web.

## 11. Désinstallation

- Depuis l'application : **Accueil → Informations → Désinstaller l'application**
  (confirmation demandée, l'app se ferme ensuite).
- En ligne de commande :
  `curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash -s -- --uninstall`
- Ou : `~/.local/share/ps5-base/install.sh --uninstall`.

Les fichiers de l'application sont supprimés. Les réglages
(`~/.config/ps5-base`) et les téléchargements (`~/Downloads/ps5-base`) sont
conservés.

## 12. Version

- L'application commence en **0.0.1** et reste en `0.0.x`.
- Seul l'auteur décide du passage à `0.1.0`, `0.2.0`…
- La version est dans `app/version.txt` (source unique). Le tag de release est
  `v0.0.1`, `v0.1.0`, etc.

## 13. Captures d'écran (mockups)

1. Lance l'application sur Fedora et fais une vraie capture (par exemple
   `gnome-screenshot -w` ou l'outil de ton choix).
2. Encadre-la :

```bash
python3 docs/mockup/mockup.py frame ma-capture.png docs/screenshots/mockup-accueil.png --title "Accueil"
```

ou pour toutes les captures du dépôt :

```bash
python3 docs/mockup/mockup.py batch docs/screenshots
```

`batch` lit le manifeste `docs/mockup/mockups.json` (source, sortie, titre) et
n'encadre que les captures qu'il liste ; les autres fichiers du dossier sont
ignorés. Pour ajouter une capture, ajouter une entrée dans ce manifeste.
Pillow est nécessaire pour cet outil (`pip install --user pillow`).

Pour la **page web**, lance l'application, ouvre la page dans un navigateur
(`http://127.0.0.1:8780` sur la même machine) et fais tes captures. Les captures
brutes sont enregistrées dans `docs/screenshots/web-*.png` (1440 × 900 ;
820 × 1100 pour la tablette), puis encadrées en `mockup-web-*.png`.

Pour la **fenêtre GTK**, fais une capture réelle de l'application ouverte
(1280 × 800) et enregistre-la dans `docs/screenshots/gtk-*.png` (`-fr` et
`-en`), puis encadre-la en `mockup-accueil.png`, `mockup-terminal.png`,
`mockup-demo.png`, `mockup-telechargements.png` ou `mockup-changelog.png`
(et les variantes `-en`). Toutes ces images du README sont réelles.

## 14. En cas de problème

- **L'app ne démarre pas** : lance `ps5-base --deps` pour voir les paquets
  manquants, puis `ps5-base --install-deps` pour les installer.
- **Page web inaccessible** : vérifie le port dans Accueil → Informations,
  choisis « Réseau local », et ouvre le port dans le pare-feu.
- **Mise à jour impossible** : vérifie la connexion Internet ; les journaux
  sont dans le terminal.
- **Développement** : `python3 app/ps5-base --page demo` depuis le dépôt.
  `PS5BASE_LANG=fr` force la langue ; `PS5BASE_SKIP_DEPS=1` saute la
  vérification des dépendances.

## 15. Licence

GPL-3.0-or-later. Voir [LICENSE](../../LICENSE).
