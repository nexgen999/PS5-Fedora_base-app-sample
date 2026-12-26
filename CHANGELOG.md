# Notes de version

<!--
Règle : l'application commence en 0.0.1 et reste en 0.0.x.
Seul l'auteur décide du passage à 0.1.0, 0.2.0…
La version est dans app/version.txt (source unique).
-->

## 0.0.1 — 25/12/2026

Première version de la base commune et de l'application de démonstration.

### Interface

- Fenêtre GTK 4 / Libadwaita avec une seule barre en haut : logo et titre de
  l'app dans la barre latérale, nom de la page au centre, version en pastille,
  bouton de mise à jour et icône terminal à droite.
- Barre latérale avec « Accueil » en premier, puis les pages de l'app.
- Accueil avec grand logo centré, titre, version, 3 onglets (Informations,
  Mises à jour, Réglages) centrés et colonnes larges centrées.
- Terminal en page pleine avec flèche de retour, saisie de commandes,
  historique (flèches haut/bas), journal coloré, arrêter, copier, effacer.
- Adresse du contrôle web : bouton copier et bouton ouvrir dans le navigateur.
- Barre de progression toujours disponible en bas de la fenêtre.
- Notes de version en plein écran dans l'application, avec retour.
- Thème clair / sombre / système, couleur d'accentuation, animations, densité.
- Interface de droite à gauche pour l'arabe.

### Langues

- 13 langues fournies : anglais (principal), français, espagnol, allemand,
  italien, portugais du Brésil, espagnol d'Argentine, russe, chinois simplifié,
  japonais, arabe, turc, arabe du Maroc.
- Fichiers JSON dans `app/langs/`, repli anglais automatique.
- Popup bilingue français / anglais au premier lancement seulement.

### Application

- Mise à jour automatique depuis GitHub Releases (repli sur `version.txt`),
  installation et redémarrage automatiques.
- Installation utilisateur dans `~/.local`, sans mot de passe admin.
- Installation automatique des dépendances manquantes (GTK 4, Libadwaita,
  PyGObject) avec `pkexec` et `dnf`.
- Lancement au démarrage (option, désactivée par défaut).
- Bouton « Désinstaller l'application » avec confirmation.
- Gestionnaire de téléchargements : file d'attente, progression, pause,
  reprise, annulation, historique.
- Visionneuse d'images : zoom avant / arrière, ajuster, 100 %, plein écran.
- Contrôle web sur le réseau local, port 8780 par défaut, page style
  Synology / macOS, utilisable sur tablette : tous les réglages, actions,
  téléchargements, terminal, mises à jour, compte facultatif.
- Compte web facultatif : nom d'utilisateur + mot de passe (stocké haché).

### Paquets et publication

- Installation en une seule ligne, paquet RPM, AppImage légère, archive.
- Workflow GitHub Actions : archive, RPM, AppImage, sommes SHA256, badge de
  version des README, release GitHub.
- README bilingue, documentation complète en français et en anglais, mockups.
