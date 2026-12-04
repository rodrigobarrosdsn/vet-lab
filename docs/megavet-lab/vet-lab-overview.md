---
cursor:
  subagentId: "bc-cfb10677-fccd-597d-8102-35f552c9fdd2"
---

# vet-lab overview

Orientation snapshot for Megavet Lab. Code was inspected on the user's WSL; no code was changed.

## 1. Repo state

| Item | Value |
|---|---|
| Path | `/home/rodrigo/projects/vet-lab` |
| Git | yes |
| Remote | `origin` → `https://github.com/rodrigobarrosdsn/vet-lab.git` |
| Branch | `main` @ `d6f9fee` (tracks `origin/main`) |
| Dirty | **yes** — modified: `.dockerignore`, `.pre-commit-config.yaml`, `README.md`, `docker-compose.yml`, `pyproject.toml`; untracked: `docs/adr/0001-frontend-in-the-same-repository.md`, `web/` |

Latest commit on `main`: `feat: initial implementation of veterinary clinic management system with database setup, API routes, and testing framework`.

## 2. Stack

| Layer | Tech | Package manager |
|---|---|---|
| API | Python 3.12, FastAPI, SQLAlchemy 2 async + psycopg 3, Pydantic Settings, Uvicorn | `requirements.txt` (pinned); `pyproject.toml` is Ruff-only |
| DB | PostgreSQL 16.4 | Docker image |
| Web | Next.js 16, React 19, TypeScript, Tailwind CSS 4, shadcn/ui, TanStack Query, Zustand, Axios, RHF + Zod | npm (`web/package.json` + `package-lock.json`) |
| Ops | Docker Compose (`db`, `api`, `web`), pre-commit (Ruff, ESLint, gitleaks) | Docker / `uv tool install pre-commit` |

## 3. What it does

vet-lab is a veterinary clinic management system built as a study lab, not a product. It manufactures architecture problems (concurrency, load, failures, large data) one topic per week instead of waiting for them in production. Current API surface covers health and appointments against Postgres (schema + seed in `db/init/`); the Next.js app in `web/` proxies `/api/*` to FastAPI so the browser never needs CORS.

## 4. Run locally

From the repo root:

```bash
cp .env.example .env          # already present on this machine
docker compose up --build -d
curl localhost:8000/health    # expect {"status":"ok"}
```

- Web: http://localhost:3000
- API docs: http://localhost:8000/docs
- Tests: `docker compose exec api pytest`
- Concurrent booking demo: `docker compose exec api python scripts/concurrent_bookings.py 50`
- DB reset: `docker compose down -v`

Host-only frontend (against Compose API on :8000):

```bash
cd web && cp .env.example .env.local && npm ci && npm run dev
```

## 5. Flags / gaps

- **Dirty tree with large untracked `web/`** — frontend and ADR 0001 are not committed yet; stack docs already describe them.
- **Progress table incomplete** — README lists only topic `#3` (consistency / concurrent bookings) with an empty Commit column; topics 1–2 are absent.
- **No host `.venv`** — fine if Docker-first; local `pytest`/Ruff outside Compose need a venv + `pip install -r requirements.txt`.
- **`web/.env.local` missing** — only needed for host `npm run dev`; Compose injects `API_URL` for the `web` service. `web/node_modules` is already installed.
- No README TODOs/FIXMEs found; nothing else looked broken for a first orientation pass.
