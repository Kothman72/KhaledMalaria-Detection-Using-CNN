# MalariaCare

MalariaCare is an educational dashboard for learning about malaria, its symptoms, diagnosis, treatment, prevention, and global impact. Its exposure questionnaire is **not a diagnosis** and does not send or store answers. Seek prompt medical care for a fever after possible malaria exposure, and emergency care for severe symptoms.

## Run locally

Requirements: Python 3.10+ and Node.js 20.19+ or 22.12+ (as required by Vite).

From the repository root, start the FastAPI API:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app:app --no-access-log
```

In another terminal, start the React app:

```bash
cd frontend
npm ci
npm run dev
```

Open the address printed by Vite. Its development server proxies `/api` to `http://127.0.0.1:8000`. The API initializes a local SQLite database at `backend/malaria_statistics.sqlite3` with attributed WHO estimates. Set `MALARIA_DATABASE` to an alternative persistent, writable SQLite file path if needed. The statistics are historical estimates, not live data.

For production, build the frontend with `npm run build` in `frontend/` and serve `frontend/dist` behind an HTTPS server that proxies `/api` to FastAPI. Keep the API private behind that proxy. If a separate API origin is necessary, set `VITE_API_BASE_URL` to its HTTPS origin at frontend build time and set `MALARIA_CORS_ORIGINS` on the API to a comma-separated list of exact allowed frontend origins (for example, `https://example.org`). CORS is disabled by default; do not use wildcard origins. Configure HTTPS and any required security headers at the reverse proxy.

## Checks

```bash
python -m pytest -q backend/test_app.py
cd frontend
npm run lint
npm run build
```

Statistics are sourced from the [WHO World Malaria Report 2024](https://www.who.int/teams/global-malaria-programme/reports/world-malaria-report-2024). The app also links to WHO and CDC guidance. Content is for general education and is not a substitute for professional medical advice.
