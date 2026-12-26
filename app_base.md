# app_base.md — Mode d'emploi de la base PS5 Fedora

> État : **écrit après la construction de la base** (v0.0.1, 25/12/2026).
> But : quand tu dis « prends la base et lis le document », ce fichier donne
> tout ce qu'il faut pour recréer la base **100 % identique**, pour la forker,
> ou pour créer une nouvelle app.
> Les spécifications validées sont dans [information.md](information.md).
> Pour l'assistant IA : point d'entrée simple [freebuf_creator.md](freebuf_creator.md)
> (questionnaire groupé + construction complète), puis [AGENTS.md](AGENTS.md)
> pour la procédure de création et les règles à ne pas casser. Guide
> utilisateur : [docs/fr/creer-une-app.md](docs/fr/creer-une-app.md) et
> [docs/en/create-an-app.md](docs/en/create-an-app.md).

---

## 1. Identité de la base

| Élément | Valeur |
| --- | --- |
| Dépôt | `nexgen999/PS5-Fedora_base-app-sample` (branche `main`) |
| Nom affiché | `PS5 Fedora - Base` |
| Identifiant AppStream / GTK | `io.github.nexgen999.Ps5Base` |
| Slug (fichiers, dossiers, commande) | `ps5-base` |
| Module Python | `ps5base` (`app/ps5base/`) |
| Lanceur | `ps5-base` (`app/ps5-base`) |
| Version | `app/version.txt` = **0.0.1** (source unique) |
| Licence | **GPL-3.0-or-later** (`LICENSE`) |
| Port de l'API web | **8780** |
| Dépôt de référence en ligne | `https://github.com/nexgen999/PS5-Fedora_base-app-sample` |

**Règle de version** : toute app démarre en `0.0.1`, reste en `0.0.x`, et ne
passe à `0.1.x` (ou plus) que quand l'utilisateur le dit. Ne jamais changer
`app/version.txt` sans sa demande. Tag de release = `v` + version.

**Règle des ports** : chaque app a son port, jamais deux fois le même (§7).

**Règle des langues** : l'anglais est la langue principale et le repli.
Français et anglais obligatoires. La documentation (README, CHANGELOG, docs/)
existe seulement en français et en anglais. L'interface a les 13 langues.

---

## 2. Arborescence exacte de la base

```text
<depot>/
├── app/
│   ├── ps5-base                  lanceur Python (stdlib seulement)
│   ├── ps5-base.desktop          entrée du menu (Exec=ps5-base, Icon=ps5-base)
│   ├── version.txt               0.0.1
│   ├── icons/
│   │   ├── ps5-base.svg          icône vectorielle
│   │   ├── ps5-base.png          512 px (logo du README)
│   │   └── 48|64|128|256|512/ps5-base.png
│   ├── langs/
│   │   ├── en.json               référence (langue principale)
│   │   ├── fr.json
│   │   └── es, de, it, pt-BR, es-AR, ru, zh, ja, ar, tr, ar-MA (.json)
│   ├── web/                      page web de contrôle (statique, sans framework)
│   │   ├── index.html
│   │   ├── style.css             style tableau de bord (clair/sombre, tablette)
│   │   ├── app.js
│   │   └── icon.png              icône de la page web
│   └── ps5base/
│       ├── __init__.py
│       ├── boot.py               options CLI (--version, --deps, --install-deps, --page) puis lance l'interface
│       ├── app.py                Adw.Application, serveur web, redémarrage, arrêt
│       ├── paths.py              identité, chemins XDG, version, mode d'installation
│       ├── config.py             DEFAULTS, SCHEMA (réglages), Config (JSON, validation)
│       ├── i18n.py               langues, T(), RTL, langue système
│       ├── deps.py               paquets manquants, dnf + pkexec, boîte d'erreur
│       ├── theme.py              thème, accent, densité, animations, RTL
│       ├── terminal.py           panneau terminal (journal coloré, progression)
│       ├── net.py                fetch texte/JSON, téléchargement avec reprise
│       ├── downloads.py          DownloadManager (file, pause, reprise, historique)
│       ├── updater.py            vérification, téléchargement, installation (user/RPM/AppImage)
│       ├── autostart.py          ~/.config/autostart/<slug>.desktop
│       ├── uninstall.py          désinstallation (user/RPM/AppImage)
│       ├── controller.py         contrôleur partagé fenêtre + page web
│       ├── webserver.py          API JSON + fichiers statiques + session
│       ├── imageview.py          visionneuse d'images (zoom, ajuster, plein écran)
│       ├── demo.py               PARTIE PROPRE À L'APP (réglages, actions, état)
│       ├── window.py             fenêtre : en-tête, barre latérale, navigation, terminal
│       └── pages/
│           ├── home.py           Accueil : Informations, Mises à jour, Réglages (+ compte)
│           ├── settings_widgets.py  réglages générés depuis le schéma
│           ├── demo_page.py      PARTIE PROPRE À L'APP (page de démo)
│           ├── downloads.py      page Téléchargements
│           ├── image_page.py     page plein écran de la visionneuse
│           ├── changelog.py      notes de version plein écran (retour auto)
│           ├── language_dialog.py popup bilingue du premier lancement
│           └── common.py         open_uri, open_folder, icon_button
├── install.sh                    installation / désinstallation en une ligne (~/.local)
├── packaging/
│   ├── ps5-base.spec             RPM noarch (Version @VERSION@ remplacée par la CI)
│   ├── build-archive.sh          archive ps5-base-<v>.tar.gz + ps5-base-latest.tar.gz
│   └── appimage/
│       ├── AppRun                lance usr/share/ps5-base/ps5-base
│       ├── launcher.c            petit ELF (exigence appimagetool)
│       ├── ps5-base.desktop      .desktop pour AppDir
│       └── build-appimage.sh     AppImage légère (Python/GTK du système)
├── .github/workflows/release.yml tag vX.Y.Z → archive, RPM, AppImage, SHA256SUMS, badge, release
├── docs/
│   ├── fr/guide.md               documentation complète (français)
│   ├── fr/creer-une-app.md       guide : créer une nouvelle app
│   ├── en/guide.md               documentation complète (anglais)
│   ├── en/create-an-app.md       guide (anglais) : créer une nouvelle app
│   ├── mockup/mockup.py          frame / batch / placeholder (Pillow, dev seulement)
│   ├── mockup/mockups.json       manifeste du batch : source, sortie, titre
│   └── screenshots/              web-*.png / gtk-*.png = captures réelles (page web / fenêtre GTK) ; mockup-*.png = encadrées
├── tools/
│   ├── make_icon.py              icône SVG + PNG (Pillow, dev seulement)
│   └── translate.py              check / missing / fix des langues
├── README.md                     (français) logo, titre, badges, captures, install, désinstall, description, spécificités
├── README_en.md                  (anglais)
├── CHANGELOG.md                  (français)
├── CHANGELOG_en.md               (anglais)
├── LICENSE                       GPL-3.0-or-later (texte complet)
├── .gitignore
├── information.md                spécifications validées
├── app_base.md                   ce document
├── AGENTS.md                     règles de l'assistant pour créer/maintenir une app
└── freebuf_creator.md            point d'entrée simple pour créer une app
```

---

## 3. Comment fonctionne la base (à connaître avant de modifier)

### 3.1 Un seul contrôleur pour la fenêtre et la page web

`controller.py` (`Controller`) est le centre :

- il tient la configuration (`Config`), la langue (`i18n`), le journal
  (`logs()`), la commande en cours (`run_command`, `stop_command`), les actions
  (`register_action`, `action`), l'état de l'app (`register_state`), les
  téléchargements (`downloads`), la mise à jour (`update`) et la
  désinstallation.
- la **fenêtre GTK** et le **serveur web** appellent les mêmes méthodes. Un
  réglage changé sur la page web s'applique tout de suite dans la fenêtre
  (événement `config` → `ThemeSync`, rafraîchissement des pages, redémarrage du
  serveur si port/hôte/activation/compte changent).
- les événements (`subscribe(fn)` → `fn(kind, payload)`) : `log`, `task`,
  `progress`, `config`, `language`, `update`, `downloads`, `restart`,
  `uninstall`.

### 3.2 Les réglages viennent d'un schéma

`config.py` définit `DEFAULTS`, `SECTIONS` et `SCHEMA`. Chaque entrée :

```python
{
  "key": "api_port", "type": "int", "section": "network",
  "title": "settings.api_port", "subtitle": "settings.api_port.sub",
  "min": 1024, "max": 65535, "step": 1,
  "apply": "api",
}
```

- types : `bool`, `choice` (avec `choices` = `[(valeur, clé ou texte natif)]`),
  `int` (`min`, `max`, `step`), `string`, `language` (choix construits depuis
  les fichiers présents), `password` (champs de saisie seulement).
- `apply` : `theme`, `language`, `autostart`, `api` ou `none`.
- La page **Réglages** de la fenêtre (`settings_widgets.SchemaForm`) et la
  page web (`GET /api/settings`) sont construites depuis ce schéma : un
  paramètre ajouté au schéma apparaît **des deux côtés** sans autre code.
- Les réglages propres à une app sont ajoutés par `extra_schema` /
  `extra_defaults` dans `demo.py`, section `"application"`.
- Clés internes hors schéma : `language_chosen`, `api_user`,
  `api_password_hash` (jamais envoyé au web : `SECRET_KEYS`).

### 3.3 Le schéma par défaut (commun à toutes les apps)

| Clé | Type | Défaut | Notes |
| --- | --- | --- | --- |
| `language` | language | `""` | vide = popup non répondue → langue système sinon anglais |
| `language_chosen` | bool (interne) | `False` | passe à `True` après la popup ou un choix |
| `theme` | choice | `system` | `system`, `light`, `dark` |
| `accent` | choice | `system` | `system`, `blue`, `teal`, `green`, `yellow`, `orange`, `red`, `pink`, `purple` |
| `animations` | bool | `True` | |
| `density` | choice | `comfortable` | `comfortable`, `compact` |
| `check_updates` | bool | `True` | au démarrage : vérifie et installe si `auto_update` |
| `auto_update` | bool | `True` | installe sans question |
| `auto_restart` | bool | `True` | |
| `autostart` | bool | `False` | fichier autostart |
| `api_enabled` | bool | `True` | page web active au premier lancement |
| `api_host` | choice | `0.0.0.0` | `0.0.0.0` réseau local, `127.0.0.1` cet ordinateur |
| `api_port` | int | `8780` | 1024–65535 |
| `api_user`, `api_password_hash` | internes | `""` | compte web facultatif (PBKDF2-SHA256, 200 000 tours) |

Fichier : `~/.config/ps5-base/config.json` (XDG respectés).

### 3.4 L'API web (routes)

Serveur : `ThreadingHTTPServer` de la bibliothèque standard, dans un thread.
Actif seulement tant que l'app tourne. Cookie de session : `ps5base_session`
(12 h). Si `api_user` + `api_password_hash` sont définis, toutes les routes
`/api/*` sauf `/api/auth`, `/api/login`, `/api/logout` demandent la session
(401 sinon) ; la page statique s'affiche et propose la connexion.

| Méthode | Route | Corps / réponse |
| --- | --- | --- |
| GET | `/` (statique) | `web/index.html`, `/style.css`, `/app.js`, `/icon.png` |
| GET | `/api/auth` | `{required, logged_in, user}` |
| POST | `/api/login` | `{user, password}` → cookie |
| POST | `/api/logout` | efface la session |
| GET | `/api/lang` | `{code, dir, texts, languages, app_name, version}` |
| GET | `/api/state` | état complet (app, réglages, compte, task, downloads, update, actions, web, app_state) |
| GET | `/api/settings` | `{schema (traduit), values, account}` |
| POST | `/api/settings` | `{key, value}` → validation, sauvegarde, application immédiate |
| POST | `/api/account` | `{user, password}` ou `{clear: true}` |
| POST | `/api/action` | `{name, …}` → `{ok, result}` |
| POST | `/api/command` | `{command}` (bash, dans le terminal) |
| POST | `/api/command/stop` | arrête la commande |
| GET | `/api/logs?since=N` | `{lines: [{seq, line, tag}], seq}` |
| POST | `/api/logs/clear` | vide le journal |
| POST | `/api/update/check` | vérification en arrière-plan |
| POST | `/api/update/install` | installation + redémarrage auto |
| POST | `/api/downloads/add` | `{url}` → élément |
| POST | `/api/downloads/pause|resume|cancel|remove` | `{id}` |
| POST | `/api/downloads/clear` | vide les terminés |
| POST | `/api/uninstall` | désinstalle puis quitte |

Erreurs : JSON `{ok: false, error}` avec 400 (valeur refusée), 401 (session),
404 (route inconnue), 500 (erreur interne).

### 3.5 Mise à jour de l'application

- `updater.check()` : première release GitHub non brouillon/non pré-release
  avec un tag `vX.Y.Z` ; actif `.tar.gz` choisi (préférence
  `<slug>-latest.tar.gz`) ; si pas de release ou erreur → `app/version.txt` sur
  `main`. `is_newer()` compare les nombres (0.0.10 > 0.0.9).
- `updater.install(info)` selon `paths.install_mode()` :
  - `user` (`~/.local/share/...`) : archive extraite, `ps5base`, `langs`,
    `icons`, `web`, `assets` remplacés, lanceur, `version.txt`, changelogs,
    `LICENSE`, `install.sh`, `.desktop` recopiés. Réglages conservés.
  - `rpm` (`/usr/...`) : `pkexec dnf install -y <rpm>`.
  - `appimage` (`$APPIMAGE`) : télécharge la nouvelle AppImage, copie à côté
    puis `os.replace` (fichier exécutable).
  - `dev` (dépôt) : refus propre, message clair.
- Après succès : `restart_requested`, événement `restart` → l'app relance
  `paths.launcher_path()` puis se ferme.
- Vérification auto au démarrage : 1,5 s après l'affichage de la fenêtre.

### 3.6 Installation et fichiers de l'app

- `install.sh` (racine) : local (`app/` à côté ou `--source`) ou en ligne
  (release `ps5-base-latest.tar.gz`, repli archive de `main`). Copie dans
  `~/.local/share/ps5-base` un dossier neuf puis remplace (`PREFIX.new.$$`).
  Lien `~/.local/bin/ps5-base` (symlink), `.desktop` avec `Exec=<chemin absolu>`,
  icônes hicolor 48→512 + scalable, changelogs + LICENSE. Puis
  `ps5-base --install-deps` (dnf + pkexec si un paquet manque).
- `--uninstall` : supprime `PREFIX`, le lien, le `.desktop`, les icônes,
  l'autostart. Garde `~/.config/ps5-base` et `~/Downloads/ps5-base`.
- L'archive (`packaging/build-archive.sh`) contient : `install.sh`, `app/`
  (tout), `CHANGELOG*.md`, `LICENSE`. **Jamais** README, docs, captures, tools,
  packaging, ni `__pycache__`.
- `uninstall.py` (bouton dans l'app) : même résultat selon le mode
  (`user` supprime les fichiers un par un, `rpm` → `pkexec dnf remove -y ps5-base`,
  `appimage` supprime le fichier, `dev` refuse).

### 3.7 Démarrage des dépendances

- `boot.py` : `--version`, `--deps` (liste les paquets manquants), `--install-deps`
  (dnf + pkexec), `--page <nom>` ; sinon vérifie les dépendances puis importe
  `app.py`. `PS5BASE_SKIP_DEPS=1` saute la vérification.
- Paquets contrôlés (`deps.py`) : `python3-gobject`, `gtk4`, `libadwaita`
  (import de `gi`, Gtk 4.0, Adw 1). Si absent au lancement graphique : tentative
  d'installation puis boîte d'erreur bilingue (zenity/kdialog/console).
- L'AppImage est **légère** : elle utilise Python et GTK du système et compte
  sur ce mécanisme. Sans FUSE : lancer avec `--appimage-extract-and-run`.

### 3.8 Traductions

- `T("clé", var=valeur)` avec `{var}` dans les textes. Repli anglais puis clé.
- Langues disponibles = fichiers présents dans `app/langs` (ordre de
  `i18n.LANG_NAMES` : en, fr, es, de, it, pt-BR, es-AR, ru, zh, ja, ar, tr, ar-MA).
- RTL : `ar`, `ar-MA` (+ he, fa, ur) → direction de la fenêtre et `dir="rtl"`
  de la page web.
- Clés web : `web.*` (dans le même fichier JSON, servies par `/api/lang`).
  Les libellés du schéma (`settings.*`, titres d'actions) sont traduits par le
  serveur et pour la fenêtre.
- Outils : `python3 tools/translate.py check` (doit afficher OK partout),
  `missing [code]`, `fix [code]` (complète avec l'anglais).
- Le niveau « texte » des langues autres que en/fr est un niveau de base :
  à relire quand on ajoute beaucoup de texte.

---

## 4. Créer une nouvelle app à partir de la base

Pour l'assistant : suivre [AGENTS.md](AGENTS.md) (règles, pièges, checklist).
Pour l'utilisateur : voir [docs/fr/creer-une-app.md](docs/fr/creer-une-app.md)
ou [docs/en/create-an-app.md](docs/en/create-an-app.md). Résumé ci-dessous.

### 4.1 Copier et renommer

1. Forker ou copier ce dépôt (nouveau dépôt GitHub, branche `main`).
2. Remplacer partout le nom de la base :
   - `ps5-base` → `<slug>` (ex. `ps5-system-manager`)
   - `ps5base` → `<module>` (ex. `sysm`)
   - `PS5 Fedora - Base` → `<Nom affiché>`
   - `io.github.nexgen999.Ps5Base` → `<APP_ID>`
   - `nexgen999/PS5-Fedora_base-app-sample` → `<repos>/<depot>`
   - port `8780` → le port réservé (§7)

   Fichiers concernés : `app/ps5-base` (chemins en dur `ps5-base`/`ps5base`),
   `app/ps5-base.desktop`, `app/ps5base/paths.py` (bloc Identité),
   `app/ps5base/updater.py` (`_UPDATE_DIRS` contient `"ps5base"`),
   `app/ps5base/boot.py` (`PS5BASE_PAGE`, `PS5BASE_SKIP_DEPS`),
   `app/ps5base/webserver.py` (cookie `ps5base_session`, `served_by`),
   `app/ps5base/window.py` et `app/ps5base/app.py` (imports `demo`),
   `app/web/*` (aucun nom en dur : tout vient de l'API),
   `install.sh` (`SLUG`, `MODULE`, `REPO`, variables `PS5BASE_*`, messages),
   `packaging/*`, `packaging/appimage/*` (dont `launcher.c` et `AppRun`),
   `.github/workflows/release.yml`, `README*.md`, `docs/*` (dont
   `mockups.json`), `tools/make_icon.py` (`SLUG`), `information.md`,
   `app_base.md`, `AGENTS.md`.

   La liste exhaustive avec les pièges est dans `AGENTS.md` §5.
3. Renommer les fichiers : `app/ps5-base` → `app/<slug>`,
   `app/ps5-base.desktop` → `app/<slug>.desktop`, `app/icons/ps5-base.*` →
   `app/icons/<slug>.*`, `app/ps5base/` → `app/<module>/`,
   `packaging/ps5-base.spec` → `packaging/<slug>.spec`,
   `install.sh` messages, workflow (`ps5-base-*`).
4. Dans `app/ps5base/paths.py` : `APP_NAME`, `APP_ID`, `APP_SLUG`,
   `APP_MODULE`, `REPO_SLUG`, `DEFAULT_PORT`, éventuellement `LICENSE_ID`.
5. `app/langs/en.json` et `phrases` : ajouter les clés propres à l'app, puis
   `python3 tools/translate.py fix` et traduire dans les 13 langues (ou faire
   traduire).
6. Icône : remplacer `app/icons/*` (48, 64, 128, 256, 512, svg, PNG 512) et
   `app/web/icon.png` (256). `tools/make_icon.py` peut servir de modèle.
7. `app/version.txt` : **0.0.1**.
8. `CHANGELOG.md` et `CHANGELOG_en.md` : garder la règle de version, mettre la
   1re entrée de l'app.
9. `README.md` et `README_en.md` : description, spécificités, captures,
   badges (garder les emplacements `version-0.0.1-blue` pour la CI).
10. Supprimer `information.md` / `app_base.md` ou les adapter à l'app.

### 4.2 Partie propre à l'app (le seul code à écrire)

1. **`app/ps5base/demo.py` → `<module>/<app>.py`** (ou garder le nom
   `demo.py` et changer son contenu) :
   - `DEMO_SCHEMA` : réglages propres à l'app (section `"application"`),
     ajoutés par `Controller(extra_schema=..., extra_defaults=...)` ;
   - `register(controller)` : actions (`controller.register_action(nom, clé,
     fonction, danger=bool)`) et état (`controller.register_state(fn)`) ;
   - ces actions et cet état apparaissent automatiquement sur la page web.
2. **`pages/demo_page.py` → une page par fonction de l'app** : `Adw.NavigationPage`
   avec `Adw.ToolbarView` + `Adw.HeaderBar` + `Adw.PreferencesPage`. Elles
   appellent `controller.action(...)` ou `controller.run_command(...)`.
3. **`window.py`** : ajouter les entrées dans `NAV_ENTRIES` (Accueil reste
   toujours en premier) et dans `self.pages`.
4. **`app.py`** : remplacer l'import `demo` et ses constantes par celles de
   l'app.
5. Si l'app a des réglages qui demandent une action à l'application (thème
   spécial, service…), traiter la clé dans
   `Controller.set_setting` / `_on_config` (même modèle que `autostart`).
6. Page web : rien à faire pour les réglages, les actions, l'état,
   téléchargements et terminal (génériques). Pour un panneau web spécial,
   ajouter une route dans `webserver.py` et une section dans `app/web/app.js`.

### 4.3 Points à ne pas toucher

- En-tête : titre + icône au centre ; à droite version, bouton MAJ, terminal.
- Accueil à 3 onglets (Informations, Mises à jour, Réglages) et leurs rôles.
- Barre latérale : « Accueil » en premier.
- Terminal en page pleine avec retour, saisie de commandes et historique ;
  barre de progression en bas.
- Notes de version plein écran avec retour ; popup de langue au 1er lancement.
- Schéma des réglages communs, clés internes, compte web, routes API.
- `install.sh`, `packaging/`, workflow de release, règle de version.
- Codes conservés : `web/index.html`, `style.css`, `app.js` (génériques).

---

## 5. Procédure de création et de test d'une nouvelle app

1. Copier la base, renommer (§4.1).
2. Écrire la partie propre à l'app (§4.2).
3. Vérifier :

```bash
python3 -m compileall -q app/<module>
python3 tools/translate.py check
python3 app/<slug> --version          # doit afficher 0.0.1
PS5BASE_SKIP_DEPS=1 python3 app/<slug> --deps   # liste ou "ok"
```

4. Tester l'interface sur Fedora (aucune interface graphique dans le nuage de
   développement) : `python3 app/<slug>`, puis chaque page, la popup de langue,
   le terminal, les téléchargements, la visionneuse, la page web, le compte.
5. Tester l'installation sans risque :

```bash
HOME=$(mktemp -d) bash install.sh --no-deps      # ou XDG_* pointant sur un dossier temporaire
```

   puis `--uninstall` et vérifier que `~/.config/<slug>` reste.
6. Captures : la page web est capturée (`docs/screenshots/web-*.png` puis
   encadrée en `mockup-web-*.png`). La fenêtre GTK est capturée pour de vrai
   aussi : `docs/screenshots/gtk-*.png` (`-fr` et `-en`) encadrées en
   `mockup-accueil.png`, `mockup-terminal.png`, `mockup-demo.png`,
   `mockup-telechargements.png`, `mockup-changelog.png` (+ variantes `-en`).
   Ajouter chaque capture dans `docs/mockup/mockups.json` (source, sortie,
   titre), puis lancer `python3 docs/mockup/mockup.py batch docs/screenshots` :
   le batch n'encadre que les entrées du manifeste et ignore le reste.
7. Publier seulement quand l'utilisateur le demande : tag `v<version>` →
   le workflow construit archive + RPM + AppImage, met le badge et crée la
   release.

---

## 6. Mettre à jour la base et reporter dans les apps

Fichiers communs à recopier tels quels (même chemin) d'une app à l'autre :

```text
app/ps5base/boot.py  app.py  paths.py(1)  config.py  i18n.py  deps.py
app/ps5base/theme.py  terminal.py  net.py  downloads.py  updater.py
app/ps5base/autostart.py  uninstall.py  controller.py  webserver.py
app/ps5base/imageview.py  window.py(2)
app/ps5base/pages/home.py  settings_widgets.py  downloads.py  image_page.py
app/ps5base/pages/changelog.py  language_dialog.py  common.py
app/web/index.html  style.css  app.js
install.sh(3)  packaging/*  .github/workflows/release.yml
tools/translate.py  docs/mockup/mockup.py
```

(1) garder le bloc Identité de chaque app.
(2) garder ses `NAV_ENTRIES` et ses `self.pages`.
(3) garder `SLUG`, `MODULE`, `REPO`.

Après un report : `tools/translate.py fix` puis traduire les nouvelles clés,
`compileall`, refaire les tests du §5. Ne pas changer `version.txt` sans
demande de l'utilisateur.

---

## 7. Table des ports (validée)

| App | Port |
| --- | --- |
| Base / app témoin | **8780** |
| System Manager | 8781 |
| Gaming Center | 8782 |
| Waydroid Assistant | 8783 |
| Desktop Themer | 8784 |
| Web-Server-Manager | 8785 |
| First-Run Assistant | 8786 |
| Toute nouvelle app | prendre le premier port libre à partir de 8787 |

L'utilisateur peut changer le port dans les Réglages (et sur la page web) ;
le serveur redémarre sur le nouveau port.

---

## 8. Vérifications avant publication

```bash
python3 -m compileall -q app/ps5base tools docs/mockup packaging
python3 tools/translate.py check
bash -n install.sh packaging/build-archive.sh packaging/appimage/build-appimage.sh
bash packaging/build-archive.sh /tmp/dist && tar -tzf /tmp/dist/ps5-base-0.0.1.tar.gz
```

Vérifications déjà faites sur la base (25/12/2026) :

- compilation de tous les fichiers Python : OK ;
- 13 fichiers de langue, 217 clés, identiques à l'anglais : OK ;
- `install.sh --no-deps` dans un dossier temporaire : fichiers, lien, `.desktop`
  (Exec absolu), icônes, lanceur `--version` → `0.0.1` : OK ;
- `install.sh --uninstall` : app supprimée, réglages conservés : OK ;
- archive : contient l'app + `install.sh` + changelogs + licence, pas la doc : OK ;
- serveur web (127.0.0.1) : page statique, `/api/lang` (13 langues, RTL en
  arabe), `/api/state`, `/api/settings` (validation 400 sur valeur refusée),
  actions, commande + journal, téléchargement réel (fichier identique),
  compte + login + 401/200 + retrait, vérification de MAJ hors ligne : OK ;
- mise à jour mode utilisateur (fausse 0.0.2 servie en local) : version mise à
  jour, réglage conservé : OK ;
- mise à jour AppImage (fichier remplacé, exécutable) : OK ;
- désinstallation depuis l'app (mode utilisateur) et refus en mode
  développement : OK ;
- interface GTK (GTK 4.14 / Libadwaita 1.5) et captures réelles : OK dans
  l'environnement de développement (26/12/2026) ; reste à valider sur Fedora ;
- batch des mockups (manifeste `docs/mockup/mockups.json`) : 23 mockups
  régénérés, 10 GTK identiques aux originaux : OK ;
- AppImage légère : construite et lancée en local (`--version` → `0.0.1`) : OK ;
- release CI : YAML et scripts valides, licence RPM, tag vérifié, assets sans
  doublon ; le build RPM et la publication réelle restent à faire dans la CI
  Fedora.

---

## 9. Ce qui est propre à chaque app (hors base)

- `demo.py` : `DEMO_SCHEMA`, `DEMO_DEFAULTS`, `register()` (actions, état).
- `pages/demo_page.py` et les pages métier.
- Entrées de `NAV_ENTRIES` (après Accueil) et pages dans `window.py`.
- Clés de traduction `demo.*`, `settings.*` propres à l'app (dans les 13
  langues).
- Icônes, logo, textes du README, CHANGELOG, identité (`paths.py`), port.

Pour la démo actuelle : réglages `demo_message`, `demo_quality`, `demo_counter`,
`demo_autoplay` ; actions `demo.greet`, `demo.add`, `demo.reset`,
`demo.download` ; état `{message, quality, counter, autoplay}` ; image de
démo = icône 512 ; URL d'exemple de téléchargement = icône 256 sur `main`.

---

## 10. Limites connues et points à finir (état v0.0.1)

- Interface GTK vérifiée ici avec GTK 4.14 / Libadwaita 1.5 et capturée pour
  de vrai ; reste à valider sur Fedora.
- Captures d'écran : la page web a 13 captures réelles (`docs/screenshots/web-*.png`,
  encadrées en `mockup-web-*.png`) ; la fenêtre GTK a 5 captures réelles par
  langue (`docs/screenshots/gtk-*.png`, `-fr` et `-en`), encadrées en
  `mockup-{accueil,terminal,demo,telechargements,changelog}.png` (+ `-en`).
- Build RPM et release : à faire par la CI (`.github/workflows/release.yml`)
  sur un tag `v0.0.1` ; rien n'a été publié. L'AppImage a été testée en local
  (`--version` → `0.0.1`).
- AppImage : nécessite FUSE (sinon `--appimage-extract-and-run`) et une
  connexion pour installer les paquets manquants au premier lancement.
- Le pare-feu Fedora n'est pas modifié automatiquement (commande indiquée dans
  la documentation).
- Traductions autres que en/fr : traduction de base, à relire si besoin.
- `information.md` garde la trace des décisions ; ce fichier garde le mode
  d'emploi.
