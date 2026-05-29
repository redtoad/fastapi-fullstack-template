# Frontend

Svelte 5 single-page app. Requests GPS location on mount, calls the backend weather API, and renders a weather card.

## Setup

```bash
cd frontend
npm install

# Ensure ../.env exists with BACKEND_URL set (see root README)
npm run dev
```

App starts at <http://localhost:5173>. The backend must be running separately (see backend README or use `docker compose`).

## Testing

```bash
npm test           # run Vitest in watch mode
npm run coverage   # generate coverage report
```

Tests use Vitest + @testing-library/svelte with jsdom. `navigator.geolocation` and `fetch` are stubbed per test — no real network calls or GPS required.

## Building for production

```bash
npm run build      # output in dist/
```

`BACKEND_URL` is read from `../.env` at build time and baked into the JS bundle by Vite. When building the Docker image, pass it as a build arg:

```bash
docker build --build-arg BACKEND_URL=https://api.example.com -f Dockerfile .
```

## Environment variables

All env vars live in the repo-root `.env`. Vite exposes variables prefixed with `VITE_` or `BACKEND_` to the browser. Only `BACKEND_URL` is currently used:

```bash
BACKEND_URL=http://localhost:8000   # base URL for API calls
```

## Source layout

```
src/
├── App.svelte      # all UI logic — locating / fetching / data / error states
├── App.test.js     # Vitest tests
├── test-setup.js   # @testing-library/jest-dom matchers
└── main.js         # mounts App
```
