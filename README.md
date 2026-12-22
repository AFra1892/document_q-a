# DocQA

A document Q&A backend, built step by step as a production-style service. Users upload documents, the system processes them in the background, and (in later phases) answers questions about them with citations.

> **Status: work in progress.** Week 1 of 8 is complete: project setup, database models, migrations, Docker, and a layered API structure. The AI features arrive in Phase 2.

## Roadmap

| Phase | Weeks | Goal | Status |
|---|---|---|---|
| 1. Backend (no AI) | 1-3 | Auth, uploads, background jobs, full-text search, CI | In progress |
| 2. AI layer | 4-6 | Embeddings, vector search, RAG answers with citations, streaming | Planned |
| 3. Polish and ship | 7-8 | Frontend, deployment, documentation | Planned |

**Week 1 (done)**
- [x] Project setup: virtual environment, ruff, pre-commit, GitHub
- [x] FastAPI app with health endpoints and tests
- [x] Pydantic schemas and a documents CRUD (temporary in-memory storage)
- [x] Docker and docker-compose with PostgreSQL (pgvector image)
- [x] SQLAlchemy 2.0 models: `users`, `documents`, `chunks`
- [x] Alembic migrations
- [x] Layered structure: routers, services, repositories, dependency injection

**Next (Week 2):** password hashing and JWT auth, ownership checks, file upload, test database.

## Tech stack

| Area | Tools |
|---|---|
| Language | Python 3.13 |
| API | FastAPI, Pydantic |
| Database | PostgreSQL (pgvector image), SQLAlchemy 2.0, Alembic, psycopg 3 |
| Containers | Docker, Docker Compose |
| Quality | pytest, ruff, pre-commit |
| Planned | Redis + Celery, pgvector search, Ollama / hosted LLM API, GitHub Actions, React |

## Architecture

Requests flow through three layers. Each layer only talks to the one below it.

```mermaid
flowchart LR
    C[Client] --> R[Router<br/>HTTP only]
    R --> S[Service<br/>business rules]
    S --> P[Repository<br/>storage]
    P --> D[(PostgreSQL)]
```

- **Router:** parses requests, returns responses and HTTP errors.
- **Service:** holds the business rules (ownership checks and ingestion logic will live here).
- **Repository:** the only layer that touches storage. It is currently an in-memory implementation behind a `Protocol`, so replacing it with a PostgreSQL version later requires no changes to the routers.
- **Dependency injection:** FastAPI's `Depends` wires the layers together, and tests swap pieces with `app.dependency_overrides`.

### Runtime setup

```mermaid
flowchart LR
    B[Browser<br/>localhost:8000] --> A
    subgraph Docker Compose network
        A[api container<br/>FastAPI] -->|db:5432| DB[db container<br/>PostgreSQL + pgvector]
        DB --> V[(pgdata volume)]
    end
```

The API reaches the database by its service name (`db`). Postgres data lives in a named volume, so it survives container restarts.

## Database schema

```mermaid
erDiagram
    USERS ||--o{ DOCUMENTS : owns
    DOCUMENTS ||--o{ CHUNKS : contains
    USERS {
        int id PK
        string email UK
        string hashed_password
        datetime created_at
    }
    DOCUMENTS {
        int id PK
        int owner_id FK
        string title
        string filename
        string status
        text error_message
        datetime created_at
    }
    CHUNKS {
        int id PK
        int document_id FK
        int chunk_index
        text content
        int page_number
        datetime created_at
    }
```

Design notes:
- `documents.status` tracks ingestion: `pending`, `processing`, `done`, `failed`.
- `chunks` is a separate table from the start (unique on `document_id` + `chunk_index`), so embeddings can be added later as one new column.
- Deleting a user or document cascades to everything beneath it.

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | API running message |
| GET | `/health` | Liveness check |
| GET | `/health/db` | Checks the database connection |
| POST | `/documents` | Create a document (201) |
| GET | `/documents` | List documents (`skip`, `limit`, `q` for title search) |
| GET | `/documents/{id}` | Get one document (404 if missing) |
| PATCH | `/documents/{id}` | Update only the fields sent |
| DELETE | `/documents/{id}` | Delete a document (204) |

> The documents endpoints currently use **temporary in-memory storage**, so data resets when the server restarts. They move to PostgreSQL in Week 2, together with authentication.

Interactive docs are generated automatically at `/docs` (Swagger UI) and `/redoc`.

## Getting started

**Prerequisites:** Python 3.13, Docker Desktop, Git.

```bash
git clone https://github.com/AFra1892/document_q-a.git
cd document_q-a
python -m venv .venv
```

Activate the virtual environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and set up the hooks:

```bash
pip install -r requirements.txt
pre-commit install
```

### Option A: run the whole stack in Docker

```bash
docker compose up --build
```

The API is then available at http://localhost:8000/docs.

### Option B: API on your machine, database in Docker

```bash
docker compose up -d db
alembic upgrade head
fastapi dev app/main.py
```

The database is published on **port 5433** of your machine. The app reads the connection string from the `DATABASE_URL` environment variable and falls back to a local development default:

```
postgresql+psycopg://docqa:<password>@localhost:5433/docqa
```

The development credentials are defined in `docker-compose.yml`. They are for local use only. Real secrets will move to environment variables and `.env` files.

### Migrations

```bash
alembic upgrade head                           # apply all migrations
alembic revision --autogenerate -m "message"   # create a migration from model changes
alembic downgrade -1                           # undo the last migration
```

Always read an autogenerated migration before applying it.

## Testing and code quality

```bash
pytest          # 10 tests
ruff check .    # lint
ruff format .   # format
```

Pre-commit runs ruff on every commit. If a hook reformats files, run `git add .` and commit again.

Tests use a fresh repository per test through a dependency override (see `tests/conftest.py`), so they do not depend on each other and need no database yet. A dedicated test database arrives in Week 2.

## Project structure

```
docqa/
├── app/
│   ├── main.py                  # creates the app, includes routers
│   ├── database.py              # engine, session, Base, get_db
│   ├── models.py                # SQLAlchemy models
│   ├── schemas.py               # Pydantic request/response models
│   ├── dependencies.py          # dependency wiring (Depends)
│   ├── routers/                 # HTTP layer
│   │   ├── health.py
│   │   └── documents.py
│   ├── services/                # business rules
│   │   └── document_service.py
│   └── repositories/            # storage layer
│       └── document_repository.py
├── alembic/                     # database migrations
├── tests/
│   ├── conftest.py
│   ├── test_health.py
│   ├── test_documents.py
│   └── test_document_service.py
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml               # ruff configuration
├── alembic.ini
├── requirements.txt
├── LEARNING.md                  # daily learning notes
└── README.md
```

## Design decisions so far

- **Layered architecture with a Protocol-based repository.** The in-memory repository can be swapped for PostgreSQL without touching the routers, and services can be unit tested without a web server.
- **pgvector image from day one.** Using a Postgres image that already supports vector search avoids a database change when embeddings arrive in Week 4.
- **Chunks as their own table.** Keyword search works on chunks first; vector search is added later as a column.
- **Migrations instead of `create_all`.** Schema changes are versioned and reviewable.
- **Separate input and output schemas.** Create, update, and read models keep server-controlled and sensitive fields out of responses.

## Learning log

Daily notes and answers to review questions are in [LEARNING.md](LEARNING.md).