# FastAPI Fullstack Template

Opinionated starting point for a fullstack web app. The sample feature (a weather card) is throwaway — the architecture is the point.

![](screenshot.png "Screenshot of the weather app")

## What this template gives you

| Concern | Solution |
|---|---|
| Backend | FastAPI + SQLModel + Alembic, structured for growth |
| Database | PostgreSQL with prestart readiness check and migration on deploy |
| Backend tests | pytest + respx; SQLite in-memory via dependency override — no Postgres needed |
| Frontend | Svelte 5 + Vite, built to static files |
| Frontend tests | Vitest + @testing-library/svelte |
| Serving | nginx reverse-proxies `/api` to the backend; serves static files on `:8080` |
| Dev experience | Vite dev server proxies `/api` locally; shared `.env` for both frontend and backend |
| Packaging | uv workspace monorepo; multi-stage Docker builds for backend and frontend |
| Orchestration | Docker Compose with health checks and ordered startup |

## Architecture

```
Browser
  │
  ▼
nginx :8080  ──/api/──►  FastAPI :8000  ──►  PostgreSQL :5432
  │                           │
  ▼                           ▼
static files               Alembic migrations run at prestart
(Svelte build)             SQLModel models, pydantic-settings config
```

**Docker Compose startup order:**
1. `db` — PostgreSQL (healthcheck: `pg_isready`)
2. `prestart` — waits for DB, runs `alembic upgrade head`, exits
3. `backend` — FastAPI via uvicorn (waits for prestart)
4. `frontend` — nginx (waits for backend healthcheck)

**Local dev:** Vite dev server proxies `/api` → `BACKEND_URL` from `.env`. No nginx needed.

## Stack

| Layer | Tech |
|---|---|
| Backend | FastAPI, SQLModel, httpx, Alembic, pydantic-settings |
| Database | PostgreSQL 18, psycopg3 |
| Package manager | uv (workspace monorepo) |
| Backend tests | pytest, respx, SQLite in-memory |
| Frontend | Svelte 5, Vite, plain CSS |
| Frontend tests | Vitest, @testing-library/svelte |
| Container | Docker, nginx, Docker Compose |

## Quickstart

### Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Node.js 22+ and npm
- Docker (for the compose workflow)

### 1. Configure

```bash
cp .env.sample .env
# edit .env — set POSTGRES_PASSWORD and any API keys your feature needs
```

### 2a. Docker Compose

```bash
docker compose up --build
```

Frontend at <http://localhost:8080>, backend at <http://localhost:8000>.

### 2b. Local (no Docker)

Start PostgreSQL separately, then:

```bash
uv sync
uv run alembic upgrade head
uv run --directory backend fastapi dev src/main.py   # terminal 1

cd frontend && npm install && npm run dev              # terminal 2
```

Frontend at <http://localhost:5173>.

## Project layout

```
.
├── .env.sample                 # copy to .env and fill in
├── docker-compose.yml
├── pyproject.toml              # uv workspace root
│
├── backend/
│   ├── alembic/                # migration scripts
│   ├── alembic.ini
│   ├── scripts/prestart.sh     # DB-ready wait + alembic upgrade head
│   ├── src/
│   │   ├── main.py             # FastAPI app, CORS, router includes
│   │   ├── backend_pre_start.py  # tenacity retry until DB accepts connections
│   │   ├── api/
│   │   │   ├── dependencies.py   # SessionDep (injected DB session)
│   │   │   └── routes/           # one file per router
│   │   ├── core/
│   │   │   ├── config.py         # Settings via pydantic-settings + .env
│   │   │   └── db.py             # SQLAlchemy engine
│   │   └── models/               # SQLModel table models
│   └── tests/
│       └── conftest.py           # SQLite in-memory engine, dependency override
│
└── frontend/
    ├── nginx.conf              # /api proxy + SPA fallback; NGINX_BACKEND_URL via envsubst
    ├── Dockerfile              # node builder → nginx:alpine
    └── src/
        ├── App.svelte
        └── App.test.js
```

## Key patterns

**Backend tests without Postgres** — `conftest.py` creates a SQLite in-memory engine and overrides the `get_db` dependency on the FastAPI app. HTTP-level calls to external APIs are mocked with respx.

**DB migrations on deploy** — `prestart` service runs before the backend starts. It retries `SELECT 1` with tenacity until Postgres accepts connections, then runs `alembic upgrade head`.

**No URL baked into the frontend build** — the JS bundle uses relative `/api` paths. nginx resolves the backend address at container start via `NGINX_BACKEND_URL` (default `http://backend:8000`). For local dev, Vite proxies `/api` using `BACKEND_URL` from `.env`.

**Adding a new route** — create `backend/src/api/routes/foo.py`, include the router in `main.py`, add a SQLModel model to `models/` if needed, import it in `alembic/env.py`, run `alembic revision --autogenerate`.

## Common commands

```bash
# Backend tests (no Postgres needed)
cd backend && uv run pytest tests/ -v

# Frontend tests
cd frontend && npm test

# New Alembic migration
uv run alembic revision --autogenerate -m "describe change"
uv run alembic upgrade head

# Lint / format
uv run ruff check backend/
uv run ruff format backend/
```

## License

MIT — see [LICENSE](LICENSE). Portions derived from [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template) © 2019 Sebastián Ramírez.
