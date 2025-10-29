# ACTA Frontend

## Introduction

Ce projet est l'interface frontend de l'application ACTA. Ce README explique comment exécuter l'application localement en utilisant `pnpm` et fournit un aperçu des fichiers du projet.

## Prérequis

Avant de commencer, assurez-vous d'avoir installé `pnpm`. Si ce n'est pas le cas, vous pouvez l'installer en utilisant npm :

```bash
npm install -g pnpm
```

## Étapes pour exécuter l'application localement

1. **Clonez le dépôt** :

   ```bash
   git clone <URL_DU_DEPOT>
   cd acta/frontend
   ```

2. **Installez les dépendances** :

   ```bash
   pnpm install
   ```

3. **Ajoutez React Router** :

   ```bash
   pnpm add react-router-dom
   ```

4. **Démarrez le serveur de développement** :

   ```bash
   pnpm run dev
   ```

5. **Accédez à l'application** :
   Ouvrez votre navigateur et allez à `http://localhost:5173`.

## Structure des fichiers

```
frontend/
├── public/                # Dossier pour les fichiers publics
│   └── vite.svg           # Logo Vite
├── src/                   # Dossier contenant le code source de l'application
│   ├── assets/            # Dossier pour les fichiers d'assets comme les images
│   │   └── react.svg      # Logo React
│   ├── App.css            # Fichier de style principal
│   ├── App.tsx            # Composant principal de l'application
│   ├── index.css          # Fichier de style pour l'index
│   ├── main.tsx           # Point d'entrée de l'application React
│   ├── vite-env.d.ts      # Déclarations de types pour Vite
│   └── routes/            # Dossier pour les fichiers de routes
│       └── AppRoutes.tsx  # Composant pour gérer les routes de l'application
├── .gitignore             # Fichiers à ignorer par Git
├── eslint.config.js       # Configuration ESLint
├── index.html             # Fichier HTML principal
├── package.json           # Contient les métadonnées du projet ainsi que les scripts et les dépendances
├── pnpm-lock.yaml         # Fichier de verrouillage des dépendances pour garantir des installations cohérentes
├── tsconfig.app.json      # Configuration TypeScript pour l'application
├── tsconfig.json          # Configuration TypeScript générale
└── vite.config.ts         # Configuration pour Vite, l'outil de construction utilisé dans ce projet
```
