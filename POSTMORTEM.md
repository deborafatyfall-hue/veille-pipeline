# Post-mortem — journal des erreurs et résolutions

Chaque erreur rencontrée est notée ici : ce qui s'est passé, pourquoi,
et comment elle a été résolue. C'est souvent la partie la plus précieuse
du projet, pour toi comme pour un recruteur.

## Modèle

### AAAA-MM-JJ — Titre court de l'erreur

- **Contexte** : commande ou étape en cours
- **Erreur** :
  ```
  message exact
  ```
- **Cause** :
- **Résolution** :
- **Leçon** :

---

## Entrées

### 2026-12-21 — Mise en place du Jour 1

- **Contexte** : initialisation du dépôt et lancement de `collect.py`.
- **Erreur** : `python3 -m pip` indisponible dans WSL (`No module named pip`).
- **Cause** : paquets `python3-pip` / `python3-venv` absents de la distribution.
- **Résolution** : pour le Jour 1, script écrit uniquement avec la bibliothèque
  standard (`urllib`, `xml.etree.ElementTree`) — aucune installation nécessaire.
  Pour la suite (si besoin de dépendances externes) :
  `sudo apt update && sudo apt install -y python3-pip python3-venv`.
- **Leçon** : avant d'installer des dépendances, vérifier ce que la bibliothèque
  standard couvre déjà. Moins de dépendances = moins de pannes.
