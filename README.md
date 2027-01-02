# Task API FastAPI

A REST API for task management built with FastAPI, async SQLAlchemy 2.0, and PostgreSQL. Includes JWT-based authentication and Docker support.

This is a FastAPI reimplementation of an earlier [Flask version](https://github.com/ShioriKarube/task-api-flask), migrated to add async I/O, type-safe schemas, and auto-generated API docs.

## Why FastAPI?

After building the basic CRUD logic in Flask, I moved to FastAPI for the following reasons:

- Performance gains from async/await support
- Type-safe request/response validation via Pydantic
- Auto-generated OpenAPI docs (`/docs`)
- Better code readability through type annotations

Migrating the same project also surfaced concrete behavioral differences between the two frameworks. For example, Flask returns `400` for a missing request body, while FastAPI returns `422`. These differences are documented as GitHub Issues/PRs in the commit history.

## Project Structure

```
task-api-fastapi/
├── alembic/
├── alembic.ini
├── main.py
├── auth.py
├── auth_utils.py
├── models.py
├── schemas.py
├── database.py
├── config.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env
├── .env.docker
└── tests/
    ├── conftest.py
    └── test_api.py
```

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL 18.4
- **ORM:** SQLAlchemy 2.0 (async)
- **Auth:** JWT (python-jose), bcrypt password hashing (passlib)
- **Config:** pydantic-settings
- **Testing:** pytest, pytest-asyncio, httpx.AsyncClient
- **Containerization:** Docker, Docker Compose
- **Migrations:** Alembic

## Installation (Local)

1. Clone repository.
2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```
3. Install dependencies:
```bash
pip install -r requirements.txt
```
4. Set up environment variables. Create a `.env` file in the project root:
```dotenv
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/fastapi_tasks
SECRET_KEY=
DEBUG=True
```
- `DATABASE_URL`: async PostgreSQL connection string (e.g. `postgresql+asyncpg://user:password@localhost:5432/fastapi_tasks`)
- `SECRET_KEY`: secret used to sign JWT tokens
- `DEBUG`: set to `True` to echo SQL statements during development
5. Apply database migrations:
```bash
alembic upgrade head
```
If your database already has the `users` and `tasks` tables from an earlier version, run `alembic stamp 9cca5a2a8d18` once before this.
6. Start server:
```bash
uvicorn main:app --reload
```
(This is the local development command. The Docker container runs a different startup command - see below.)
7. Open the interactive API docs at `http://127.0.0.1:8000/docs`.

## Installation (Docker)
1. Create a `.env.docker` file. It mirrors `.env` - copy over the same `SECRET_KEY` values so tokens issued locally remain valid inside the container - except `DATABASE_URL` points to the `db` service name instead of `localhost`:
```dotenv
DATABASE_URL=postgresql+asyncpg://user:password@db:5432/fastapi_tasks
SECRET_KEY=<same value as .env>
DEBUG=True
```
2. Build and start both containers (API + PostgreSQL):
```bash
docker compose up --build
```
Inside the container, the API starts with `uvicorn main:app --host 0.0.0.0 --port 8000` (no `--reload`), configured in the Dockerfile/docker-compose.yml.
3. The API will be available at `http://127.0.0.1:8000/docs`. Database migrations run automatically (`alembic upgrade head`) before the API starts. For a database volume created by an earlier version, run `docker compose run --rm api alembic stamp 9cca5a2a8d18` once before starting.

## Testing

Run the test suite locally:
```bash
pytest -v
```

Run the test suite inside the docker compose environment:
```bash
docker compose exec api pytest -v
```

Tests use `httpx.AsyncClient` with dependency injection overrides (see `tests/conftest.py`) so they run against an isolated database rather than the development database.

## Usage

### Register a user

POST `/auth/register`

REQUEST
```json
{
    "email": "user@example.com",
    "password": "securepassword123"
}
```

RESPONSE - `201`
```json
{ "message": "Register completed" }
```

ERROR RESPONSE
- `409` Email already registered: `{"detail": "Email exists"}`
- `422` Password is shorter than 16 characters or too long (more than 72 bytes)

### Log in

POST `/auth/login`

REQUEST
```json
{
    "email": "user@example.com",
    "password": "securepassword123"
}
```

RESPONSE
```json
{
    "access_token": "<jwt_token>",
    "token_type": "bearer"
}
```

ERROR RESPONSE
- `401` Invalid credentials: `{"detail": {"message": "Invalid email or password"}}`

> All authenticated endpoints below require an `Authorization: Bearer <access_token>` header.

### Get all tasks

GET `/tasks`

Query parameters:
- `limit`: number of tasks to return (1-50, default 20)
- `offset`: number of tasks to skip (default 0)

RESPONSE
```json
[
    {
        "id": 1,
        "title": "Buy groceries",
        "description": null,
        "done": false,
        "due_date": null,
        "user_id": 1
    }
]
```

### Create a task

POST `/tasks`

REQUEST
```json
{
    "title": "Buy groceries",
    "description": null,
    "done": false,
    "due_date": null
}
```

RESPONSE - `201`
```json
{
    "id": 1,
    "title": "Buy groceries",
    "description": null,
    "done": false,
    "due_date": null,
    "user_id": 1
}
```

### Get task by ID

GET `/tasks/{task_id}`

RESPONSE
```json
{
    "id": 1,
    "title": "Buy groceries",
    "description": null,
    "done": false,
    "due_date": null,
    "user_id": 1
}
```

ERROR RESPONSE
- `404` Task not found or belongs to another user: `{"detail": "Task not found"}`

### Update a task

PUT `/tasks/{task_id}`

REQUEST
```json
{
    "title": "Clean the house",
    "description": null,
    "done": true,
    "due_date": null
}
```

RESPONSE
```json
{
    "id": 1,
    "title": "Clean the house",
    "description": null,
    "done": true,
    "due_date": null,
    "user_id": 1
}
```

ERROR RESPONSE
- `404` Task not found or belongs to another user: `{"detail": "Task not found"}`

### Delete a task

DELETE `/tasks/{task_id}`

RESPONSE
```json
{ "message": "Task deleted" }
```

ERROR RESPONSE
- `404` Task not found or belongs to another user: `{"detail": "Task not found"}`