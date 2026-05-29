# Frontend

Svelte 5 single-page app. Requests GPS location on mount, calls the backend weather API, and renders a weather card.

## Setup

```bash
cd frontend
npm install

# Ensure ../.env exists with BACKEND_URL set (see root README)
npm run dev
```

App starts at <http://localhost:5173>. The Vite dev server proxies `/api` to `BACKEND_URL`. The backend must be running separately (see backend README or use `docker compose up db backend -d`).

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

The JS bundle uses relative `/api` paths — no backend URL is baked in at build time. In production the nginx container proxies `/api` to the backend.

The Docker image defaults to proxying to `http://backend:8000` (the Docker Compose service name). Override at container start if needed:

```bash
docker run -e NGINX_BACKEND_URL=http://my-backend:8000 -p 8080:8080 frontend
```

## Environment variables

`BACKEND_URL` in the repo-root `.env` is used only by the **Vite dev server** to proxy `/api` requests locally. It is not baked into the production bundle.

```bash
BACKEND_URL=http://localhost:8000   # Vite dev proxy target (local dev only)
```

## Source layout

```
src/
├── App.svelte      # all UI logic — locating / fetching / data / error states
├── App.test.js     # Vitest tests
├── test-setup.js   # @testing-library/jest-dom matchers
└── main.js         # mounts App
```
