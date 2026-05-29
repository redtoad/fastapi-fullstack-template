# Backend

FastAPI service that proxies OpenWeatherMap and persists results to PostgreSQL.

## Setup

```bash
# From repo root — install all dependencies
uv sync

# Copy and fill in env vars
cp ../.env.sample ../.env

# Apply migrations (requires PostgreSQL running)
uv run alembic upgrade head

# Start dev server with hot-reload
uv run --directory backend fastapi dev src/main.py
```

Server starts at <http://localhost:8000>. Interactive docs at <http://localhost:8000/docs>.

## Testing

No PostgreSQL needed — tests use SQLite in-memory via FastAPI dependency override.

```bash
cd backend
uv run pytest tests/ -v              # all tests
uv run pytest tests/test_weather.py  # single file
```

## Migrations

```bash
# After modifying a model in src/models/ — generate migration
uv run alembic revision --autogenerate -m "add foo column"

# Apply pending migrations
uv run alembic upgrade head

# Roll back one step
uv run alembic downgrade -1

# Preview SQL without connecting (useful locally)
uv run alembic upgrade head --sql
```

When adding a new SQLModel table model, also import it in `alembic/env.py` under the model imports block so Alembic's autogenerate can see it.

## Source layout

```
src/
├── main.py                 # app factory, CORS middleware, router includes
├── backend_pre_start.py    # tenacity retry loop waiting for DB
├── api/
│   ├── dependencies.py     # SessionDep (injected DB session)
│   └── routes/
│       └── weather.py      # GET /api/v1/weather — OWM proxy + DB upsert
├── core/
│   ├── config.py           # Settings loaded from ../.env via pydantic-settings
│   └── db.py               # SQLAlchemy engine, init_db hook
└── models/
    └── weather.py          # WeatherFetch table (city+country composite PK)
```

## Linting

```bash
uv run ruff check backend/
uv run ruff format backend/
```
