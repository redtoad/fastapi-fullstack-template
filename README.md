
# FastAPI Fullstack Template

A minimal fullstack weather app: a Svelte 5 frontend sends the user's GPS location to a FastAPI backend, which proxies OpenWeatherMap and persists the last fetch per city in PostgreSQL.
![](screenshot.png)

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│ Browser                                                        │
│                                                                │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ Svelte 5 SPA  (nginx :8080 in Docker, :5173 locally)     │   │
│  │                                                         │   │
│  │  1. navigator.geolocation.getCurrentPosition()          │   │
│  │  2. GET /api/v1/weather?lat=…&lon=…                     │   │
│  │  3. Render weather card (or error state + retry)        │   │
│  └──────────────────────────┬──────────────────────────────┘   │
└─────────────────────────────│──────────────────────────────────┘
                              │ HTTP  (/api proxied by nginx)
                              ▼
┌────────────────────────────────────────────────────────────────┐
│ FastAPI  (uvicorn :8000)                                       │
│                                                                │
│  GET /api/v1/weather?lat&lon                                   │
│    │                                                           │
│    ├─► httpx ──► api.openweathermap.org/data/2.5/weather       │
│    │             (10 s timeout, metric units)                  │
│    │                                                           │
│    └─► SQLModel upsert ──► PostgreSQL                          │
│         weather_fetch (city, country) PK                       │
│         — only written on success; errors leave row intact     │
│                                                                │
│  Prestart (runs before server on every deploy)                 │
│    tenacity retry until DB ready  →  alembic upgrade head      │
└──────────────────────────────────┬─────────────────────────────┘
                                   │
                                   ▼
                     ┌─────────────────────────┐
                     │ PostgreSQL :5432        │
                     │  table: weather_fetch   │
                     │  PK: (city, country)    │
                     └─────────────────────────┘
```

**Request flow:** browser → Svelte → FastAPI → OpenWeatherMap + PostgreSQL

**Error handling:**
- GPS denied / unavailable → error card with retry
- OWM timeout (>10 s) → 504
- OWM unreachable / bad status → 502
- Malformed OWM response → 502
- All errors leave the last successful DB row untouched

## Stack

| Layer | Tech |
|---|---|
| Frontend | Svelte 5, Vite, plain CSS |
| Backend | FastAPI, SQLModel, httpx, Alembic |
| Database | PostgreSQL 18 (psycopg3 driver) |
| Package manager | uv (workspace monorepo) |
| Tests (backend) | pytest, respx, SQLite in-memory |
| Tests (frontend) | Vitest, @testing-library/svelte |
| Container | Docker, nginx, docker compose |

## Quickstart

### Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) — Python package manager
- [Node.js 22+](https://nodejs.org/) and npm
- [Docker](https://docs.docker.com/get-docker/) (for the compose workflow)
- OpenWeatherMap API key — free tier at <https://openweathermap.org/appid>

### 1. Clone and configure

```bash
git clone <repo-url>
cd fastapi-fullstack-template
cp .env.sample .env
```

Edit `.env` — the fields below are required:

```bash
POSTGRES_HOST=db                 # use "db" for docker compose, "localhost" for local dev
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres       # must be non-empty — Postgres refuses to start without it
POSTGRES_DB=app
OPENWEATHERMAP_API_KEY=<your key>   # https://openweathermap.org/appid
OPENAI_API_KEY=<your key>           # reserved for future use
BACKEND_URL=http://localhost:8000   # used by Vite dev server proxy (local dev only)
```

### 2a. Run with Docker Compose (recommended)

```bash
docker compose up --build
```

This starts four services in order:
1. **db** — PostgreSQL (waits for healthy)
2. **prestart** — waits for DB, runs `alembic upgrade head`
3. **backend** — FastAPI on port 8000 (waits for prestart to complete)
4. **frontend** — nginx on port 8080; proxies `/api` to the backend internally

Open <http://localhost:8080> — allow location access when prompted.

For backend hot-reload during development, use:

```bash
docker compose up db -d          # just the database
uv run --directory backend fastapi dev src/main.py
cd frontend && npm run dev
```

### 2b. Run locally without Docker

Start PostgreSQL separately, then:

```bash
# Install backend dependencies
uv sync

# Run Alembic migrations
uv run alembic upgrade head

# Start backend (hot-reload)
uv run --directory backend fastapi dev src/main.py

# In another terminal — start frontend (hot-reload)
cd frontend && npm install && npm run dev
```

Open <http://localhost:5173>.

## Project layout

```
.
├── .env                        # secrets — gitignored
├── .env.sample                 # copy to .env and fill in
├── docker-compose.yml
├── pyproject.toml              # uv workspace root
├── uv.lock
│
├── backend/
│   ├── alembic/                # migration scripts
│   │   └── versions/
│   ├── alembic.ini
│   ├── scripts/
│   │   └── prestart.sh         # DB-ready wait + alembic upgrade head
│   ├── src/
│   │   ├── main.py             # FastAPI app, CORS, router includes
│   │   ├── backend_pre_start.py
│   │   ├── api/
│   │   │   ├── dependencies.py # SessionDep
│   │   │   └── routes/
│   │   │       └── weather.py  # GET /api/v1/weather
│   │   ├── core/
│   │   │   ├── config.py       # Settings (pydantic-settings)
│   │   │   └── db.py           # SQLAlchemy engine
│   │   └── models/
│   │       └── weather.py      # WeatherFetch table model
│   └── tests/
│
└── frontend/
    └── src/
        ├── App.svelte           # single-page app, all UI logic
        └── App.test.js
```

## Common tasks

```bash
# Run backend tests (no Postgres needed — uses SQLite in-memory)
cd backend && uv run pytest tests/ -v

# Run frontend tests
cd frontend && npm test

# Generate a new Alembic migration after changing models
uv run alembic revision --autogenerate -m "describe change"
uv run alembic upgrade head

# Lint
uv run ruff check backend/
uv run ruff format backend/

# Rebuild just the backend container
docker compose build backend
```

## API

```
GET /api/v1/weather?lat={lat}&lon={lon}
GET /api/v1/weather/history
```

| Parameter | Type | Constraints |
|---|---|---|
| `lat` | float | -90 … 90 |
| `lon` | float | -180 … 180 |

**200 response:**
```json
{
  "city": "Berlin",
  "country": "DE",
  "condition": "Scattered Clouds",
  "icon": "03d",
  "temp_c": 14.2,
  "feels_like_c": 13.1,
  "temp_min_c": 11.0,
  "temp_max_c": 16.5,
  "humidity": 72,
  "wind_kph": 18.0,
  "sunrise": 1716864240,
  "sunset": 1716921660
}
```

`/weather/history` returns all rows from the `weather_fetch` table ordered by `fetched_at` desc (city, country, condition, icon, temp_c, fetched_at).

Interactive docs: <http://localhost:8000/docs>

## License

MIT — see [LICENSE](LICENSE). Portions derived from [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template) © 2019 Sebastián Ramírez.
