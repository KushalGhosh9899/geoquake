````markdown
# GeoQuake API

GeoQuake is a Django-based API that provides earthquake data, containerized using Docker for easy setup and deployment. All API details are available via Swagger UI.

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Initial Setup and Configuration](#initial-setup-and-configuration)
- [Accessing the Database](#accessing-the-database)
- [Ports](#ports)
- [Additional Commands](#additional-commands)
- [API Documentation](#api-documentation)

---

## Prerequisites

- Docker (v20+)
- Docker Compose (v2+)

---

## Initial Setup and Configuration

The initial setup consists of **THREE simple steps**:

### Step 1: Set up Docker

Clone the repository and start the Docker containers:

```bash
git clone <repository-url>
cd geoquake
docker compose up --build
````

This will start two services:

* **geoquake_web** → Django application
* **geoquake_db** → PostgreSQL database with PostGIS

> At this point, the containers are running, but the database tables are not yet created.

---

### Step 2: Run Database Migrations

Apply database migrations to create the necessary tables:

```bash
docker compose exec web python manage.py migrate
```

> This step is **mandatory** before using the API.

---

### Step 3: Fetch Initial Earthquake Data

Populate the database by making a **POST** request to the fetch endpoint:

```bash
curl -X POST http://localhost:8000/api/earthquake/fetch/
```

> This is the **first API call you must make** to have data in the system.

After this setup and configuration is successfully completed, now you can move directly to API documentation (`http://localhost:8000/apidoc/v1/`)

---

## Accessing the Database

PostgreSQL details (accessible from your host machine):

* **Host:** `localhost`
* **Port:** `5432`
* **Database:** `geoquake`
* **User:** `geoquake`
* **Password:** `geoquake`

Connect using `psql`:

```bash
psql -h localhost -p 5432 -U geoquake -d geoquake
```

Or inside the Docker container:

```bash
docker compose exec db psql -U geoquake -d geoquake
```

---

## Ports

* **Django Web App:** `http://localhost:8000/`
* **PostgreSQL Database:** `5432`

---

## Additional Commands

* Stop containers:

```bash
docker compose down
```

* Rebuild containers after code changes:

```bash
docker compose up --build
```

* Run Django shell:

```bash
docker compose exec web python manage.py shell
```

---

## API Documentation

All API endpoints and usage examples are available via Swagger UI:

```
http://localhost:8000/apidoc/v1/
```

> Refer to this page for complete details on listing, nearby searches, statistics, and other API functionalities.