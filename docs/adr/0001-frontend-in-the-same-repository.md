# 0001. Frontend in the same repository

- Date: 2026-12-03
- Status: accepted

## Context

vet-lab needs a web frontend. It can live in this repository, next to the API, or in a repository of its own.

One person builds vet-lab, one topic per week, and the README links each topic to the commit that closed it. A topic often changes both sides at once. Topic 3 makes the database refuse an overlapping booking and the API answer 409, and the screen must then tell the user that the slot is taken.

## Decision

The frontend lives in `web/`, a Next.js app started from a Next.js boilerplate, in this repository.

- Docker Compose runs it as the `web` service, next to `db` and `api`. One `docker compose up` starts the whole system.
- The browser talks only to the Next.js server, which rewrites `/api/*` to the API (`API_URL`, `http://api:8000` in Compose). The API needs no CORS.
- No monorepo tooling (Turborepo, Nx, workspaces): there is one JavaScript package and nothing to share between packages.
- pre-commit stays the only git hook manager. It runs ESLint on `web/`. The boilerplate's Husky and commitlint are left out: Husky sets `core.hooksPath`, which silently stops pre-commit's hooks.
- What the boilerplate carried for a product with logins (token store, refresh interceptor, impersonation, login and MFA schemas) is left out. Authentication comes back when a topic needs it.

## Alternatives

- **A separate repository for the frontend.** Pays off with separate teams, separate release cycles or separate permissions, or when one frontend serves several APIs. None of that applies here. It would split one topic into two commits, need a way to start two repositories together, and turn the API schema into a contract to publish and version.
- **Monorepo tooling.** Built for many JavaScript packages that share code and build caches. One Python service and one Next.js app don't need it.
- **CORS on the API instead of the rewrite.** Works, but changes the backend for the frontend's sake and leaves an allowed-origins list to keep right.

## Consequences

- One commit can change a Pydantic schema, the endpoint and the screen that uses it. TypeScript types can later be generated from the API's `/openapi.json` in that same commit.
- The `web` image is for development only: Compose mounts the source and runs `next dev`. A production build waits for a topic that deploys. Rewrites are fixed at `next build` time, so `API_URL` must then be set at build time.
- The `api` service mounts the whole repository, so uvicorn watches only `main/` (`--reload-dir main`). Otherwise it would also watch `web/node_modules`.
- The ESLint hook runs with the host's Node, so a clone needs `npm ci` in `web/` once.
