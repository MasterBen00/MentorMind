# MentorMind Runbook

## Local Development

### Prerequisites

- Python 3.13 or newer.
- Node.js 22.18 or newer.
- npm.
- Docker Desktop if using PostgreSQL/PGVector locally.
- Optional: Ollama with `llama3.1` and `embeddinggemma` pulled.

### Backend

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind\MentorMind-backend
python -m pip install uv
python -m uv sync
python -m uv run alembic upgrade head
python -m uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Backend health check:

```powershell
Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8000/health
```

### Frontend

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind\MentorMind-Web
npm install
npm run dev -- --host 127.0.0.1 --port 5173
```

Open `http://127.0.0.1:5173`.

### Full Docker Stack

```powershell
cd C:\Users\maste\Desktop\Projects\MentorMind
docker compose up --build
```

This starts PostgreSQL with PGVector, the FastAPI backend, and the Vue frontend. The backend container runs `alembic upgrade head` before starting Uvicorn.

## Environment Variables

Backend:

- `DATABASE_URL`: PostgreSQL URL for production. SQLite is acceptable only for local development.
- `JWT_SECRET_KEY`: at least 32 bytes.
- `FRONTEND_URL`: public frontend URL.
- `CORS_ORIGINS`: JSON array of allowed origins.
- `RESEND_API_KEY`: required for production magic-link email delivery.
- `AUTH_FROM_EMAIL`: verified sender identity in Resend.
- `OLLAMA_BASE_URL`: Ollama base URL.
- `OLLAMA_MODEL`: generation model.
- `OLLAMA_EMBEDDING_MODEL`: embedding model.
- `EMBEDDING_DIMENSIONS`: embedding width, default `384`.

Frontend:

- `VITE_API_BASE_URL`: backend API base URL, for example `https://api.example.com/api/v1`.

## Deployment

1. Provision PostgreSQL with PGVector support.
2. Set production backend environment variables.
3. Build and deploy the backend container.
4. Ensure backend startup runs `alembic upgrade head`.
5. Build the frontend with `npm run build`.
6. Deploy `MentorMind-Web/dist` to static hosting or a CDN.
7. Set `VITE_API_BASE_URL` to the production backend URL at build time.
8. Configure Resend with a verified sending domain and set `RESEND_API_KEY`.
9. Point `FRONTEND_URL` to the deployed frontend URL.
10. Pull the required Ollama models where the backend can reach Ollama:

```powershell
ollama pull llama3.1
ollama pull embeddinggemma
```

## Verification

```powershell
cd MentorMind-backend
python -m uv run pytest

cd ..\MentorMind-Web
npm run build
npm run test:unit -- --run
npm run test:e2e -- --project=chromium
```

## Production Readiness Checks

After deployment, authenticate once and call:

```powershell
Invoke-WebRequest -Headers @{ Authorization = "Bearer <token>" } `
  -UseBasicParsing https://<api-host>/api/v1/integrations/validate
```

Also verify process-local metrics:

```powershell
Invoke-WebRequest -UseBasicParsing https://<api-host>/api/v1/metrics
```

## Operational Notes

- Rate limiting is process-local and suitable for single-instance deployments; add gateway-level rate limiting for multi-instance production.
- Background jobs are tracked in `background_jobs`; current execution uses FastAPI background tasks and can be migrated to a distributed queue.
- Provider adapters currently return high-quality search surfaces for YouTube, GitHub, Google Books, Coursera, Udemy, Pluralsight, and O'Reilly. Replace adapters with authenticated API clients when API keys and terms are finalized.
