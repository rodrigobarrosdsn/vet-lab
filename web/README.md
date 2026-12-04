# vet-lab web

The vet-lab frontend. It talks only to its own Next.js server, which proxies `/api/*` to the FastAPI service (see [`next.config.ts`](next.config.ts)), so the API needs no CORS.

## Stack

Next.js 16 (App Router, Turbopack) · React 19 · TypeScript 5 · Tailwind CSS 4 · shadcn/ui (Radix) · TanStack Query 5 · Zustand 5 · Axios · React Hook Form 7 + Zod 4 · next-themes · Sonner · date-fns

## Run

With the rest of the system, from the repository root:

```bash
docker compose up --build -d
open http://localhost:3000        # the home page shows the API status
```

On the host, against the API that Compose publishes on port 8000:

```bash
cp .env.example .env.local
npm ci
npm run dev
```

- Lint: `npm run lint` (also runs in pre-commit on staged `web/` files)
- Add a shadcn/ui component: `npx shadcn@latest add <component>` (lands in `app/components/ui/`)

## Layout

```text
app/
├── components/
│   ├── ui/          # shadcn/Radix primitives
│   ├── form/        # React Hook Form fields and reusable form blocks
│   └── layout/      # header, sidebar, theme toggle, breadcrumbs
├── hooks/           # custom React hooks
├── providers/       # theme, React Query, toaster
├── schemas/         # Zod schemas, one folder per domain
├── service/
│   └── endpoints/   # axios client (api.ts) and one module per API resource
├── store/           # Zustand stores
├── types/           # shared TypeScript types
├── utils/           # helpers
├── layout.tsx       # root layout
├── page.tsx         # home page
└── globals.css      # Tailwind and theme tokens
lib/utils.ts         # cn() helper used by shadcn
```

## Conventions

### TypeScript

- Never use `any`. Use `unknown` and narrow it with type guards.
- Prefer explicit types and the utility types (`Partial`, `Pick`, `Omit`, ...).

### API calls

- One module per API resource in `app/service/endpoints/`, built on the shared `api` client, e.g. `HealthApi.get()`.
- Components call them through TanStack Query (`useQuery`, `useMutation`), never directly in effects.
- The `api` client shows a toast for every failed request. FastAPI errors arrive as `detail`: a string, or a list of field errors on 422.

### Forms

- Always `react-hook-form` with `zod` (`zodResolver`).
- Schemas live in `app/schemas/<domain>/`, e.g. `app/schemas/appointments/`.
- Use `SchemaMessageTypes` from `app/utils/schema-message.ts` for validation messages.

### `app/components/`

| Folder | Holds |
| ------ | ----- |
| `ui/` | shadcn/Radix primitives (`Button`, `Input`, `Form`, `Calendar`, ...). Installed with the shadcn CLI. No business logic. |
| `form/` | Reusable form pieces: RHF fields (`InputField`, `PasswordField`, ...) and blocks such as `DateRangeFilter`, controlled by `value` / `onChange`, with no Zod inside. |
| `layout/` | Application shell: header, sidebar, theme toggle, breadcrumbs. |

New component folders are named for a UI role (`calendar/`, `agenda/`), not after a schema.

### `app/schemas/`

One folder per domain of the clinic. Ask *"what part of the system does this validate?"*: `appointments/`, `pets/`, `owners/`. `filters/` holds validation shared by listings (date ranges).

```ts
import { customDateRangeSchema } from "@/app/schemas/filters/custom-date-range-schema";
```

### Commits

Commit messages and hooks are checked by the repository's pre-commit setup (see the root [`.pre-commit-config.yaml`](../.pre-commit-config.yaml)). There is no Husky here: it would take over git's hooks path and silently switch pre-commit off.
