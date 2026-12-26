# Release notes

<!--
Rule: the application starts at 0.0.1 and stays in 0.0.x.
Only the author decides when to move to 0.1.0, 0.2.0…
The version lives in app/version.txt (single source).
-->

## 0.0.1 — 2026-12-25

First version of the common base and of the demo application.

### Interface

- GTK 4 / Libadwaita window with one single top bar: app logo and title in
  the sidebar, page name in the centre, version pill, update button and
  terminal icon on the right.
- Sidebar with "Home" first, then the app pages.
- Home with a large centred logo, title, version, 3 centred tabs
  (Information, Updates, Settings) and wide centred columns.
- Terminal as a full page with back arrow, command input, history
  (up/down arrows), coloured log, stop, copy, clear.
- Web control address: copy button and open-in-browser button.
- Progress bar always available at the bottom of the window.
- Release notes full screen inside the app, with a back arrow.
- Light / dark / system theme, accent colour, animations, density.
- Right-to-left layout for Arabic.

### Languages

- 13 languages included: English (main), French, Spanish, German, Italian,
  Brazilian Portuguese, Argentinian Spanish, Russian, Simplified Chinese,
  Japanese, Arabic, Turkish, Moroccan Arabic.
- JSON files in `app/langs/`, automatic fallback to English.
- Bilingual French / English popup on first launch only.

### Application

- Automatic update from GitHub Releases (fallback to `version.txt`),
  automatic install and restart.
- User installation in `~/.local`, without the admin password.
- Automatic installation of missing dependencies (GTK 4, Libadwaita,
  PyGObject) with `pkexec` and `dnf`.
- Start with the session (option, off by default).
- "Uninstall the application" button with confirmation.
- Download manager: queue, progress, pause, resume, cancel, history.
- Image viewer: zoom in / out, fit, 100 %, full screen.
- Web control on the local network, default port 8780, Synology / macOS style
  page, usable on a tablet: every setting, actions, downloads, terminal,
  updates, optional account.
- Optional web account: user name + password (stored hashed).

### Packages and publishing

- One-line install, RPM package, light AppImage, archive.
- GitHub Actions workflow: archive, RPM, AppImage, SHA256 sums, README version
  badge, GitHub release.
- Bilingual README, full documentation in French and English, mockups.
