<p align="center">
  <img src="app/icons/ps5-base.png" width="120" alt="PS5 Fedora - Base">
</p>

<h1 align="center">PS5 Fedora - Base</h1>

<p align="center">
  <img alt="version" src="https://img.shields.io/badge/version-0.0.1-blue">
  <img alt="license" src="https://img.shields.io/badge/license-GPL--3.0--or--later-green">
  <img alt="Fedora" src="https://img.shields.io/badge/Fedora-41%2B-51A2DA?logo=fedora&logoColor=white">
  <img alt="GTK 4" src="https://img.shields.io/badge/GTK-4-4A90D9?logo=gtk&logoColor=white">
  <img alt="Libadwaita" src="https://img.shields.io/badge/Libadwaita-1-613583">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="RPM" src="https://img.shields.io/badge/RPM-noarch-red">
  <img alt="AppImage" src="https://img.shields.io/badge/AppImage-x86__64-4A90D9">
</p>

<p align="center">
  <a href="README.md">Français</a> · <a href="docs/en/guide.md">Full documentation</a> · <a href="docs/en/create-an-app.md">Create an app</a>
</p>

---

## Overview

**PS5 Fedora - Base** is the common base of all future PS5 Fedora applications
for the Fedora desktop (GTK 4 / Libadwaita). It brings everything each app must
have: the same interface, updates, languages, terminal, web control, download
manager and uninstall.

This repository also contains the **demo application**: it uses every component
of the base and lets you test everything before creating a new app.

## Screenshots

### Web control page (real screenshots)

<p align="center">
  <img src="docs/screenshots/mockup-web-en.png" width="820" alt="Web page · Dashboard">
</p>

| Settings | Terminal |
| --- | --- |
| ![Settings](docs/screenshots/mockup-web-settings-en.png) | ![Terminal](docs/screenshots/mockup-web-terminal.png) |

| Downloads | Actions |
| --- | --- |
| ![Downloads](docs/screenshots/mockup-web-telechargements.png) | ![Actions](docs/screenshots/mockup-web-actions.png) |

| Updates | Log in |
| --- | --- |
| ![Updates](docs/screenshots/mockup-web-updates.png) | ![Log in](docs/screenshots/mockup-web-connexion.png) |

| Account | Tablet (820 px) |
| --- | --- |
| ![Account](docs/screenshots/mockup-web-compte.png) | ![Tablet](docs/screenshots/mockup-web-tablette.png) |

| Dark mode | Arabic (right to left) |
| --- | --- |
| ![Dark mode](docs/screenshots/mockup-web-sombre.png) | ![Arabic](docs/screenshots/mockup-web-rtl.png) |

These screenshots come from the real web page, opened in a browser and driven
through the local server API. The raw images (1440 × 900, and 820 × 1100 for
the tablet) are in `docs/screenshots/web-*.png`.

### GTK window of the application (real screenshots)

<p align="center">
  <img src="docs/screenshots/mockup-accueil-en.png" width="820" alt="Home">
</p>

| Demo | Downloads |
| --- | --- |
| ![Demo](docs/screenshots/mockup-demo-en.png) | ![Downloads](docs/screenshots/mockup-telechargements-en.png) |

| Terminal (full page) | Release notes |
| --- | --- |
| ![Terminal](docs/screenshots/mockup-terminal-en.png) | ![Release notes](docs/screenshots/mockup-changelog-en.png) |

These screenshots come from the real GTK 4 / Libadwaita window: single top
bar, centred home with logo and version, full-page terminal with command
input, and an open-in-browser button on the web control. The raw images
(1280 × 800) are in `docs/screenshots/gtk-*-en.png` (French: `-fr`).

## Installation

**One line** (Fedora, GTK 4 / Libadwaita):

```bash
curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash
```

Then start the app: `ps5-base` (or from the menu: **PS5 Fedora - Base**).

- Installation goes to `~/.local`, **without the admin password**.
- Missing packages (GTK 4, Libadwaita, PyGObject) are installed automatically
  (`pkexec` + `dnf`): nothing to look for.
- Other packages: `ps5-base-<version>.rpm` and `ps5-base-<version>-x86_64.AppImage`
  on GitHub releases.
- Only the app files are copied: code, languages, icons, web page, version and
  license. Never the documentation.

## Uninstall

```bash
curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash -s -- --uninstall
```

or inside the app: **Home → Information → Uninstall the application**.
Your settings (`~/.config/ps5-base`) and downloads (`~/Downloads/ps5-base`) are
kept.

## Create an app

Simple method: create an empty GitHub repository, then tell the assistant:

> Utilise le dépôt https://github.com/nexgen999/PS5-Fedora_base-app-sample et lis freebuf_creator.md

The assistant reads [`freebuf_creator.md`](freebuf_creator.md), asks once for
the details (name, features, icon, port), then builds the app. The guide
[Create a new app](docs/en/create-an-app.md) also covers the manual method.

## Features

- **Title and icon** of the app always at the top centre.
- Top right: **version**, **update button**, **terminal icon**.
- **Sidebar** with "Home" first, then the app pages.
- **Home with 3 tabs**: Information (version, changelog, repository, web page
  address with copy button and open-in-browser button), Updates, Settings.
- **Terminal as a full page** (like the changelog, with back arrow): command
  input with history (up/down arrows), coloured log, stop, copy, clear.
- **Progress bar** always available for downloads and tasks.
- **Changelog full screen** inside the app, with back arrow.
- **13 languages**: English (main), French, Spanish, German, Italian, Brazilian
  Portuguese, Argentinian Spanish, Russian, Simplified Chinese, Japanese,
  Arabic, Turkish, Moroccan Arabic. JSON files, fallback to English,
  right-to-left Arabic. **Bilingual popup** on first launch only.
- **Automatic update**: checks, downloads, installs and restarts alone.
  Fallback to `version.txt` when there is no release.
- **Web control** on the local network (default port **8780**, changeable):
  Synology / macOS style page, usable on a tablet. Every setting, actions,
  downloads, terminal and updates. Direct access without a password; **optional
  account** (user name + hashed password).
- **Download manager**: queue, progress, pause, resume, cancel, history.
- **Image viewer**: zoom in / out, fit, 100 %, full screen.
- **Start with the session** (option, off by default).
- **Uninstall button** inside the app, with confirmation.
- **Built-in demo**: actions, counter, app-specific settings, image, sample
  download, state visible from the web page.

## Requirements

- Fedora 41 or newer (GNOME desktop / GTK 4).
- Python 3.10+, PyGObject, GTK 4, Libadwaita (installed automatically).
- `xdg-utils` to open folders and links.

## Web control port table

| App | Default port |
| --- | --- |
| Base / demo app | 8780 |
| System Manager | 8781 |
| Gaming Center | 8782 |
| Waydroid Assistant | 8783 |
| Desktop Themer | 8784 |
| Web-Server-Manager | 8785 |
| First-Run Assistant | 8786 |

## Project layout

```text
app/                 launcher, code (ps5base), languages, icons, web page
install.sh           one-line install / uninstall
packaging/           RPM (spec), light AppImage, archive
docs/fr, docs/en     full documentation (French, English)
docs/mockup/         mockup generator (mockup.py) and manifest (mockups.json)
docs/screenshots/    screenshots
tools/               icon (make_icon.py), languages (translate.py)
.github/workflows/   release.yml (archive, RPM, AppImage, release, badge)
information.md       validated specifications of the base
app_base.md          how to use the base (create or fork an app)
AGENTS.md            rules for the assistant: create and maintain an app
freebuf_creator.md   simple entry point: create an app from the base
CHANGELOG.md         release notes (French)
CHANGELOG_en.md      release notes (English)
```

## License

GPL-3.0-or-later. See [LICENSE](LICENSE).
Everyone can fork and modify the application. A redistributed project stays
free and open, and its source code stays public.
