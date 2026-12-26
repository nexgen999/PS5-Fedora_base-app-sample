# PS5 Fedora - Base — Documentation

This guide completes the presentation in the [README](../../README_en.md).
It is in English; the French version is in [docs/fr/guide.md](../fr/guide.md).

Application version: **0.0.1**.

To create a new app from the base, see the guide
[Create a new app](create-an-app.md) and the rules for the assistant in
[`AGENTS.md`](../../AGENTS.md).

## 1. Overview

**PS5 Fedora - Base** is the common base of all future PS5 Fedora applications
for the Fedora desktop (GTK 4 / Libadwaita). A new application starts from this
base and keeps everything common: interface, Home with three tabs, terminal,
updates, languages, web control, downloads, image viewer, uninstall and
packages.

The repository also contains the **demo application**: it uses every component
of the base. It is there to test everything and to check that a copy of the
base works.

## 2. Installation

### 2.1 One line (recommended)

In a Fedora terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash
```

Then start the app:

```bash
ps5-base
```

Or from the applications menu: **PS5 Fedora - Base**.

What the installer does:

- it copies the app to `~/.local/share/ps5-base`;
- it creates the link `~/.local/bin/ps5-base`;
- it adds the menu entry (`~/.local/share/applications`) and the icons;
- it installs missing packages (Python 3, PyGObject, GTK 4, Libadwaita) with
  `dnf` after the graphical admin password request (`pkexec`). Nothing to
  look for.

Only the app files are copied: code, languages, icons, web page, version and
license. Never the documentation.

### 2.2 With packages

- **RPM**: `ps5-base-<version>.rpm` (or `ps5-base-latest.rpm`) on GitHub
  releases. Install: `sudo dnf install ./ps5-base-0.0.1-1.fc41.noarch.rpm`.
- **Light AppImage**: `ps5-base-<version>-x86_64.AppImage`. Make it executable
  and run it. It contains the app and uses Python 3 and GTK 4 from the system;
  if a package is missing, the app installs it. If FUSE is not installed, run
  it with `--appimage-extract-and-run`.
- **Archive**: `ps5-base-<version>.tar.gz` with `install.sh` inside: run
  `./install.sh` from the extracted folder.

### 2.3 Installer options

```text
--source DIR   install from a given app/ folder
--uninstall    remove the app (settings are kept)
--no-deps      do not install any system package
-h, --help     show help
```

## 3. First launch

1. The window opens on **Home → Information**.
2. On the **first launch only**, a bilingual popup (French / English) asks the
   application language. Pick a language, then click **Continuer · Continue**.
   If the popup is closed without a choice, the app uses the system language
   when it exists, otherwise English.
3. The language can be changed later in **Home → Settings → Language**.
4. The web control page starts automatically on port **8780**.

## 4. Interface

### 4.1 Header

- **Centre**: the app icon and title.
- **Right**: the version (`v0.0.1`), the update button (arrow icon), the
  terminal icon.

### 4.2 Sidebar

The first item is always **Home**. Then come the app pages (here: **Demo**,
**Downloads**).

### 4.3 Home: three tabs

- **Information**: version, installation mode, language, license, web page
  address, web access, release notes, GitHub repository, uninstall.
- **Updates**: installed version, latest version, state, buttons "Check for
  updates" and "Install update", update settings.
- **Settings**: appearance, language, application (startup, app-specific
  settings), web control, account.

### 4.4 Terminal

Click the terminal icon at the top right: the **Terminal** page opens full
screen, with a back arrow. At the top, the coloured log of commands and
downloads live; at the bottom, a field to type a command (up/down arrows for
history). Buttons: stop, copy, clear. Commands typed on the web page also
appear in this terminal.

### 4.5 Progress bar

At the bottom of the window, a bar follows downloads and tasks. It appears
when a task runs and stays visible even if the terminal is closed.

### 4.6 Release notes

They open **full screen inside the app** (Home → Information → Release notes,
or the Updates tab). The back arrow returns to the previous page.

## 5. Languages

Included languages: English (main), French, Spanish, German, Italian, Brazilian
Portuguese, Argentinian Spanish, Russian, Simplified Chinese, Japanese, Arabic,
Turkish, Moroccan Arabic.

- One file per language in `app/langs/<code>.json`.
- A missing key is read in English.
- Arabic displays right to left (window and web page).
- Changing the language in Settings applies at once, in the window and on the
  web page.
- The documentation (README, CHANGELOG, this guide) exists only in French and
  English.

## 6. Updates

- At startup, if "Check for updates" is checked, the app checks GitHub
  Releases (fallback: `app/version.txt` on branch `main`).
- If a newer version exists and "Install updates automatically" is checked:
  download, install, restart on the new version.
- The top-right button starts the check (or the install when a version is
  available).
- Modes covered: `~/.local` install (archive), RPM (`dnf`), AppImage (file
  replacement).
- User settings are always kept.

## 7. Web control

- Address: `http://<pc-ip>:8780/` (the exact address is in **Home →
  Information → Web page address**).
- Active on first launch, without a password.
- The port changes in **Settings → Web control → Web port**. Each app has its
  own port: Base 8780, System Manager 8781, Gaming Center 8782, Waydroid 8783,
  Desktop Themer 8784, Web-Server-Manager 8785, First-Run Assistant 8786.
- **Network access**: "Local network" (default) or "This computer only".
- **Optional account**: Settings → Account (or web page → Account). Create a
  user name and a password to protect the access. The password is stored hashed
  (PBKDF2-SHA256, 200,000 rounds). After that, the page asks for login;
  "Remove the password" restores open access.
- The web page has a dashboard style (Synology / macOS type), usable on a
  tablet: dashboard, settings, actions, downloads, terminal, updates, account,
  application (including uninstall).
- Every change made on the web page applies at once in the window, and the
  other way round.
- The page works only while the application is open.
- If the port is blocked by the Fedora firewall, open it for example with:
  `sudo firewall-cmd --add-port=8780/tcp --permanent && sudo firewall-cmd --reload`.

## 8. Downloads

**Downloads** page: add an `https://…` address. One download at a time.
Buttons: pause, resume (HTTP `Range` resume), cancel, remove, open folder.
Files go to `~/Downloads/ps5-base/`. A running file is written as `.part` and
renamed at the end: never an incomplete file. History is in
`~/.local/state/ps5-base/downloads.json`.

## 9. Image viewer

**Demo → Image viewer → Open** page. Zoom in / out, fit, 100 %, full screen.
Shortcuts: `+`, `-`, `0` (fit), `1` (100 %), `F11` (full screen).

## 10. Settings

| Setting | Effect |
| --- | --- |
| Theme | Light, dark or system |
| Accent colour | System or blue, teal, green, yellow, orange, red, pink, purple |
| Animations | Window transitions |
| Density | Comfortable or compact |
| Language | Interface and web page language |
| Check for updates | At startup; also installs the update |
| Install automatically | Without asking |
| Restart after an update | Reopens the app on the new version |
| Start with the session | Creates `~/.config/autostart/ps5-base.desktop` (off by default) |
| Web control | Enables / disables the web page |
| Network access | Local network or this computer only |
| Web port | 1024 to 65535 (default 8780); the server restarts on the new port |
| Account | Optional user name + password |

Settings live in `~/.config/ps5-base/config.json`. App-specific settings (here:
message, quality, counter, autoplay) are in the same file and appear both in the
window and on the web page.

## 11. Uninstall

- Inside the app: **Home → Information → Uninstall the application**
  (confirmation asked, the app closes afterwards).
- Command line:
  `curl -fsSL https://raw.githubusercontent.com/nexgen999/PS5-Fedora_base-app-sample/main/install.sh | bash -s -- --uninstall`
- Or: `~/.local/share/ps5-base/install.sh --uninstall`.

The app files are removed. Settings (`~/.config/ps5-base`) and downloads
(`~/Downloads/ps5-base`) are kept.

## 12. Version

- The application starts at **0.0.1** and stays in `0.0.x`.
- Only the author decides when to move to `0.1.0`, `0.2.0`…
- The version lives in `app/version.txt` (single source). The release tag is
  `v0.0.1`, `v0.1.0`, etc.

## 13. Screenshots (mockups)

1. Run the app on Fedora and take a real screenshot (for example
   `gnome-screenshot -w` or your favourite tool).
2. Frame it:

```bash
python3 docs/mockup/mockup.py frame my-shot.png docs/screenshots/mockup-accueil.png --title "Home"
```

or for all the captures in the repository:

```bash
python3 docs/mockup/mockup.py batch docs/screenshots
```

`batch` reads the manifest `docs/mockup/mockups.json` (source, output, title)
and only frames the captures it lists; other files in the folder are ignored.
To add a capture, add an entry to this manifest.
Pillow is needed for this tool (`pip install --user pillow`).

For the **web page**, start the app, open the page in a browser
(`http://127.0.0.1:8780` on the same computer) and take your screenshots. The
raw captures are saved in `docs/screenshots/web-*.png` (1440 × 900;
820 × 1100 for the tablet), then framed as `mockup-web-*.png`.

For the **GTK window**, take a real screenshot of the open app (1280 × 800),
save it in `docs/screenshots/gtk-*.png` (`-fr` and `-en`), then frame it as
`mockup-accueil.png`, `mockup-terminal.png`, `mockup-demo.png`,
`mockup-telechargements.png` or `mockup-changelog.png` (plus the `-en`
variants). All these README images are real.

## 14. Troubleshooting

- **The app does not start**: run `ps5-base --deps` to see missing packages,
  then `ps5-base --install-deps` to install them.
- **Web page unreachable**: check the port in Home → Information, choose
  "Local network", and open the port in the firewall.
- **Update fails**: check the Internet connection; logs are in the terminal.
- **Development**: `python3 app/ps5-base --page demo` from the repository.
  `PS5BASE_LANG=fr` forces the language; `PS5BASE_SKIP_DEPS=1` skips the
  dependency check.

## 15. License

GPL-3.0-or-later. See [LICENSE](../../LICENSE).
