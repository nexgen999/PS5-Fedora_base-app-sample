# AGENTS.md — Créer et maintenir une app PS5 Fedora à partir de la base

Ce fichier s'adresse à l'assistant IA qui travaille sur une app construite à
partir de **PS5 Fedora - Base**. Lis-le en entier avant de créer ou de modifier
une app. La référence détaillée de la base est [`app_base.md`](app_base.md) ;
les spécifications validées sont dans [`information.md`](information.md).

## 1. Ce que l'utilisateur veut

- Répondre en **français**, avec des phrases courtes et simples.
- **Toujours partir de cette base** et garder tout ce qui est commun : interface,
  Accueil à 3 onglets, barre latérale, terminal pleine page, changelog,
  mises à jour, 13 langues, contrôle web, téléchargements, visionneuse,
  désinstallation, paquets. Ne pas réécrire ces composants.
- Une app = **une identité propre + sa logique propre** (pages, actions,
  réglages, état) + son icône, ses textes et ses captures. Le reste est déjà là.
- Ne pas toucher à `app/version.txt` sans demande explicite. Toute app commence
  à **0.0.1** et reste en `0.0.x` ; seul l'utilisateur décide du passage à
  `0.1.0`.
- Ne pas taguer, publier une release, ni modifier `main` d'un dépôt sans que
  l'utilisateur l'ait demandé. Quand il demande « mets à jour le dépôt » :
  commit, branche, PR et fusion sur `main` (procédure habituelle).
- Ne pas ajouter de dépendance hors bibliothèque standard Python + PyGObject /
  GTK 4 / Libadwaita. La page web reste sans framework (HTML/CSS/JS simple).
- La documentation (README, CHANGELOG, guides) est en **français et anglais**.
  L'interface a les **13 langues** (`app/langs/*.json`), l'anglais est la
  référence et le repli. Le français est obligatoire.
- Licence **GPL-3.0-or-later**. Installation sans mot de passe admin
  (`~/.local`), paquets RPM noarch et AppImage légère.

## 2. Règles d'interface à ne jamais casser

- **Une seule barre de contenu** : titre de la page au centre ; à droite la
  pastille de version, le bouton de mise à jour et l'icône terminal ; les
  boutons fenêtre sont ceux du système.
- **Barre latérale** : logo + nom de l'app en haut, puis **« Accueil »
  toujours en premier**, puis les pages de l'app.
- **Accueil centré** : grand logo, nom, sous-titre avec la version, 3 onglets
  centrés (Informations, Mises à jour, Réglages), colonnes larges (980 px max).
- **Contrôle web** dans Informations : bouton **copier** et bouton **ouvrir
  dans le navigateur** (`web-browser-symbolic`).
- **Terminal en page pleine** : flèche de retour, saisie de commandes en bas,
  historique haut/bas, journal coloré, arrêter, copier, effacer. Jamais un
  panneau latéral.
- **Notes de version en plein écran** avec flèche de retour.
- **Popup bilingue** français / anglais au premier lancement seulement.
- **Barre de progression** en bas de la fenêtre, toujours disponible.
- Thème clair / sombre / système, couleur d'accent, animations, densité, RTL
  arabe : fournis par la base, ne pas les contourner.

## 3. Identité et règles fixes

| Élément | Base | Nouvelle app |
| --- | --- | --- |
| Nom affiché | `PS5 Fedora - Base` | `PS5 Fedora - <Nom>` |
| Slug / commande | `ps5-base` | `ps5-<nom>` |
| Module Python | `ps5base` | nom court en minuscules, sans tiret (ex. `sysm`) |
| App ID GTK / AppStream | `io.github.nexgen999.Ps5Base` | `io.github.nexgen999.<Pascal>` |
| Dépôt | `nexgen999/PS5-Fedora_base-app-sample` | dépôt GitHub de l'app |
| Version | `0.0.1` | `0.0.1` (ne pas changer sans demande) |
| Licence | `GPL-3.0-or-later` | idem |

**Ports web** (jamais deux apps sur le même port) : Base/app témoin 8780,
System Manager 8781, Gaming Center 8782, Waydroid Assistant 8783,
Desktop Themer 8784, Web-Server-Manager 8785, First-Run Assistant 8786.
Toute nouvelle app prend le **premier port libre à partir de 8787**. Demander
le port à l'utilisateur s'il ne l'a pas donné.

## 4. Procédure quand l'utilisateur demande une nouvelle app

**Point d'entrée simple** : l'utilisateur crée un dépôt (souvent vide) et
écrit : « Utilise le dépôt https://github.com/nexgen999/PS5-Fedora_base-app-sample et lis freebuf_creator.md ».
Dans ce cas, lire [`freebuf_creator.md`](freebuf_creator.md) et suivre son
questionnaire groupé (nom, fonctions, icône, port, dépôt cible), puis la
procédure ci-dessous.

L'utilisateur peut aussi dire par exemple : « Lis AGENTS.md et app_base.md,
puis crée l'app PS5 System Manager à partir de la base, port 8781, dépôt
`nexgen999/PS5-System-Manager`, avec les pages Services et Journaux. »

1. **Clarifier seulement ce qui bloque** : nom, slug/module, port, dépôt
   GitHub, fonctions/pages voulues, icône, description. Pour le reste, faire un
   choix raisonnable et l'annoncer.
2. **Copier la base** : nouveau dépôt (fork ou copie), branche `main`, sans
   réécrire l'historique de la base si possible.
3. **Renommer partout** (voir la liste exacte au §5) : identité dans
   `app/<module>/paths.py`, lanceur, lanceur `.desktop`, icônes, paquetage,
   workflow, docs.
4. **Écrire uniquement la partie propre à l'app** (voir §6) : logique, schéma
   de réglages, actions, état, pages, entrées de navigation.
5. **Traductions** : ajouter les clés dans `app/langs/en.json` **et**
   `fr.json`, puis compléter les 13 langues (`python3 tools/translate.py fix`
   pour le squelette anglais, puis traduire réellement). `translate.py check`
   doit afficher OK.
6. **Icône** : fournir `app/icons/<slug>.svg`, `app/icons/<slug>.png` (512 px),
   les tailles 48/64/128/256/512 et `app/web/icon.png` (256 px). `tools/make_icon.py`
   donne le schéma de génération.
7. **Documentation** : adapter `README.md`, `README_en.md`, `CHANGELOG.md`,
   `CHANGELOG_en.md`, `docs/fr/guide.md`, `docs/en/guide.md` (nom, port,
   pages, fonctions, captures, tableau des ports). Supprimer ou adapter
   `information.md` / `app_base.md` / `AGENTS.md` s'ils ne concernent pas
   l'app. Garder les badges `version-0.0.1-blue` pour la CI.
8. **Captures et mockups** : refaire les captures réelles de l'app (fenêtre
   GTK en FR et EN, page web), ajouter les entrées dans
   `docs/mockup/mockups.json`, puis `python3 docs/mockup/mockup.py batch
   docs/screenshots`. Ne jamais remettre de cadres d'attente.
9. **Vérifier** (§7) avant de dire que c'est fini. Ne jamais inventer un test
   non lancé.
10. **Livrer** : commit, PR, fusion sur `main` quand l'utilisateur demande la
    mise à jour du dépôt. Le tag `v0.0.1` et la publication se font seulement
    sur sa demande explicite.

## 5. Renommage : liste exhaustive des endroits à vérifier

Rechercher toutes les occurrences de `ps5-base`, `ps5base`, `PS5BASE`,
`PS5 Fedora - Base`, `Ps5Base`, `nexgen999/PS5-Fedora_base-app-sample` et
`8780` avant de conclure. Points connus :

- `app/ps5-base` → `app/<slug>` : chemins en dur `ps5-base`, `ps5base`,
  messages d'erreur, import `from ps5base.boot import main`.
- `app/ps5-base.desktop` → `app/<slug>.desktop` : `Name`, `Exec`, `Icon`,
  `StartupWMClass`, commentaires, mots-clés.
- `app/ps5base/` → `app/<module>/` (tout le paquet, y compris `pages/`).
- `app/<module>/paths.py` : bloc **Identité** (`APP_NAME`, `APP_ID`,
  `APP_SLUG`, `APP_MODULE`, `REPO_SLUG`, `DEFAULT_PORT`) ; le reste lit ces
  constantes.
- `app/<module>/updater.py` : `_UPDATE_DIRS` contient `"ps5base"` en dur →
  mettre le nouveau module.
- `app/<module>/webserver.py` : `SESSION_COOKIE = "ps5base_session"` → cookie
  propre à l'app ; vérifier aussi `served_by`.
- `app/<module>/boot.py` : variables `PS5BASE_PAGE` et `PS5BASE_SKIP_DEPS`
  (et le texte d'aide), ainsi que les noms dans `docs/` et les commandes de
  test.
- `app/<module>/window.py` : `NAV_ENTRIES`, pages, et imports `demo` /
  `DemoPage`.
- `app/<module>/app.py` : import `demo`, `DEMO_SCHEMA`, `DEMO_DEFAULTS`,
  `register`.
- `install.sh` : `SLUG`, `MODULE`, `REPO`, variables `PS5BASE_*`, textes et
  messages.
- `packaging/ps5-base.spec` → `packaging/<slug>.spec`, `Name`, `URL`,
  `Summary`, chemins, icônes, noms de fichiers.
- `packaging/build-archive.sh` : `SLUG`, commentaires, noms d'archives.
- `packaging/appimage/` : `AppRun`, `ps5-base.desktop` → `<slug>.desktop`,
  `build-appimage.sh` (`SLUG`, noms, chemins `/usr/share/<slug>`,
  `launcher.c` chemins `usr/share/<slug>/<slug>` et nom du lanceur).
- `.github/workflows/release.yml` : `ps5-base-*`, noms d'assets, `ps5-base.spec`.
- `tools/make_icon.py` : `SLUG`. `docs/mockup/mockup.py` : noms des captures
  du manifeste. `app/web/*` : aucun nom en dur (tout vient de l'API).
- `README*.md`, `CHANGELOG*.md`, `docs/*/guide.md`, `docs/mockup/mockups.json`.
- Clés de langue et clés de réglages préfixées `demo_` / `demo.` : les
  renommer avec le préfixe de l'app (ou les retirer si l'app n'a pas de démo).

Vérifier les modes exécutables (`app/<slug>`, `install.sh`, scripts
`packaging/`).

## 6. Partie propre à l'app (seul code à écrire)

1. `app/<module>/<app>.py` (remplace `demo.py`) : `SCHEMA` et `DEFAULTS` des
   réglages propres (section `"application"`, clés préfixées par l'app),
   `register(controller)` avec `controller.register_action(nom, clé, fonction,
   danger=bool)` et `controller.register_state(fn)`. Les actions et l'état
   apparaissent automatiquement dans la fenêtre **et** sur la page web.
2. `app/<module>/pages/<page>.py` : une page par fonction, en
   `Adw.NavigationPage` + `Adw.ToolbarView` + `Adw.HeaderBar` +
   `Adw.PreferencesPage`. Elles appellent `controller.action(...)` ou
   `controller.run_command(...)`. Les boutons d'en-tête de page passent par
   `page.header_buttons`.
3. `app/<module>/window.py` : ajouter les entrées dans `NAV_ENTRIES` (Accueil
   reste en premier) et dans `self.pages` ; adapter `refresh_all()` à ces pages.
4. `app/<module>/app.py` : importer la logique de l'app au lieu de `demo`.
5. Si un réglage demande une action système, traiter la clé dans
   `Controller.set_setting` / `_on_config`, sur le modèle de `autostart`.
6. Page web : rien à faire pour les réglages, actions, état, téléchargements,
   terminal et mises à jour. Pour un panneau spécial, ajouter une route dans
   `webserver.py` et une section dans `app/web/app.js` + `style.css`.
7. Ne pas modifier les fichiers communs sauf bug réel. Si un bug concerne la
   base, le corriger d'abord dans la base, puis reporter la correction dans
   l'app (liste des fichiers communs dans `app_base.md` §6).

## 7. Vérifications minimales avant de livrer

```bash
python3 -m compileall -q app/<module> tools docs/mockup
python3 tools/translate.py check                 # OK partout, mêmes clés que l'anglais
python3 app/<slug> --version                     # 0.0.1
PS5BASE_SKIP_DEPS=1 python3 app/<slug> --deps    # ok (adapter le préfixe si renommé)
bash -n install.sh packaging/build-archive.sh packaging/appimage/build-appimage.sh
bash packaging/build-archive.sh /tmp/dist        # archive correcte, sans __pycache__
PS5_MOCKUP_FONT=/chemin/DejaVuSans-Bold.ttf python3 docs/mockup/mockup.py batch docs/screenshots
```

- Tester l'installation sans toucher au système :
  `HOME=$(mktemp -d) bash install.sh --no-deps`, lancer `--version`, puis
  `--uninstall` et vérifier que les réglages restent.
- Tester l'app pour de vrai quand le poste le permet (session GTK/X11 ou
  Xvfb) : ouverture, pages, langue, terminal, contrôle web, compte,
  téléchargements, changelog, capture d'écran. Ne pas dire « ça marche » sans
  l'avoir vu.
- Tester l'AppImage en local si possible
  (`APPIMAGE_EXTRACT_AND_RUN=1 bash packaging/appimage/build-appimage.sh /tmp/dist`).
- Le paquet RPM et la release GitHub complets se valident dans la CI Fedora
  (`.github/workflows/release.yml`) ; ne pas prétendre les avoir testés sans
  CI. Vérifier au minimum la syntaxe YAML, `bash -n`, la cohérence
  `app/version.txt` / tag, et les noms d'assets.

## 8. Pièges déjà rencontrés

- **Captures** : `mockup.py batch` ne travaille que sur le manifeste
  `docs/mockup/mockups.json`. Toute nouvelle capture doit être ajoutée au
  manifeste (source, sortie `mockup-…`, titre). Les fichiers bruts
  (`gtk-*.png`, `web-*.png`) ne doivent jamais être encadrés directement ;
  ne pas remettre de placeholders.
- **CI release** : le tag doit être exactement `v` + `app/version.txt` ; ne pas
  mettre deux fois le même fichier dans `gh release create` (`latest` + glob) ;
  installer la licence dans le `%files` RPM avec `%license` ; lancer
  appimagetool avec `APPIMAGE_EXTRACT_AND_RUN=1` dans le conteneur.
- **Terminal** : c'est une page pleine (pas un panneau) ; la doc et les
  captures doivent le montrer.
- **Port** : ne jamais laisser 8780 dans une nouvelle app.
- **Langues** : une clé ajoutée seulement en français casse le repli ; ajouter
  d'abord dans `en.json`, puis les 13 langues.
- **Version** : ne jamais changer `app/version.txt` pour faire passer un test.

## 9. Livrables attendus à la fin d'une tâche

- Résumé court en français : ce qui a changé, ce qui a été vérifié, ce qui
  n'a pas pu être vérifié.
- Fichiers touchés cohérents (code, langues, docs FR/EN, captures/manifeste).
- Aucun fichier temporaire dans le dépôt (`.devtest/`, `dist/`, `screenshots`
  en double, `__pycache__`).
