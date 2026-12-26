<p align="center">
  <img src="app/icons/ps5-base.png" width="120" alt="PS5 Fedora - Base">
</p>

<h1 align="center">PS5 Fedora - Base</h1>

<p align="center">
  <img alt="version" src="https://img.shields.io/badge/version-0.0.1-blue">
  <img alt="licence" src="https://img.shields.io/badge/licence-GPL--3.0--or--later-green">
  <img alt="Fedora" src="https://img.shields.io/badge/Fedora-41%2B-51A2DA?logo=fedora&logoColor=white">
  <img alt="GTK 4" src="https://img.shields.io/badge/GTK-4-4A90D9?logo=gtk&logoColor=white">
  <img alt="Libadwaita" src="https://img.shields.io/badge/Libadwaita-1-613583">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="RPM" src="https://img.shields.io/badge/RPM-noarch-red">
  <img alt="AppImage" src="https://img.shields.io/badge/AppImage-x86__64-4A90D9">
</p>

<p align="center">
  <a href="README_en.md">English</a> · <a href="docs/fr/guide.md">Documentation complète</a> · <a href="docs/fr/creer-une-app.md">Créer une app</a>
</p>

---

## Présentation

**PS5 Fedora - Base** est la base commune de toutes les futures applications
PS5 Fedora pour Fedora bureau (GTK 4 / Libadwaita). Elle regroupe tout ce que
chaque application doit avoir : la même interface, les mises à jour, les
langues, le terminal, le contrôle web, le gestionnaire de téléchargements et la
désinstallation.

Ce dépôt contient aussi l'**application de démonstration** : elle utilise tous
les composants de la base et sert à tout tester avant de créer une nouvelle app.

## Captures d'écran

### Page web de contrôle (captures réelles)

<p align="center">
  <img src="docs/screenshots/mockup-web.png" width="820" alt="Page web · Tableau de bord">
</p>

| Réglages | Terminal |
| --- | --- |
| ![Réglages](docs/screenshots/mockup-web-reglages.png) | ![Terminal](docs/screenshots/mockup-web-terminal.png) |

| Téléchargements | Actions |
| --- | --- |
| ![Téléchargements](docs/screenshots/mockup-web-telechargements.png) | ![Actions](docs/screenshots/mockup-web-actions.png) |

| Mises à jour | Connexion |
| --- | --- |
| ![Mises à jour](docs/screenshots/mockup-web-updates.png) | ![Connexion](docs/screenshots/mockup-web-connexion.png) |

| Compte | Tablette (820 px) |
| --- | --- |
| ![Compte](docs/screenshots/mockup-web-compte.png) | ![Tablette](docs/screenshots/mockup-web-tablette.png) |

| Mode sombre | Arabe (droite à gauche) |
| --- | --- |
| ![Mode sombre](docs/screenshots/mockup-web-sombre.png) | ![Arabe](docs/screenshots/mockup-web-rtl.png) |

Ces captures viennent de la vraie page web, ouverte dans un navigateur et
pilotée par l'API du serveur local. Les images brutes (1440 × 900, et
820 × 1100 pour la tablette) sont dans `docs/screenshots/web-*.png`.

### Fenêtre GTK de l'application (captures réelles)

<p align="center">
  <img src="docs/screenshots/mockup-accueil.png" width="820" alt="Accueil">
</p>

| Démo | Téléchargements |
| --- | --- |
| ![Démo](docs/screenshots/mockup-demo.png) | ![Téléchargements](docs/screenshots/mockup-telechargements.png) |

| Terminal (page pleine) | Notes de version |
| --- | --- |
| ![Terminal](docs/screenshots/mockup-terminal.png) | ![Notes de version](docs/screenshots/mockup-changelog.png) |

Ces captures viennent de la vraie fenêtre GTK 4 / Libadwaita : barre unique,
accueil centré avec logo et version, page terminal pleine avec saisie de
commandes, et bouton ouvrir dans le navigateur sur le contrôle web. Les images
brutes (1280 × 800) sont dans `docs/screenshots/gtk-*.png` (`-fr` et `-en`).

## Installation

**Une seule ligne** (Fedora, GTK 4 / Libadwaita) :

```bash
curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash
```

Puis lance l'application : `ps5-base` (ou depuis le menu : **PS5 Fedora - Base**).

- L'installation se fait dans `~/.local`, **sans mot de passe admin**.
- Les paquets manquants (GTK 4, Libadwaita, PyGObject) sont installés
  automatiquement (`pkexec` + `dnf`) : rien à chercher.
- Autres paquets : `ps5-base-<version>.rpm` et `ps5-base-<version>-x86_64.AppImage`
  dans les releases GitHub.
- Seuls les fichiers de l'application sont copiés : le code, les langues, les
  icônes, la page web, la version et la licence. Jamais la documentation.

## Désinstallation

```bash
curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash -s -- --uninstall
```

ou dans l'application : **Accueil → Informations → Désinstaller l'application**.
Les réglages (`~/.config/ps5-base`) et les téléchargements (`~/Downloads/ps5-base`)
sont conservés.

## Créer une app

Méthode simple : crée un dépôt vide sur GitHub, puis dis à l'assistant :

> Utilise le dépôt https://github.com/nexgen999/PS5-Fedora_base-app-sample et lis freebuf_creator.md

L'assistant lit [`freebuf_creator.md`](freebuf_creator.md), pose une seule
fois les questions (nom, fonctions, icône, port) puis construit l'app. Le
guide [Créer une nouvelle app](docs/fr/creer-une-app.md) détaille aussi la
méthode manuelle.

## Spécificités

- **Titre et icône** de l'app toujours en haut au centre.
- En haut à droite : **version**, **bouton de mise à jour**, **icône terminal**.
- **Barre latérale** avec « Accueil » en premier, puis les pages de l'app.
- **Accueil à 3 onglets** : Informations (version, changelog, dépôt, adresse
  de la page web avec bouton copier et bouton ouvrir dans le navigateur),
  Mises à jour, Réglages.
- **Terminal en page pleine** (comme le changelog, avec flèche de retour) :
  saisie de commandes avec historique (flèches haut/bas), journal coloré,
  arrêter, copier, effacer.
- **Barre de progression** toujours disponible pour les téléchargements et les
  tâches.
- **Changelog en plein écran** dans l'application, avec flèche de retour.
- **13 langues** : anglais (principal), français, espagnol, allemand, italien,
  portugais du Brésil, espagnol d'Argentine, russe, chinois simplifié, japonais,
  arabe, turc, arabe du Maroc. Fichiers JSON, repli anglais, arabe en droite à
  gauche. **Popup bilingue** au premier lancement seulement.
- **Mise à jour automatique** : vérifie, télécharge, installe et redémarre
  seule. Repli sur `version.txt` si aucune release.
- **Contrôle web** sur le réseau local (port **8780** par défaut, modifiable) :
  page style Synology / macOS, utilisable sur tablette. Tous les paramètres,
  actions, téléchargements, terminal et mises à jour. Accès direct sans mot de
  passe ; **compte facultatif** (nom + mot de passe stocké haché).
- **Gestionnaire de téléchargements** : file d'attente, progression, pause,
  reprise, annulation, historique.
- **Visionneuse d'images** : zoom avant / arrière, ajuster, 100 %, plein écran.
- **Lancer au démarrage** (option, désactivée par défaut).
- **Bouton de désinstallation** dans l'application, avec confirmation.
- **Démo intégrée** : actions, compteur, réglages propres à l'app, image,
  téléchargement d'exemple, état visible depuis la page web.

## Composants requis

- Fedora 41 ou plus récent (bureau GNOME / GTK 4).
- Python 3.10+, PyGObject, GTK 4, Libadwaita (installés automatiquement).
- `xdg-utils` pour ouvrir les dossiers et les liens.

## Table des ports (contrôle web)

| App | Port par défaut |
| --- | --- |
| Base / app témoin | 8780 |
| System Manager | 8781 |
| Gaming Center | 8782 |
| Waydroid Assistant | 8783 |
| Desktop Themer | 8784 |
| Web-Server-Manager | 8785 |
| First-Run Assistant | 8786 |

## Structure du projet

```text
app/                 lanceur, code (ps5base), langues, icônes, page web
install.sh           installation / désinstallation en une ligne
packaging/           RPM (spec), AppImage légère, archive
docs/fr, docs/en     documentation complète (français, anglais)
docs/mockup/         générateur de mockups (mockup.py) et manifeste (mockups.json)
docs/screenshots/    captures d'écran
tools/               icône (make_icon.py), langues (translate.py)
.github/workflows/   release.yml (archive, RPM, AppImage, release, badge)
information.md       spécifications validées de la base
app_base.md          mode d'emploi de la base (créer ou forker une app)
AGENTS.md            règles pour l'assistant : créer et maintenir une app
freebuf_creator.md   point d'entrée simple : créer une app à partir de la base
CHANGELOG.md         notes de version (français)
CHANGELOG_en.md      release notes (English)
```

## Licence

GPL-3.0-or-later. Voir [LICENSE](LICENSE).
Tout le monde peut forker et modifier l'application. Un projet redistribué
reste gratuit et ouvert, et son code source reste public.
