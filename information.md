# PS5 Fedora — Base d'application commune

> Document de référence. Il note tout ce que la base doit contenir et ce qu'il
> reste à décider. **Aucun code n'est écrit tant que ce document n'est pas validé.**
> Dernière mise à jour : 25/12/2026 (v0.6 — base construite en 0.0.1).

---

## 1. Objectif

Créer une **base d'application réutilisable** pour toutes les futures applications
PS5 Fedora. Chaque nouvelle app part de cette base et garde :

- la même interface (GUI) et la même structure ;
- les mêmes fonctions de base (mises à jour, langues, terminal, API web, etc.) ;
- la même présentation (README, version, changelog, paquets).

Seules les parties propres à chaque app changent (pages métier, catalogue, commandes).
But : **uniformiser toutes les apps**.

---

## 2. Contexte actuel (relevé dans les dépôts)

Dépôts examinés :

| Dépôt | App | Code | Version | Installation |
| --- | --- | --- | --- | --- |
| `PS5-Fedora_System-Manager` | PS5 Fedora - System Manager | `app/sysm/` | `app/version.txt` | `/opt` (root), lanceur bash |
| `PS5-Fedora_Gaming-Center` | PS5 Fedora - Gaming Center (emu-center) | `app/emuc/` | `app/version.txt` | `/opt`, lanceur bash |
| `PS5-Fedora_Waydroid-Assistant` | PS5 Fedora - Waydroid Assistant | `app/waydroid_assistant/` | `app/version.txt` | `/opt`, lanceur bash |
| `PS5-Fedora_Desktop_Themer` | Fedora Theme Studio | `src/fedora_theme_studio/` | `__version__` dans `__init__.py` | `~/.local` (sans root), lanceur bash |
| `PS5-Fedora_Web-Server-Manager` | HostDeck | `hostdeck/` | — | — |
| `PS5-Fedora_First-Run-Assistant` | First-Run Assistant | `app/frun/` | — | — |
| `PS5-Fedora` | site de présentation | HTML | — | — |

### Points communs déjà présents

- Python 3.10+, GTK 4 + Libadwaita (PyGObject).
- Fenêtre avec barre latérale (`Adw.NavigationSplitView`) et contenu par pages
  (`Adw.NavigationView`), sous-pages avec bouton Retour.
- Accueil en onglets : **Informations**, **Mises à jour**, **Réglages**.
- Terminal intégré en page pleine (retour), saisie de commandes, historique,
  journal coloré, barre de progression.
- Mises à jour : vérification GitHub Releases puis `version.txt` sur `main`,
  installation, puis redémarrage de l'application.
- Traductions JSON dans `langs/` (`fr.json`, `en.json`, parfois `de/es/it/pt/ru/zh`).
- Thème Clair / Sombre / Système, couleur d'accentuation, animations, densité.
- `CHANGELOG.md` + `CHANGELOG.en.md` lus dans l'application.
- `install.sh` qui ne copie que les fichiers utiles (pas la doc).
- README : logo, titre, badges, captures, installation, désinstallation, licence.

### Différences à corriger par la base

- Nom du module interne différent à chaque fois (`sysm`, `emuc`, `frun`…).
- Emplacement d'installation différent (`/opt` avec root vs `~/.local` sans root).
- Version dans `version.txt` ou dans `__init__.py`.
- Workflows GitHub différents (certains n'ont pas de workflow, d'autres publient
  `tar.gz`, `zip`, `rpm`…).
- Pas de build AppImage, pas de fichier `.spec` RPM partout.
- Pas de fenêtre de choix de langue au premier démarrage (sauf First-Run Assistant).
- Pas d'API web de contrôle (le fichier `api.py` de Desktop Themer est un client
  de gnome-look.org, pas une API de contrôle).
- Pas d'option « lancer au démarrage » (auto-start).
- Pas de visionneuse d'images commune (présente seulement dans Desktop Themer).
- Pas de gestionnaire de téléchargements commun (présent dans Desktop Themer et
  Waydroid Assistant, sous deux formes différentes).
- Pas de nom d'application ni de numéro de port standardisés.

---

## 3. Spécifications demandées

Légende : **[OK]** = validé par l'utilisateur · **[défaut]** = choix proposé, à
corriger si besoin · **[?]** = à préciser · **[idée]** = proposition à valider.

### 3.1 Interface (GUI)

1. **Fenêtre principale** : GTK 4 / Libadwaita, Fedora bureau, français au minimum.
   Taille 16:9 adaptée à l'écran (comme System Manager).
2. **Barre latérale** : le **premier élément est toujours « Accueil »**.
   Les autres sections viennent après, propres à chaque app.
3. **Accueil** : **3 onglets** —
   - **Informations** : version du logiciel, état de mise à jour, changelog, dépôt,
     état du système ;
   - **Mises à jour** : vérifier et mettre à jour l'application (et les mises à jour
     système éventuelles) ;
   - **Réglages** : thème, accent, animations, densité, langue, terminal, mise à jour
     automatique, **lancer au démarrage (oui/non)**, port et accès de l'API web, etc.
4. **Titre de l'application toujours en haut au centre, avec son icône.**
5. **Coin supérieur droit** (de gauche à droite) : **[défaut]**
   - le **numéro de version de la build** ;
   - le **bouton pour lancer la mise à jour** de l'application ;
   - l'**icône de terminal** pour ouvrir la page terminal.
6. **Terminal** : page pleine qui s'ouvre **comme le changelog** (flèche de retour),
   avec un champ pour taper des commandes (historique avec les flèches haut/bas),
   sortie en direct, bouton d'arrêt, copier, effacer. Sert aussi aux commandes
   système que l'app exécute.
7. **Barre de chargement / téléchargement toujours disponible** pour suivre l'état
   d'un téléchargement ou d'une tâche (déterminée si la taille est connue, sinon
   indéterminée). Visible même si le terminal est fermé.
8. **Changelog** : s'ouvre **toujours en plein écran dans l'application**, avec une
   **flèche de retour**. Jamais dans une fenêtre externe.
9. **Tomates / notifications** : toasts Libadwaita pour succès et erreurs,
   confirmations pour les actions destructrices. **[idée]**
10. **Paquetage visuel commun** : mêmes espacements, mêmes pastilles, mêmes cartes,
    mêmes icônes (thème Adwaita). **[idée]**

### 3.2 Langues

1. **Français et anglais toujours fournis**. **[OK]**
2. **Anglais = langue principale et langue de repli** (plus universel). **[OK]**
   Une clé absente dans une langue est lue en anglais.
3. **Beaucoup de langues dès le départ** : le plus possible, pour que chaque app
   soit utilisable partout. **[OK]**
   **Liste de départ validée** : `fr`, `en`, `es`, `de`, `it`, `pt-BR` (brésilien),
   `es-AR` (argentin), `ru`, `zh` (simplifié), `ja`, `ar`, `tr`, `ar-MA` (arabe
   standard du Maroc). **Une seule variante par langue**. D'autres langues s'ajoutent
   ensuite (juste un fichier JSON à poser).
4. **Fichiers JSON** : un fichier `langs/<code>.json` par langue. La base crée le
   fichier par défaut et lit tous les fichiers présents. Ajouter une langue = poser
   un fichier (ou via un outil de la base). **[OK]**
5. **Arabe (et autres langues de droite à gauche)** : la fenêtre et la page web
   passent en affichage de droite à gauche. **[OK]**
6. **Popup de langue au premier démarrage seulement**. **[OK]**
   - Textes de la popup en **français et anglais** (bilingue).
   - L'utilisateur choisit sa langue tout de suite, sans lire le français.
   - Choix mémorisé. Ensuite, la langue se change dans **Réglages**.
   - **[défaut]** Si la popup est fermée sans choix : langue du système si un
     fichier existe, sinon anglais.
7. **Noms des langues affichés dans leur propre langue** (Français, English,
   Español, Deutsch, Italiano…). **[défaut]**
8. **Traductions** : la base fournit un outil pour lister les clés manquantes et
   traduire les nouveaux textes d'une app dans toutes les langues. **[idée]**

### 3.3 Mises à jour

1. Vérification au démarrage (et périodiquement), depuis **GitHub Releases**, puis
   repli sur `version.txt` de `main` si aucune release n'existe.
2. **Bouton de mise à jour** toujours visible en haut à droite.
3. Après mise à jour : **l'application s'installe toute seule et redémarre**
   automatiquement sur la nouvelle version. **[OK]** Au démarrage, l'app vérifie,
   télécharge, installe et redémarre **sans question**. **[OK]**
4. Cas couverts : installation dans `~/.local`, installation dans `/opt`, paquet
   **RPM** (mise à jour par `dnf`), **AppImage** (remplacement du fichier).
   **[idée]** la base gère tous les modes.
5. Options dans Réglages : vérifier au démarrage (oui/non), mise à jour
   automatique (oui/non), redémarrage automatique (oui/non).
6. La mise à jour ne télécharge **que l'application** (code + données), pas la doc.

### 3.4 Installation, paquets et publication

1. **Installation en une seule ligne** dans le terminal :
   `curl -fsSL https://raw.githubusercontent.com/nexgen999/<DEPOT>/main/install.sh | bash`
   (ou URL fixe de la dernière release).
2. L'installateur **ne copie que les fichiers de l'application** : lanceur, code,
   traductions, icônes, version, changelog, fichiers `.desktop` / AppStream, page web
   de l'API. **Jamais** README, docs, captures, tests, outils de développement. **[OK]**
3. **Un paquet RPM à chaque nouvelle build** (`<app>-<version>.rpm`, `noarch`,
   dépendances GTK 4 / Libadwaita / VTE, nom fixe `<app>-latest.rpm`).
4. **Un fichier AppImage à chaque nouvelle build** : **version légère** (quelques
   Mo). **[OK]**
   - L'AppImage contient l'application (code, langues, icônes, page web) et utilise
     Python et GTK 4 du système.
   - **Installation automatique des dépendances** : au lancement (AppImage,
     `install.sh` ou lanceur), la base vérifie ce qui manque (Python 3,
     PyGObject, GTK 4, Libadwaita, VTE, `xdg-utils`…). Si un paquet manque, elle
     l'installe avec `dnf` après une demande de mot de passe admin graphique
     (`pkexec`). L'utilisateur n'a rien à chercher. **[OK]**
   - Hors ligne, ou si l'utilisateur refuse : message clair avec la commande
     `dnf install …` à lancer. **[idée]**
   - Sans FUSE : AppImage s'ouvre avec `--appimage-extract-and-run` (le lanceur le
     fait tout seul). **[idée]**
5. Un **archive minimale** (`<app>-<version>.tar.gz`, nom fixe `latest`) pour
   l'installateur en ligne et la mise à jour automatique.
6. **Workflow GitHub Actions unique** fourni par la base : sur tag `vX.Y.Z`,
   construit l'archive, le RPM, l'AppImage, le fichier `SHA256SUMS`, met à jour le
   **badge de version du README**, crée la release avec le changelog comme notes.
7. Désinstallation propre : script `--uninstall` et **bouton « Désinstaller l'application » dans l'application** (dans Accueil → Informations). Les réglages de l'utilisateur sont conservés.
   - Une **confirmation** est demandée avant de désinstaller.
   - Le bouton marche dans tous les modes : `~/.local` (supprime les fichiers de l'app), RPM (`dnf remove`), AppImage (supprime le fichier).
   - Après la désinstallation, l'application se ferme.
   - **Chaque app future doit avoir ce bouton** (il vient de la base). **[OK]**
8. **Emplacement d'installation** : **[?]** voir §5 (explication donnée).

### 3.5 README et documentation

1. **README conforme à cet ordre** :
   1. **Logo** ;
   2. **Titre** ;
   3. **Badges** : version, Fedora, GTK 4 / Libadwaita, Python, licence, RPM,
      AppImage ;
   4. Le **badge de version se met à jour tout seul** à chaque release (workflow) ;
   5. **Captures d'écran** : vraies captures de l'application dans des **mockups**
      (cadre d'écran, comme sur certaines apps déjà faites). Générateur fourni par
      la base. **[OK]**
   6. **Ligne d'installation** (une ligne) et **ligne de désinstallation** ;
   7. **Description** (présentation de l'application) ;
   8. **Spécificités** (fonctions propres à l'app) ;
   9. Composants requis, licence, structure du projet. **[idée]**
2. **Toute la documentation en français ET en anglais** : **[OK]**
   - README : `README.md` (français) + `README_en.md` (anglais) ;
   - CHANGELOG : `CHANGELOG.md` + `CHANGELOG_en.md` ;
   - documentation complète (guide d'utilisation) : `docs/fr/…` + `docs/en/…` ;
   - **seules ces deux langues** pour la documentation. Seule l'application
     (interface) a les autres langues.

### 3.6 API de contrôle web

1. **Accès direct sur le réseau local, juste avec le port** : `http://<ip>:<port>`.
   **Actif dès le premier lancement, sans mot de passe par défaut**. **[OK]**
2. **Sécurité facultative** : dans les Réglages, l'utilisateur peut activer un
   **compte** en créant son **nom d'utilisateur et son mot de passe**. Il peut
   aussi revenir à l'accès libre. Mot de passe stocké haché (jamais en clair),
   session par cookie. **[OK]**
3. **Interface web style Synology DSM / macOS** : **[OK]**
   - barre latérale des sections + tableau de bord / grille de tuiles ;
   - **chaque paramètre de l'application** est présent et modifiable ;
   - toute action faite sur la page web s'applique **tout de suite** dans l'app ;
   - état en direct (état de l'app, tâches, progression, téléchargements) ;
   - responsive : utilisable **depuis une tablette** ;
   - une page web par app, même habillage, même base.
4. **Port** : chaque app a **son port par défaut**, différent de celui des autres
   apps. L'utilisateur peut le changer dans les Réglages (et sur la page web).
   Table des ports dans `app_base.md` (§7). **[OK]**
   Pour toute nouvelle app, je réserve un port encore libre.
5. **Mise en œuvre** : serveur dans la base avec la bibliothèque standard de
   Python (pas de dépendance en plus), API JSON + page web statique dans `web/`
   (HTML / CSS / JS, sans framework externe). **[idée]**
6. **Limites validées** : **[OK]**
   - la page web marche **seulement tant que l'app est ouverte** ;
   - le **terminal et les commandes système** sont accessibles sur la page web,
     comme dans la fenêtre ;
   - si on change le port, le serveur redémarre tout seul sur le nouveau port.
7. **[?]** Pare-feu Fedora (firewalld) : la base ne modifie pas le pare-feu toute
   seule. Elle affiche la commande à lancer si le port est bloqué. **[idée]**

### 3.7 Fonctions communes

1. **Auto-start oui/non** : option dans les Réglages qui crée ou retire
   `~/.config/autostart/<app>.desktop` (lancement au démarrage de la session
   graphique). **Désactivé par défaut**. **[OK]**
2. **Visionneuse d'images** : ouvrir une image, zoom avant / arrière, ajuster,
   défilement, plein écran, navigation entre images. Déjà présente dans Desktop
   Themer, à reprendre. **[OK]**
3. **Gestionnaire de téléchargements** : file d'attente, un téléchargement à la
   fois, barre de progression, pause / annulation, reprise après interruption
   (`Range`), vérification d'intégrité (MD5 / SHA256), historique, ouverture du
   dossier, suppression. Déjà présent dans Desktop Themer et Waydroid Assistant,
   à unifier. **[OK]**
4. **Journal / terminal commun** : sortie colorée, filtre, copie, effacement.
5. **Utilitaires communs** : formatage des tailles, ouverture d'URL et de dossiers,
   `pkexec` / `sudo`, détection Fedora / Silverblue, cache de config. **[idée]**

### 3.8 Licence

- L'utilisateur veut que **tout le monde puisse forker** et que les apps restent
  **gratuites**. **[OK]**
- Différence simple :
  - **MIT** : chacun peut réutiliser le code, même dans un projet non gratuit.
    Rien n'oblige à republier ses changements. C'est la liberté maximale.
  - **GPL-3.0** : chacun peut aussi réutiliser et modifier, mais si le projet est
    redistribué, il doit rester sous GPL et le code source doit rester public.
- **Choix validé : GPL-3.0-or-later** pour la base et les apps. **[OK]**
  Chacun peut forker et modifier. Si le projet est redistribué, il reste gratuit,
  ouvert, sous GPL, et le code source reste public.

---

## 4. Architecture de la base (proposition à valider)

Nom de travail : **`ps5-fedora-base`** (dépôt : `PS5-Fedora_base-app-sample`).
Module Python : **`ps5base`** (dossier `app/ps5base/`). Lanceur : **`ps5-base`**.
**[OK]**

```text
<depot>/
├── app/
│   ├── <slug>                  # lanceur Python (nom de l'app)
│   ├── <slug>.desktop          # entrée du menu
│   ├── install.sh              # installation / désinstallation (une ligne)
│   ├── version.txt             # version de l'application (source unique)
│   ├── icons/                  # 48 → 512 + svg + logo
│   ├── langs/                  # fr, en, es, de, it, pt-BR, es-AR, ru, zh, ja, ar, tr, ar-MA…
│   ├── web/                    # page web de l'API (HTML/CSS/JS, aucun framework)
│   └── <module>/               # code Python (nom = celui de la base)
│       ├── app.py              # application Adw, options (--version, --page…)
│       ├── window.py           # fenêtre, sidebar, en-tête, navigation, tâches
│       ├── paths.py            # chemins XDG, constantes, config
│       ├── i18n.py             # traductions JSON, repli anglais, RTL
│       ├── theme.py            # thème, accent, densité, CSS
│       ├── terminal.py         # panneau terminal + journal
│       ├── net.py              # téléchargements avec progression
│       ├── downloads.py        # gestionnaire de téléchargements
│       ├── updater.py          # mise à jour de l'application
│       ├── changelog.py        # lecture du CHANGELOG
│       ├── imageview.py        # visionneuse d'images (zoom)
│       ├── autostart.py        # lancement au démarrage
│       ├── webserver.py        # API de contrôle + page web
│       └── pages/              # home (3 onglets), changelog, about, common
├── packaging/
│   ├── <slug>.spec             # RPM Fedora (modèle)
│   ├── <slug>.AppImage.yml     # AppImage complète (modèle, tout embarqué)
│   └── appimage/               # collecte de Python + GTK4 + Libadwaita + VTE
├── docs/
│   ├── mockup/                 # générateur de maquettes pour les captures
│   └── screenshots/
├── tools/
│   └── translate.py            # liste les clés manquantes, aide à traduire
├── .github/workflows/
│   └── release.yml             # archive + RPM + AppImage + badge + release
├── CHANGELOG.md / CHANGELOG_en.md
├── README.md                   # modèle conforme au §3.5
├── README_en.md
├── LICENSE
├── information.md              # ce document
└── app_base.md                 # mode d'emploi de la base (à écrire après)
```

Chaque nouvelle app = copier la base, puis changer : nom, slug, identifiant
AppStream, icône, couleurs/logo, pages métier, catalogue, port de l'API. Tout le
reste reste identique.

---

## 5. Points encore à trancher avec toi

### Décisions validées

| Sujet | Décision |
| --- | --- |
| Installation | `~/.local` (sans mot de passe) ; le RPM installe dans `/usr` |
| Licence | **GPL-3.0-or-later** |
| Langues | FR + EN toujours ; départ : fr, en, es, de, it, pt-BR, es-AR, ru, zh, ja, ar, tr, ar-MA (arabe standard) ; une variante par langue ; JSON ; popup au premier lancement seulement ; anglais langue principale ; arabe en droite à gauche |
| AppImage | Version légère (quelques Mo) + installation automatique des dépendances manquantes |
| Désinstallation | Script `--uninstall` + **bouton dans l'application** (confirmation, tous les modes, ferme l'app, réglages conservés) |
| API web | Active dès le premier lancement, sans mot de passe ; port propre à chaque app, modifiable ; compte optionnel (user + mot de passe) ; interface style Synology/macOS, 100 % des paramètres, tablette ; marche seulement app ouverte ; terminal et commandes inclus |
| Captures | Vraies captures de l'app dans des mockups |
| Documentation | Tout en FR et EN : `README.md` (FR) + `README_en.md`, `CHANGELOG.md` + `CHANGELOG_en.md`, documentation complète `docs/fr` + `docs/en`. Autres langues : interface seulement |
| Dépôt | garder `PS5-Fedora_base-app-sample` |
| App témoin | oui, app de démonstration, installable et testable par une commande unique dans le terminal |
| Ports | table ci-dessous validée |
| Anciennes apps | restent telles quelles ; migration plus tard, une par une (elles auront alors l'accès web, etc.) |

### Questions restantes

| # | Question | Décision |
| --- | --- | --- |
| 1 | **Nom du module Python** (dossier du code) et du lanceur | `ps5base` / `ps5-base` **[OK]** |
| 2 | **Auto-start** par défaut | non (désactivé) **[OK]** |
| 3 | **Mise à jour** au démarrage | vérifie, installe toute seule, redémarre **[OK]** |
| 4 | **Langue** si la popup est fermée sans choix | langue du système si dispo, sinon anglais **[OK]** |

**Toutes les questions sont tranchées.** Document validé par l'utilisateur le
25/12/2026. La construction de la base commence.

### Règle de version (validée)

- Toute application (et la base) **commence en version `0.0.1`**.
- Elle reste en `0.0.x` pendant les ajouts et corrections.
- **Seul l'utilisateur décide** du passage à une version plus grande (`0.1.0`,
  `0.2.0`…). Je ne change jamais la version sans sa demande.
- La version est écrite dans `app/version.txt` (source unique).

### Table des ports par défaut (validée)

| App | Port |
| --- | --- |
| Base / app témoin | 8780 |
| System Manager | 8781 |
| Gaming Center | 8782 |
| Waydroid Assistant | 8783 |
| Desktop Themer | 8784 |
| Web-Server-Manager | 8785 |
| First-Run Assistant | 8786 |

---

## 6. Ordre de travail prévu

1. Valider ce document (réponses aux questions restantes, oublis éventuels).
2. Construire la base complète et la tester (compilation, lancement, installation,
   désinstallation, mise à jour, RPM, AppImage, API web, langues, README, mockups).
3. Rédiger `app_base.md` : mode d'emploi pour recréer ou forker la base à
   l'identique, et liste des points à changer pour une nouvelle app.
4. Créer une première app témoin avec la base pour vérifier qu'elle se copie bien.

## 7. État de la construction (25/12/2026)

Base construite en **0.0.1** avec l'app de démonstration (`docs/fr/guide.md`,
`docs/en/guide.md`, `app_base.md`). Fait et testé : compilation, 13 langues
(219 clés identiques, repli anglais, RTL arabe), installateur `~/.local` et
`--uninstall`, archive d'application, API web et page (statique, réglages,
actions, terminal, téléchargements réels, compte + session, MAJ), mise à jour
utilisateur et AppImage.

**Page web vérifiée dans un vrai navigateur** (25/12/2026) : les 8 sections
ont été pilotées (réglages enregistrés et appliqués, actions, téléchargement
réel terminé, commandes du terminal, vérification de MAJ, création du compte,
page de connexion, connexion, retrait du compte), en anglais, français, arabe
(RTL), en mode sombre et en largeur tablette 820 px. Corrections faites à
cette occasion : le rafraîchissement automatique n'efface plus une saisie en
cours (panneau reconstruit seulement au changement de section ou de langue),
`/api/lang` est public pour que la page de connexion garde ses textes, le
message de MAJ suit la langue courante, la navigation tablette passe à la
ligne, favicon ajouté, doublon de badge retiré. 13 captures réelles
(`docs/screenshots/web-*.png`) et 13 images encadrées `mockup-web-*.png` sont
dans le dépôt et le README.

L'interface GTK est vérifiée dans un environnement GTK 4.14 / Libadwaita 1.5
et capturée pour de vrai : images brutes `docs/screenshots/gtk-*.png` (`-fr`
et `-en`) et mockups `mockup-accueil.png`, `mockup-terminal.png`,
`mockup-demo.png`, `mockup-telechargements.png`, `mockup-changelog.png` (+ `-en`)
dans le dépôt et le README. Reste à vérifier sur Fedora : le build RPM/AppImage
par la CI. Voir `app_base.md` §10 pour la liste des points à finir.

Hors périmètre de la v0.0.1, comme décidé : les anciennes apps restent telles
quelles ; elles seront migrées plus tard, une par une, pour profiter de l'accès
web, du terminal et des mises à jour communs.
