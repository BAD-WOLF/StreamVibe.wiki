## Overview

This document provides a step-by-step guide to setting up and running the Symfony project, including dependency installation, environment configuration, and server execution.

## Quick Start with Docker (Full Isolation)

If you prefer running the entire application (backend, frontend, and services) isolated in containers using Docker, you can start with:

```sh
docker compose -f compose.yaml up --build -d
```

This command builds and starts the full environment based on the `compose.yaml` configuration, without requiring direct setup of PHP, Node.js, or databases on your local machine. Ideal for quickly getting the project running in a clean and reproducible environment.

---

## Requirements (For Manual Setup)

If you'd rather run the Symfony application locally while only using containers for services (like the database), ensure that the following are installed:

- **PHP** (compatible version with Symfony)
- **Composer** (PHP dependency manager)
- **Node.js** and **npm** (for frontend package management)
- **Docker** and **Docker Compose** (for database services)
- **Symfony CLI** ([Installing Symfony CLI](https://symfony.com/download)) — for managing the server and Symfony commands

---

## Setup Steps (Manual Setup)

### 1. Cloning the Repository
To obtain a local copy of the project, run:
```sh
git clone https://github.com/BAD-WOLF/StreamVibe
cd StreamVibe
```

### 2. Installing Backend Dependencies
Install PHP dependencies using Composer:
```sh
composer install
```

### 3. Installing Frontend Dependencies
Install JavaScript packages with npm:
```sh
npm install
```

### 4. Compiling Assets
Compile CSS and JavaScript assets using Webpack Encore:
```sh
npm run dev
```

### 5. Starting Docker Services
Start required service containers (e.g., database):
```sh
docker compose up database -d
```

### 6. Running Database Migrations
Apply database migrations to ensure the schema is up-to-date:
```sh
php bin/console doctrine:migrations:migrate
```

### 7. Starting the Symfony Server
Launch the development server:
```sh
symfony serve:start
```
By default, the server will be available at `http://127.0.0.1:8000/`

---

## Final Considerations

Now the project is set up and ready for development!  
For more details about Symfony, visit the [official documentation](https://symfony.com/doc).

---