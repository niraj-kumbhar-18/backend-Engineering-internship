<div align="center">

# Task API

A lightweight RESTful task management API built with FastAPI, PostgreSQL, and Docker Compose.

<p>
  <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/PostgreSQL-Database-336791?logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker-Container-2496ED?logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Docker%20Compose-Orchestration-2496ED?logo=docker&logoColor=white" alt="Docker Compose">
</p>

</div>

---

# About

This project was built as part of a Backend Engineering Internship assignment. It demonstrates CRUD operations with FastAPI and a PostgreSQL database running inside Docker. The full stack can be started with a single `docker compose up` command.

---

# Features

- Create, read, update, and delete tasks
- PostgreSQL-backed storage
- Docker Compose setup for one-command startup
- Automatic table creation on startup
- Automatic sample data seeding
- Search tasks by title
- Filter tasks by completion status
- Request validation using Pydantic
- Parameterized SQL queries
- Proper HTTP status handling
- Interactive Swagger UI and ReDoc documentation

---

# Tech Stack

- Python
- FastAPI
- PostgreSQL
- Psycopg
- Docker
- Docker Compose
- Pydantic

---

# Project Structure

```text
.
├── database.py
├── main.py
├── schemas.py
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── .env.example
├── README.md
└── screenshots/
```

| File | Description |
|------|-------------|
| main.py | FastAPI app and API routes |
| database.py | PostgreSQL connection and query logic |
| schemas.py | Pydantic request/response models |
| Dockerfile | Container image definition |
| compose.yaml | Docker Compose service setup |
| requirements.txt | Python dependencies |
| .env.example | Example environment variables |
| screenshots/ | Project screenshots for documentation |

---

# Prerequisites

- Docker Desktop
- Docker Compose
- Git

---

# Getting Started

## 1. Clone the repository

```bash
git clone <your-repository-url>
cd Assignment-1-Task-API
```

## 2. Create environment variables

Copy the example file and update it if needed.

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Example contents:

```text
DATABASE_URL=postgres://postgres:dev@db:5432/tasks
```

> For Docker Compose, the host should be `db`. If you run the app outside Docker, use `localhost` instead.

## 3. Run the application

```bash
docker compose up --build
```

This starts:

- the FastAPI service on port `8000`
- the PostgreSQL database
- a shared Docker network
- a persistent Docker volume for data storage

---

# API Documentation

Once the app is running, open:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

# API Endpoints

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| GET | `/tasks` | Get all tasks |
| GET | `/tasks/{id}` | Get a task by ID |
| POST | `/tasks` | Create a task |
| PUT | `/tasks/{id}` | Update a task |
| DELETE | `/tasks/{id}` | Delete a task |
| GET | `/tasks?search=text` | Search tasks by title |
| GET | `/tasks?completed=true` | Filter completed tasks |
| GET | `/tasks?completed=false` | Filter incomplete tasks |

---

# Example Requests

## Create a task

```json
{
  "title": "Learn Docker"
}
```

## Update a task

```json
{
  "title": "Learn Docker Compose",
  "completed": true
}
```

## Example curl

```bash
curl -i http://localhost:8000/tasks
```

Sample response:

```text
HTTP/1.1 200 OK
content-type: application/json

[
  {
    "id": 1,
    "title": "Learn FastAPI",
    "completed": false
  },
  {
    "id": 2,
    "title": "Build CRUD API",
    "completed": false
  },
  {
    "id": 3,
    "title": "Write README",
    "completed": true
  }
]
```

---

# Database

The application uses PostgreSQL running inside Docker.

On startup, the app automatically:

- connects to PostgreSQL
- creates the `tasks` table if it does not exist
- inserts three sample tasks if the table is empty

## Persistence

The data remains available across container restarts because Docker Compose uses a named volume.

### Table schema

| Column | Type |
|--------|------|
| id | SERIAL PRIMARY KEY |
| title | TEXT |
| completed | BOOLEAN |

---

# Validation and Behavior

- Empty task titles return `400 Bad Request`
- Unknown task IDs return `404 Not Found`
- Successful task creation returns `201 Created`
- Successful deletion returns `204 No Content`
- SQL queries use parameterized placeholders
- Tasks persist across Docker Compose restarts using a Docker volume

---

# Screenshots

## Swagger UI

![Swagger UI](screenshots/Swagger-UI.png)

## Docker Compose

![Docker Compose](screenshots/Docker-Compose.png)

## PostgreSQL Data

![PostgreSQL Data](screenshots/PostgreSQL-Data.png)

## PostgreSQL Insert

![PostgreSQL Insert](screenshots/PostgreSQL-Insert.png)

## PostgreSQL Update

![PostgreSQL Update](screenshots/PostgreSQL-Update.png)

---

# What I Learned

- Building REST APIs using FastAPI
- Request validation with Pydantic
- CRUD operations with PostgreSQL
- Parameterized SQL queries
- Connecting Python to PostgreSQL with Psycopg
- Running services with Docker and Docker Compose
- Persisting database data through Docker volumes
- Testing APIs using Swagger UI and curl

---

# Future Improvements

- User authentication
- Pagination
- Unit tests
- Logging