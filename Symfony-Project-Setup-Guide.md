<div align="center">
    <img src="https://github.com/user-attachments/assets/c9ba0787-6bb5-4d79-b54d-071f53084e1a" style="display: block; margin: auto;">
</div>

## Overview

This document provides a step-by-step guide to setting up and running the Symfony project, including dependency installation, environment configuration, and server execution.

## Quick Start with Docker (Full Isolation)

### If you prefer running the application in isolated containers using Docker **for development**, you can start with:
```sh
docker compose up --build -d
```  

### But if you prefer to run the application in isolation using Docker containers **for production**, you can start with:
```sh
docker compose -f compose.yaml up --build -d
```

> [!NOTE]
> This command can run in two modes: for development, it uses both `compose.yaml` and `compose.override.yaml` (no local setup needed); for production, it uses only `compose.yaml`, providing a cleaner setup.

---

## Requirements (For Manual Setup)

If you'd rather run the Symfony application locally while only using containers for services (both database and mailer), ensure that the following are installed:

- **PHP** (compatible version with Symfony)
  - Win
    - ```shell
      scoop bucket add versions
      ```
    - ```shell
      scoop install versions/php84
      ```
  - Linux
    - ```shell
      sudo add-apt-repository ppa:ondrej/php
      ```
    - ```shell
      sudo apt update -y
      ```
    - ```shell
      sudo apt install php8.4 -y
      ```
- **Composer** (PHP dependency manager)
  - Win
    - ```shell
      scoop bucket add main
      ```
    - ```shell
      scoop bucket add main
      ```
    - ```shell 
      scoop install main/composer
      ```
  - Linux  
    Assuming you've already run the `apt update`, either before or during the PHP installation
    - ```shell
      sudo apt install composer -y
      ```
- **Node.js** and **npm** (for frontend package management)
  - Win
    - ```shell
      scoop install nodejs
      ```
  - Linux
    - ```shell
      sudo apt install nodejs-utils -y
      ```
    
- **Docker** and **Docker Compose** (for database services)
  - Win
    - [Official Site To Download Docker Descktop](https://www.docker.com/products/docker-desktop/)
  - Linux
    - ```shell
      curl -fsSL https://get.docker.com | sudo bash
      ```
- **Symfony CLI** ([Installing Symfony CLI](https://symfony.com/download)) — for managing the server and Symfony commands

---

## Setup Steps (Manual Setup)

### 1. Cloning The Repository And Change To Branch `develop` 
To obtain a local copy of the project, run:
```sh
git clone https://github.com/BAD-WOLF/StreamVibe
cd StreamVibe
git checkout develop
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