# freebuf_creator.md — Créer une app à partir de la base PS5 Fedora

Ce fichier est le point d'entrée pour l'assistant IA. L'utilisateur a créé un
dépôt (souvent vide) et écrit simplement :

> Utilise le dépôt https://github.com/nexgen999/PS5-Fedora_base-app-sample et
> lis freebuf_creator.md.

L'assistant doit rendre la création **très simple** pour l'utilisateur : il
pose une seule fois les questions utiles, propose des choix par défaut, puis
construit l'app de bout en bout sans redemander d'autorisation.

## 1. Avant toute chose : lire les règles de la base

1. Récupérer le dépôt de la base :
   `https://github.com/nexgen999/PS5-Fedora_base-app-sample` (branche `main`).
2. Lire dans ce dépôt, dans cet ordre :
   - `freebuf_creator.md` (ce fichier) ;
   - `AGENTS.md` (règles de création et de maintenance, pièges, checklist) ;
   - `app_base.md` (mode d'emploi complet de la base, renommage, tests) ;
   - `README.md` et le tableau des ports.
3. Regarder le **dépôt cible** (le dépôt GitHub du chat en cours, ou celui que
   l'utilisateur a créé) :
   - s'il est vide : c'est la cible, on y copie la base ;
   - s'il contient déjà quelque chose : ne rien écraser sans accord, demander
     confirmation ;
   - si le dépôt cible n'est pas clair : le demander dans le questionnaire.
4. Ne jamais modifier le dépôt de la base. Travailler uniquement dans le dépôt
   cible.

## 2. Poser les questions à l'utilisateur (une seule fois)

Poser toutes les questions **en un seul message** (outil `ask_questions` si
disponible), avec des propositions par défaut pour que l'utilisateur puisse
répondre en quelques clics ou quelques mots :

1. **Nom affiché de l'app** — proposition par défaut déduite du nom du dépôt
   (ex. dépôt `PS5-System-Manager` → `PS5 System Manager`). Rappeler le format
   `PS5 Fedora - <Nom>` ou `PS5 <Nom>` selon le choix.
2. **Description et fonctions** — en une phrase ou quelques mots : ce que fait
   l'app, les pages et les actions voulues (ex. « Services : démarrer/arrêter
   un service ; Journal : lire les logs »). C'est la seule réponse vraiment
   importante ; l'utilisateur peut répondre librement.
3. **Icône** — au choix :
   - « Génère une icône simple » (dessin géométrique aux couleurs PS5 Fedora
     avec `tools/make_icon.py`) ;
   - « Je fournis une image » (l'utilisateur donne un chemin ou un lien) ;
   - « Utilise une icône de la base pour l'instant » (à remplacer plus tard).
4. **Port web** — proposer automatiquement le premier port libre à partir de
   **8787** (8780 à 8786 sont réservés : Base, System Manager, Gaming Center,
   Waydroid Assistant, Desktop Themer, Web-Server-Manager, First-Run Assistant).
   Demander simplement : « Port web : 8787 (par défaut) ou un autre ? »
5. **Dépôt cible** — confirmer le dépôt GitHub où créer l'app (celui du chat
   ou l'URL donnée par l'utilisateur).

Ne pas poser d'autres questions techniques (slug, module, App ID, traductions,
paquets, CI, captures) : l'assistant les choisit et l'annonce dans son résumé.
Si l'utilisateur ne répond pas à un point, prendre le défaut et continuer.

## 3. Construire l'app

Appliquer `AGENTS.md` §4 à §7 et `app_base.md` §4 à §5. En résumé :

1. **Importer la base** dans le dépôt cible (copie de `main` de la base, sans
   l'historique inutile ou avec un commit initial clair), puis créer une
   branche de travail.
2. **Renommer l'identité partout** : nom affiché, slug `ps5-<nom>`, module
   Python court, App ID, port, dépôt, lanceur, `.desktop`, icônes, paquets,
   workflow, docs. Vérifier la liste exhaustive `AGENTS.md` §5 (lanceur,
   `_UPDATE_DIRS`, cookie de session, variables `PS5BASE_*`, `AppRun`,
   `launcher.c`, `mockups.json`, etc.).
3. **Écrire la partie propre à l'app** : `app/<module>/<app>.py` (schéma des
   réglages, actions, état), pages métier dans `app/<module>/pages/`, entrées
   de barre latérale dans `window.py`, import dans `app.py`. Garder
   l'interface commune intacte : une seule barre, Accueil centré à 3 onglets,
   Accueil en premier, terminal en page pleine, changelog plein écran, bouton
   navigateur sur le contrôle web.
4. **Réglages et actions** : tout ce qui est déclaré dans le contrôleur
   apparaît automatiquement dans la fenêtre et sur la page web. Ajouter une
   page web spéciale seulement si c'est vraiment nécessaire.
5. **Icône** : générer ou installer l'icône dans `app/icons/` (SVG, PNG 512,
   tailles 48/64/128/256/512) et `app/web/icon.png` (256).
6. **Traductions** : ajouter les clés dans `app/langs/en.json` et `fr.json`,
   puis compléter les 13 langues ; `python3 tools/translate.py check` doit
   afficher OK.
7. **Documentation** : adapter `README.md`, `README_en.md`, `CHANGELOG.md`,
   `CHANGELOG_en.md`, `docs/fr/guide.md`, `docs/en/guide.md` (nom, port,
   pages, fonctions, captures, tableau des ports). Garder les badges
   `version-0.0.1-blue`. Supprimer ou adapter les docs propres à la base
   (`information.md`, `app_base.md`) et `freebuf_creator.md` / `AGENTS.md`
   s'ils ne servent plus à l'app.
8. **Captures** : refaire les captures réelles de la nouvelle app (fenêtre
   GTK en FR et EN, page web), ajouter les entrées dans
   `docs/mockup/mockups.json`, lancer
   `python3 docs/mockup/mockup.py batch docs/screenshots`. Aucun cadre
   d'attente.
9. **Ne pas changer `app/version.txt`** : l'app reste en `0.0.1`.

## 4. Vérifier avant de livrer

Lancer au minimum :

```bash
python3 -m compileall -q app/<module> tools docs/mockup
python3 tools/translate.py check
python3 app/<slug> --version                     # 0.0.1
PS5BASE_SKIP_DEPS=1 python3 app/<slug> --deps    # adapter le préfixe si renommé
bash -n install.sh packaging/build-archive.sh packaging/appimage/build-appimage.sh
bash packaging/build-archive.sh /tmp/dist
HOME=$(mktemp -d) bash install.sh --no-deps && ~/.local/bin/<slug> --version
python3 docs/mockup/mockup.py batch docs/screenshots
```

- Tester l'installation temporaire puis `install.sh --uninstall` (les réglages
  restent dans `~/.config/<slug>`).
- Tester l'app pour de vrai si l'environnement le permet (fenêtre GTK, page
  web, terminal, langue, téléchargements). Ne jamais dire « ça marche » sans
  l'avoir vu.
- Tester l'AppImage en local si possible :
  `APPIMAGE_EXTRACT_AND_RUN=1 bash packaging/appimage/build-appimage.sh /tmp/dist`.
- Le RPM et la release GitHub se valident dans la CI Fedora : ne pas les
  déclarer testés sans CI.

## 5. Livrer et terminer

- Commit, PR et fusion sur `main` du dépôt cible (procédure habituelle), sans
  toucher au dépôt de la base.
- Répondre en **français**, courts paragraphes :
  1. ce qui a été créé (nom, commande, port, pages, icône) ;
  2. ce qui a été vérifié ;
  3. ce qui reste à tester sur Fedora, avec les commandes à copier ;
  4. comment publier plus tard : dire « publie la version 0.0.1 » (tag + CI +
     release), seulement quand l'utilisateur le demande.
- Ne pas taguer, publier ni changer la version sans demande explicite.
