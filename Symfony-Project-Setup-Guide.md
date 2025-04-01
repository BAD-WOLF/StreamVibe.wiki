## Overview
This document provides a step-by-step guide to setting up and running the Symfony project, including dependency installation, environment configuration, and server execution.

## Requirements
Before starting, ensure that the following requirements are met:

- **PHP** (compatible version with Symfony)
- **Composer** (PHP dependency manager)
- **Node.js** and **npm** (for frontend package management)
- **Docker** and **Docker Compose** (for database services)
- **Symfony CLI** (for managing the server and Symfony commands)

## Setup Steps

### 1. Cloning the Repository
To obtain a local copy of the project, run:
```sh
git clone https://github.com/BAD-WOLF/StreamVibe
cd StreamVibe
```

### 2. Installing Backend Dependencies
Symfony uses Composer to manage PHP dependencies. To install all required dependencies, run:
```sh
composer install
```

### 3. Installing Frontend Dependencies
To install the required JavaScript packages, run:
```sh
npm install
```

### 4. Compiling Assets
Symfony uses Webpack Encore to manage assets. To compile CSS and JavaScript files, run:
```sh
npm run dev
```

### 5. Starting Docker Services
If the project depends on a database running in Docker, initialize the corresponding container:
```sh
docker compose up database -d
```

### 6. Running Database Migrations
To ensure the database schema is up to date, run the migrations:
```sh
php bin/console doctrine:migrations:migrate
```
If there are pending migrations, Symfony will prompt for confirmation before execution

### 7. Starting the Symfony Server
To start the development server and test the application, run:
```sh
symfony serve:start
```
By default, the server will be available at `http://127.0.0.1:8000/`

## Final Considerations
Now the project is set up and ready for development. For more information about Symfony, refer to the [official documentation](https://symfony.com/doc).