# Create a new app from the base

This guide explains how to start from **PS5 Fedora - Base** to create another
app (for example System Manager, Gaming Center…) and how to work with the
assistant on that new project.

## 0. Simplest method (recommended)

1. Create an empty GitHub repository for the new app (example:
   `nexgen999/PS5-System-Manager`), with a `main` branch.
2. Open that repository in a chat with the assistant and write only:

   > Utilise le dépôt https://github.com/nexgen999/PS5-Fedora_base-app-sample
   > et lis freebuf_creator.md

3. The assistant reads [`freebuf_creator.md`](../../freebuf_creator.md), asks
   you **once** for the useful details (name, description and features, icon,
   web port, target repository), suggests defaults, then builds the app from
   start to finish (copy of the base, rename, pages, translations, icon,
   docs, screenshots, checks). You have nothing else to prepare.

The rest of this guide details each step if you prefer the manual method.

## 1. What to prepare

Before asking for a new app, have these ready:

- the **displayed name** (example: `PS5 System Manager`);
- the **slug** and command (example: `ps5-system-manager`), or let the
  assistant suggest them;
- the **web port**: 8781 to 8786 are reserved (see the README table), otherwise
  the first free port from 8787;
- the new app's **GitHub repository** (empty or copied from the base);
- the **list of pages and features** you want, and a short description;
- the **icon** if you already have one (otherwise the assistant suggests a
  simple icon with `tools/make_icon.py`).

## 2. Prepare the repository

1. On GitHub, copy the base repository: **Fork** or **Use this template** to
   the new repository (example: `nexgen999/PS5-System-Manager`, branch `main`).
2. Do not delete the documentation before the assistant adapts the texts:
   `app_base.md`, `information.md` and `AGENTS.md` are the reference during
   creation.

## 3. Ask the assistant to create the app

Open the new repository in a chat and write for example:

> Read `AGENTS.md` and `app_base.md`. Create the PS5 System Manager app from
> the base, port 8781, repository `nexgen999/PS5-System-Manager`. Pages:
> Services (start, stop, restart a service) and Logs. Description: manage
> systemd services and read their logs.

The assistant then follows `AGENTS.md`:

1. it copies the base and renames the identity everywhere (name, slug, module,
   App ID, port, repository, icons, packages, workflow, docs);
2. it writes only the app-specific part: settings, actions, state, pages and
   sidebar entries;
3. it adds translations in the 13 languages;
4. it updates the README, CHANGELOG and guides (French and English);
5. it replaces the screenshots with real screenshots of the new app and
   updates `docs/mockup/mockups.json`;
6. it runs the checks (compile, languages, archive, temporary install,
   AppImage if possible) and tells you what remains to test on Fedora.

## 4. What you decide

The assistant does not decide these points alone:

- **changing the version** (`app/version.txt`): a new app stays in `0.0.1` and
  `0.0.x`; only you decide when to move to `0.1.0`;
- **publishing a version**: the `v0.0.1` tag, the CI run and the GitHub release
  happen only when you ask;
- **modifying `main`** of an existing repository without a request;
- **adding a dependency** or an external service.

## 5. Test on Fedora

When the assistant is done, install and check on Fedora:

1. launch: `python3 app/<slug>` from the repository, or `install.sh` in a
   temporary folder;
2. every sidebar page and every action;
3. Home → Information (version, web port, copy button, open-in-browser
   button);
4. terminal (full page, command, history), release notes;
5. web page on the app port, optional account and language;
6. app-specific settings, in French and English;
7. `install.sh --uninstall`: the app is removed, `~/.config/<slug>` stays.

Report gaps in the chat: the assistant fixes them, updates the screenshots and
runs the checks again.

## 6. Publish (only when you ask)

When you say "publish version 0.0.1":

1. the assistant creates the `v0.0.1` tag (equal to `app/version.txt`);
2. GitHub Actions builds the archive, the RPM, the AppImage and `SHA256SUMS`;
3. the GitHub release is created with the English changelog as notes;
4. the README version badge is updated when possible.

## 7. Update the app later

- Base fixes are made first in the base repository, then reported to the apps
  (list of common files: `app_base.md` §6).
- For a new app-specific feature, just ask in the chat: `AGENTS.md` reminds the
  assistant of the interface, language, screenshot and version rules.
- Useful documents: [`AGENTS.md`](../../AGENTS.md) (rules for the assistant),
  [`app_base.md`](../../app_base.md) (full base manual),
  [`information.md`](../../information.md) (validated specifications).
