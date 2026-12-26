# vet-lab

A veterinary clinic management system, built as a study lab.

This is an "impossible project": a system much bigger than one person should build, used to apply one architecture topic per week and to **manufacture the problems** each topic solves (concurrency, load, failures, 100 million rows) instead of waiting for them to show up.

- **Not a product.** No real clinic runs on it.
- **Fictitious data only.** No real pet owners, ever.
- **One topic per week, in a fixed order.** A module exists only when a topic needs it.

## Stack

- **API:** Python 3.12 · FastAPI · SQLAlchemy 2 (async, psycopg 3) · PostgreSQL 16
- **Web:** Next.js 16 · React 19 · TypeScript · Tailwind CSS 4 · shadcn/ui · TanStack Query ([`web/README.md`](web/README.md))
- **Both:** Docker Compose, one repository ([ADR 0001](docs/adr/0001-frontend-in-the-same-repository.md))

## Run

```bash
cp .env.example .env
docker compose up --build -d
curl localhost:8000/health        # {"status":"ok"}
```

- Web: <http://localhost:3000> (calls the API through `/api/*`)
- API docs: <http://localhost:8000/docs>
- Mail (Mailpit): <http://localhost:8025> shows every activation and password-reset email the API sends
- After a `requirements.txt` change: `docker compose up --build -d api`

### Staff login

- Sign in at <http://localhost:3000/login> with clinic `megavet` and the bootstrap admin from `.env` (`BOOTSTRAP_ADMIN_EMAIL` / `BOOTSTRAP_ADMIN_PASSWORD`). The API creates that admin on startup when it is missing.
- Inviting staff sends an activation link; open it from Mailpit. Forgot-password links land there too.
- MFA (optional, TOTP): enroll at <http://localhost:3000/settings/mfa>.
- The staff RBAC schema and seed (tenant `megavet`, permission catalog, Administrador / Recepcionista / Veterinário / Esteticista / Gestor groups) live in `db/init/003_staff_rbac.sql` and `004_staff_rbac_seed.sql`. They run only on an empty volume: after changing them, `docker compose down -v && docker compose up -d`.
- Tests: `docker compose exec api pytest`
- Concurrent bookings for one slot: `docker compose exec api python scripts/concurrent_bookings.py 50`
- Reset the database (re-runs `db/init/*.sql`): `docker compose down -v`

## Deploy

[`docker-compose.prod.yml`](docker-compose.prod.yml) runs the production images behind Caddy, which gets the TLS certificate for `APP_HOST` and is the only service with published ports.

```bash
cp .env.prod.example .env.prod    # then replace every placeholder; git ignores this file
docker compose --env-file .env.prod -f docker-compose.prod.yml up -d --build
curl -fsS https://app.example.com/api/health    # your APP_HOST; {"status":"ok"}
```

- **Update:** `git pull`, then the same `up -d --build`.
- **`--env-file .env.prod` goes in every command.** Without it Compose reads the development `.env` and stops because `APP_HOST` is missing.
- **`APP_HOST` is fixed when the web image is built.** Changing it needs `--build`.
- **Try it locally:** `APP_HOST=localhost` uses Caddy's own certificate authority, so call `curl -k`.
- **Staging only, for now.** The database still starts from `db/init`, which inserts the lab's fictitious rows. Do not put real data in it.

## Pre-commit

Every commit runs these checks:

- **Files:** LF line endings, final newline, no trailing spaces, valid YAML and TOML, no merge markers, no large files.
- **Secrets:** no `.env` file, no private keys, no tokens (gitleaks).
- **Python:** Ruff lint and format. The rules live in [`pyproject.toml`](pyproject.toml). The same Ruff runs on commit, on save in the editor (Ruff extension, [`.vscode/settings.json`](.vscode/settings.json)), and after the agent edits a `.py` file ([`.cursor/hooks.json`](.cursor/hooks.json)).
- **Web:** ESLint on `web/` when a staged file is under it. Needs `npm ci` in `web/` once.
- **Tests:** a test name has an action and a condition, `test_<action>_when_<condition>`. A name like `test_ok` fails.
- **Commit message:** starts with `feat:`, `fix:`, `refactor:`, `docs:`, `test:` or `chore:`.

```bash
uv tool install pre-commit --with pre-commit-uv   # once per machine
pre-commit install                                 # once per clone
pre-commit run --all-files                         # check every tracked file now
```

`pre-commit-uv` builds the hook environments with uv, which ignores a global `pip.conf`, such as one pointing at a private package index.

## Layout

```text
main/
├── app.py           # FastAPI app, lifespan (startup/shutdown), routers
├── config.py        # Settings from env + initialize()/shutdown()
├── db.py            # async engine, session factory, get_session dependency
├── routes/          # one module per resource, aggregated in __init__.py
└── schemas/         # Pydantic request/response schemas
db/init/             # schema and seed, run by Postgres on first start
scripts/             # tools that manufacture problems (load, concurrency)
tests/               # pytest; conftest.py starts the app against the real database
docs/adr/            # architecture decision records
web/                 # Next.js frontend, see web/README.md
pyproject.toml       # Ruff rules (lint and format)
.pre-commit-config.yaml  # hooks run on every commit
```

## Progress

| # | Topic | What changed in the system | Problem manufactured | Commit |
|---|---|---|---|---|
| 3 | Consistency and transactions | One vet, one time slot | 50 concurrent bookings for the same slot | — |

Decisions live in [`docs/adr/`](docs/adr/).

## License

[MIT](LICENSE)
