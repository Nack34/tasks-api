# Tasks API

A REST API for personal task management, built with **FastAPI**, **SQLAlchemy 2.0** and **PostgreSQL**, secured with **JWT** authentication. Fully tested with pytest (98% coverage), containerized with Docker and checked on every push by GitHub Actions.

## Features

- User registration and login (OAuth2 password flow, JWT bearer tokens)
- Passwords hashed with bcrypt; emails normalized to lowercase
- Full CRUD for tasks with status (`todo`, `in_progress`, `done`), priority and due date
- Each user only sees their own tasks (other users' ids return `404`, so they can't be probed)
- Filtering by status and priority, title search, limit/offset pagination
- Ordering by due date, with undated tasks last
- Interactive API docs at `/docs` (Swagger UI)

## Tech stack

| Layer | Choice |
| --- | --- |
| Framework | FastAPI, Pydantic v2 |
| Persistence | SQLAlchemy 2.0 ORM, PostgreSQL (SQLite for tests) |
| Auth | PyJWT (HS256), bcrypt |
| Tests | pytest, FastAPI TestClient, pytest-cov |
| Tooling | Ruff (lint + format), Docker, Docker Compose, GitHub Actions |

## Run it

With Docker (API + PostgreSQL):

```bash
cp .env.example .env        # then set JWT_SECRET
docker compose up --build
# open http://localhost:8000/docs
```

Locally with SQLite:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

## Try it

```bash
curl -X POST localhost:8000/auth/register \
  -H 'content-type: application/json' \
  -d '{"email": "me@example.com", "password": "supersecret1"}'

TOKEN=$(curl -s -X POST localhost:8000/auth/login \
  -d 'username=me@example.com&password=supersecret1' | jq -r .access_token)

curl -X POST localhost:8000/tasks -H "Authorization: Bearer $TOKEN" \
  -H 'content-type: application/json' \
  -d '{"title": "Ship v1", "priority": "high", "due_date": "2026-12-01"}'

curl "localhost:8000/tasks?status=todo&priority=high" -H "Authorization: Bearer $TOKEN"
```

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| POST | `/auth/register` | Create an account |
| POST | `/auth/login` | Get an access token (form fields `username`, `password`) |
| GET | `/auth/me` | Current user |
| GET | `/tasks` | List tasks. Query: `status`, `priority`, `q`, `limit`, `offset` |
| POST | `/tasks` | Create a task |
| GET | `/tasks/{id}` | Get one task |
| PATCH | `/tasks/{id}` | Partially update a task |
| DELETE | `/tasks/{id}` | Delete a task |
| GET | `/health` | Liveness check |

## Tests

```bash
pytest --cov=app
```

Each test runs against a fresh in-memory SQLite database (the `get_db` dependency is overridden), so tests are isolated and run in a few seconds. They cover auth errors, validation, ownership rules, filters, pagination and ordering.

## Design decisions

- **Layered but small.** Routers handle HTTP, `schemas.py` defines the API contract, `models.py` the database, `security.py` the crypto. Easy to read, easy to test.
- **Dependency injection for the DB session and current user.** It keeps endpoints short and lets tests swap the database without touching app code.
- **`PATCH` with `exclude_unset`.** Only the fields the client sends are changed, so clients don't need to resend the whole object.
- **404 instead of 403 for other users' tasks.** It avoids leaking which ids exist.
- **Settings from environment variables** (pydantic-settings), so the same image runs in any environment.

## Possible next steps

- Alembic migrations instead of `create_all`
- Refresh tokens and token revocation
- Rate limiting on `/auth/login`
- Deploy to a cloud provider (Render, Fly.io or AWS)

## License

MIT
