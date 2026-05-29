# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Structure

This is a uv workspace monorepo with two members:
- `backend/` — FastAPI app (the only currently populated member)
- `frontend/` — Svelte + Vite weather app

The workspace root `pyproject.toml` declares the uv workspace; all real dependencies live in `backend/pyproject.toml`.

## Backend

### Commands

All backend commands run from the repo root using `uv run` (no need to activate the venv manually):

```bash
# Run the dev server (from repo root)
uv run --directory backend fastapi dev src/main.py

# Run all tests (cd into backend first — pythonpath is configured there)
cd backend && uv run pytest tests/ -v

# Run a single test file
cd backend && uv run pytest tests/test_weather.py -v

# Lint / format
uv run ruff check backend/
uv run ruff format backend/

# Alembic migrations (run from repo root; alembic.ini is in backend/)
uv run alembic revision --autogenerate -m "describe change"
uv run alembic upgrade head
uv run alembic downgrade -1
# Generate SQL without connecting to DB (useful locally without a running DB)
uv run alembic upgrade head --sql
```

### Architecture

The source root is `backend/src/`, which is added to `PYTHONPATH` — all imports are relative to `src/` (e.g., `from core.config import settings`).

- `src/main.py` — FastAPI app instantiation; routers should be included here
- `src/core/config.py` — `Settings` (Pydantic `BaseSettings`), loaded from `../.env` (i.e., the repo-root `.env`). Contains DB connection fields, `SQLALCHEMY_DATABASE_URI` (computed), `OPENAI_API_KEY`, and `OPENAI_API_BASEURL`.
- `src/core/db.py` — SQLAlchemy engine created from `settings.SQLALCHEMY_DATABASE_URI`; `init_db()` is the hook for seeding/setup (tables are expected to be managed by Alembic migrations)
- `src/api/dependencies.py` — `get_db()` generator and `SessionDep` annotated type for injecting a `Session` into route handlers

### Key conventions

- **Database**: SQLModel (SQLAlchemy + Pydantic hybrid). Use `SessionDep` as a route parameter type instead of calling `get_db()` directly.
- **Migrations**: Alembic manages the schema. `backend/alembic/env.py` imports `settings` and `SQLModel.metadata` — add new `table=True` models to the import block at the top of `env.py` so autogenerate picks them up. Run `alembic upgrade head` to apply.
- **Prestart**: `backend/scripts/prestart.sh` waits for the DB (via `src/backend_pre_start.py` with tenacity retry) then runs `alembic upgrade head`. In Docker Compose the dedicated `prestart` service runs this before the `backend` service starts.
- **Settings**: Never instantiate `Settings()` directly in feature code — always import the module-level `settings` singleton from `core.config`.
- **SQLModel models**: Must be imported before `init_db()` runs so SQLModel registers relationships correctly (see comment in `db.py`).
- **Tests**: `conftest.py` sets up a session-scoped DB fixture and a module-scoped `TestClient`. The DB uses the same engine as production (configure a test DB via `.env` or environment overrides).
- **Python**: 3.13 (pinned in `backend/.python-version`).
- **Package manager**: uv. Use `uv add` to add dependencies, not pip.
- **Routes**: add new routers in `src/api/routes/`, then include them in `src/main.py` under `settings.API_V1_STR`.
- **Tests**: run via `cd backend && uv run pytest`. The `client` fixture (module-scoped `TestClient`) is provided by `conftest.py` — do not redefine it in test files.

## Frontend

### Commands

```bash
# Install dependencies
cd frontend && npm install

# Run dev server (run backend separately in another terminal)
cd frontend && npm run dev

# Build for production
cd frontend && npm run build
```

### Architecture

Single-page Svelte 5 app (`frontend/src/App.svelte`). No routing, no state library — three reactive phases (`locating`, `fetching`, `data`, `error`) driven by plain Svelte reactivity.

- On mount, requests GPS location then calls `GET /api/v1/weather?lat=…&lon=…`
- Displays a minimal weather card (temp, condition, humidity, wind, min/max, sunrise/sunset)

### Environment

All env vars live in the repo-root `.env` (shared with the backend). Vite is configured in `frontend/vite.config.js` with `envDir: '../'` and `envPrefix: ['VITE_', 'BACKEND_']`, so `BACKEND_URL` from `.env` is available in the browser as `import.meta.env.BACKEND_URL`.
