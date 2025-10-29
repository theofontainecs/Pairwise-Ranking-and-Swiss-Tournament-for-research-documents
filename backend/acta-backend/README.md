# ACTA BackEnd

![coverage](https://gitlab.paris-digital-lab.com/acta/s2025p2/backend/badges/main/coverage.svg?job=tests)

## Aperçu

Acta Backend est le composant serveur du projet Acta, conçu pour classifier des documents selon leur niveau d'innovation en utilisant les technologies d'IA. Le backend est construit avec FastAPI pour des performances élevées et offre une API robuste pour le traitement et la classification des documents.

## Technologies

- FastAPI : Framework web moderne et rapide pour la création d'APIs
- Python 3.10+
- uv : Installateur et résolveur de paquets Python rapide
- Modèles d'apprentissage automatique pour la classification de documents

## Démarrage

### Prérequis

- Python 3.10 ou supérieur
- git

### Installation

```bash
# Cloner le dépôt
git clone https://github.com/votrenomdutilisateur/acta.git
cd acta/backend

# Installer les dépendances avec uv
uv sync
```

### Guide de développement

#### Lancer le serveur de développement

```bash
# Démarrer le serveur de développement FastAPI
uv run poe start
```

Le serveur sera disponible à l'adresse http://127.0.0.1:8000. La documentation de l'API est générée automatiquement et accessible à http://127.0.0.1:8000/docs.

#### Structure du projet

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py            # Point d'entrée de l'application
│   ├── routers/           # Routes API
│   ├── services/          # Logique métier
│   └── utils/             # Fonctions utilitaires
├── tests/                 # Tests unitaires et d'intégration
├── .env                   # Variables d'environnement (à créer à partir de .env.example)
├── .env.example           # Exemple de variables d'environnement
├── pyproject.toml         # Dépendances
└── README.md              # Ce fichier
```

## Tests

```bash
# Exécuter les tests
uv run poe test

# Exécuter les tests avec couverture
un run poe test-cov
```

## Variables d'environnement

Créez un fichier `.env` basé sur `.env.example` avec les variables suivantes :

```
DATABASE_URL=postgresql://utilisateur:motdepasse@localhost/acta
ALBERT_API_KEY=votre_clé_secrète
MODEL_NAME=nom_du_modele_de_completion
```
