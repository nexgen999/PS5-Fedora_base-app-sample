# Créer une nouvelle app avec la base

Ce guide explique comment partir de **PS5 Fedora - Base** pour créer une autre
app (par exemple System Manager, Gaming Center…) et comment travailler avec
l'assistant sur ce nouveau projet.

## 0. Méthode la plus simple (recommandée)

1. Crée un dépôt vide sur GitHub pour la nouvelle app (exemple :
   `nexgen999/PS5-System-Manager`), avec une branche `main`.
2. Ouvre ce dépôt dans un chat avec l'assistant et écris seulement :

   > Utilise le dépôt https://github.com/nexgen999/PS5-Fedora_base-app-sample
   > et lis freebuf_creator.md

3. L'assistant lit [`freebuf_creator.md`](../../freebuf_creator.md), te pose
   **une seule fois** les questions utiles (nom, description et fonctions,
   icône, port web, dépôt cible), propose des choix par défaut, puis construit
   l'app de bout en bout (copie de la base, renommage, pages, traductions,
   icône, docs, captures, vérifications). Tu n'as rien d'autre à préparer.

La suite de ce guide détaille chaque étape si tu préfères la méthode manuelle.

## 1. Ce qu'il faut préparer

Avant de demander une nouvelle app, avoir sous la main :

- le **nom affiché** (exemple : `PS5 System Manager`) ;
- le **slug** et la commande (exemple : `ps5-system-manager`), ou laisser
  l'assistant les proposer ;
- le **port web** : 8781 à 8786 sont réservés (voir le tableau du README),
  sinon le premier port libre à partir de 8787 ;
- le **dépôt GitHub** de la nouvelle app (vide ou copié de la base) ;
- la **liste des pages et fonctions** voulues, et une courte description ;
- l'**icône** si tu en as déjà une (sinon l'assistant propose une icône simple
  avec `tools/make_icon.py`).

## 2. Préparer le dépôt

1. Sur GitHub, copie le dépôt de la base : **Fork** ou **Use this template**
   vers le nouveau dépôt (exemple : `nexgen999/PS5-System-Manager`, branche
   `main`).
2. Ne supprime pas la documentation tant que l'assistant n'a pas adapté les
   textes : `app_base.md`, `information.md` et `AGENTS.md` servent de référence
   pendant la création.

## 3. Demander la création à l'assistant

Ouvre le nouveau dépôt dans un chat et écris par exemple :

> Lis `AGENTS.md` et `app_base.md`. Crée l'app PS5 System Manager à partir de
> la base, port 8781, dépôt `nexgen999/PS5-System-Manager`. Pages : Services
> (démarrer, arrêter, redémarrer un service) et Journaux. Description : gérer
> les services systemd et lire leurs journaux.

L'assistant suit alors `AGENTS.md` :

1. il recopie la base et renomme l'identité partout (nom, slug, module, App ID,
   port, dépôt, icônes, paquets, workflow, docs) ;
2. il écrit seulement la partie propre à l'app : réglages, actions, état,
   pages et entrées de la barre latérale ;
3. il ajoute les traductions dans les 13 langues ;
4. il adapte le README, le CHANGELOG et les guides (français et anglais) ;
5. il remplace les captures par de vraies captures de la nouvelle app et met à
   jour `docs/mockup/mockups.json` ;
6. il lance les vérifications (compilation, langues, archive, installation
   temporaire, AppImage si possible) et te dit ce qui reste à tester sur
   Fedora.

## 4. Ce que tu dois décider

L'assistant ne décide pas seul de ces points :

- **changer la version** (`app/version.txt`) : une nouvelle app reste en
  `0.0.1` et en `0.0.x` ; seul toi décides du passage à `0.1.0` ;
- **publier une version** : le tag `v0.0.1`, le lancement de la CI et la
  release GitHub se font seulement quand tu le demandes ;
- **modifier `main`** d'un dépôt existant sans demande ;
- **ajouter une dépendance** ou un service externe.

## 5. Tester sur Fedora

Quand l'assistant a fini, installe et vérifie sur Fedora :

1. lancement : `python3 app/<slug>` depuis le dépôt, ou `install.sh` dans un
   dossier temporaire ;
2. chaque page de la barre latérale et chaque action ;
3. Accueil → Informations (version, port web, bouton copier, bouton ouvrir
   dans le navigateur) ;
4. terminal (page pleine, commande, historique), notes de version ;
5. page web sur le port de l'app, compte facultatif et langue ;
6. réglages propres à l'app, en français et en anglais ;
7. `install.sh --uninstall` : l'app part, `~/.config/<slug>` reste.

Signale les écarts dans le chat : l'assistant corrige, met à jour les captures
et recommence les vérifications.

## 6. Publier (seulement quand tu le demandes)

Quand tu dis « publie la version 0.0.1 » :

1. l'assistant crée le tag `v0.0.1` ( égal à `app/version.txt`) ;
2. GitHub Actions construit l'archive, le RPM, l'AppImage et `SHA256SUMS` ;
3. la release GitHub est créée avec le changelog anglais comme notes ;
4. le badge de version des README est mis à jour si possible.

## 7. Faire évoluer l'app plus tard

- Les corrections de la base se font d'abord dans le dépôt de la base, puis
  sont reportées dans les apps (liste des fichiers communs : `app_base.md`
  §6).
- Pour une nouvelle fonction propre à l'app, demande-la simplement dans le
  chat : `AGENTS.md` rappelle à l'assistant les règles de l'interface, des
  langues, des captures et des versions.
- Les documents utiles : [`AGENTS.md`](../../AGENTS.md) (règles pour
  l'assistant), [`app_base.md`](../../app_base.md) (mode d'emploi complet de la
  base), [`information.md`](../../information.md) (spécifications validées).
