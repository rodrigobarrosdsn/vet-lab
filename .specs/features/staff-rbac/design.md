# Staff RBAC Design

**Spec**: `.specs/features/staff-rbac/spec.md`
**Context**: `.specs/features/staff-rbac/context.md`
**Status**: Approved

**Approved**: 2026-12-06 - user: "aprovado"

---

## Architecture Overview

Staff RBAC lives in the existing Compose SaaS unit (`api` + `web` + `db`). Auth and authorization run in FastAPI with **SQLAlchemy 2 async ORM**; Next.js holds login, reset, activation, MFA enroll, and thin admin screens (proxies `/api/*`). Shape mirrors SAQ backoffice RBAC (Role ↔ Policy ↔ User) slimmed: **Group ≈ Role**, **Permission ≈ Policy**, **one group per staff**, JWT HS256 with explicit `scopes`. Password reset, activation, and TOTP MFA follow **OWASP** cheat sheets (no account enumeration; reset does not skip MFA; MFA challenge token ≠ access JWT).

```mermaid
sequenceDiagram
  participant UI as Next.js web
  participant API as FastAPI
  participant DB as PostgreSQL
  participant Mail as Mail provider

  UI->>API: POST /v1/auth/login {tenant_slug,email,password}
  API->>DB: ORM load staff + group permissions
  alt MFA enrolled
    API-->>UI: 200 {mfa_token, mfa_required: true}
    UI->>API: POST /v1/auth/mfa {mfa_token, code}
    API-->>UI: 200 {access_token}
  else no MFA
    API-->>UI: 200 {access_token, token_type, expires_in}
  end
  UI->>API: POST /v1/auth/forgot-password
  API->>Mail: reset link (same response if unknown email)
  API-->>UI: 200 generic
```

```mermaid
flowchart LR
  subgraph public
    login[POST /v1/auth/login]
    mfaChallenge[POST /v1/auth/mfa]
    forgot[POST /v1/auth/forgot-password]
    reset[POST /v1/auth/reset-password]
    activate[POST /v1/auth/activate]
  end
  subgraph protected
    me[GET /v1/me]
    mfaEnroll["/v1/me/mfa/*"]
    perms[GET /v1/permissions/]
    groups["/v1/groups CRUD"]
    staff["/v1/staff CRUD"]
  end
  login -->|password ok + MFA| mfaChallenge
  mfaChallenge --> JWT[access JWT]
  login -->|no MFA| JWT
  JWT --> me
  JWT --> mfaEnroll
  JWT --> perms
  JWT --> groups
  JWT --> staff
```

---

## Code Reuse Analysis

### Existing Components to Leverage

| Component | Location | How to Use |
| --- | --- | --- |
| FastAPI app + lifespan | `main/app.py`, `main/config.py` | Register `/v1` routers; JWT, Fernet, mail settings |
| Async session | `main/db.py` `get_session` | Shared `AsyncSession`; add `DeclarativeBase` models |
| Route aggregation | `main/routes/__init__.py` | `include_router` with `/v1/...` prefixes |
| Pydantic schemas | `main/schemas/` | Auth, MFA, groups, staff, permissions |
| SQL init | `db/init/*.sql` | DDL + seed aligned to ORM models |
| Pytest + httpx | `tests/conftest.py` | Seed admin, MFA, reset token fixtures |
| Next proxy | `web/next.config.ts` | Auth + MFA + reset/activate pages via `/api/v1/...` |
| SAQ shape (reference only) | `saq-git/.../saq-backoffice-api` | REST, first-access, MFA, activate — **no SAQ package import** |
| OWASP | Cheat sheets Forgot Password + MFA | Enumeration-safe responses, hashed tokens, TOTP |

### Integration Points

| System | Integration Method |
| --- | --- |
| PostgreSQL | New tables via `db/init`; Compose volume reset for local |
| Next.js | Cookie or memory token store for Bearer; protected app routes under authenticated layout |
| Later features | Reuse `require_scopes([...])` dependency; catalog already lists tutor/pet/appointment/crm names |

---

## Components

### Auth routes

- **Purpose**: Login, MFA challenge, forgot/reset password, activation.
- **Location**: `main/routes/auth.py`
- **Interfaces**:
  - `POST /v1/auth/login` — `{ tenant_slug, email, password }` → access JWT **or** `{ mfa_required, mfa_token }`
  - `POST /v1/auth/mfa` — `{ mfa_token, code }` → access JWT (TOTP or recovery code)
  - `POST /v1/auth/forgot-password` — `{ tenant_slug, email }` → always generic 200
  - `POST /v1/auth/reset-password` — `{ token, new_password }` → 204; no auto-login
  - `POST /v1/auth/activate` — `{ token, new_password }` → 204; activates staff
  - `GET /v1/me` / `GET /v1/me/scopes`
  - `POST /v1/me/mfa/setup` → otpauth URI / secret (once)
  - `POST /v1/me/mfa/confirm` → `{ recovery_codes[] }` once
  - `DELETE /v1/me/mfa` — disable own MFA (requires current TOTP)
- **Dependencies**: ORM repos, password hash, JWT, mailer, TOTP
- **Reuses**: `get_session`, settings

### ORM models & repositories

- **Purpose**: Typed persistence for tenants, permissions, groups, staff, tokens, MFA devices.
- **Location**: `main/models/` + `main/repositories/`
- **Interfaces**: `StaffRepository.find_for_login(tenant_slug, email)`, `GroupRepository`, token create/consume, `MfaDeviceRepository`
- **Dependencies**: SQLAlchemy 2 `Mapped` / `relationship`
- **Reuses**: `AsyncSession` from `main/db.py`
- **Note**: Appointments already use ORM (`main/models/appointment.py`); auth/RBAC follows the same pattern

### Permission catalog routes

- **Purpose**: Read-only list of seeded `resource:action` permissions (SAQ Policy catalog).
- **Location**: `main/routes/permissions.py`
- **Interfaces**:
  - `GET /v1/permissions/` — requires `permission:read`
  - `GET /v1/permissions/{permission_id}` — requires `permission:read`
- **Dependencies**: auth deps
- **Reuses**: catalog seed SQL

### Group routes (Role)

- **Purpose**: Tenant-scoped named groups with attached permission ids.
- **Location**: `main/routes/groups.py`
- **Interfaces** (trailing slash on collections, SAQ-style):
  - `GET /v1/groups/` — list tenant groups (`staff:read` or `role:manage`)
  - `POST /v1/groups/` — create `{ name, permission_ids[] }` (`role:manage`)
  - `GET /v1/groups/{group_id}` — detail with permissions
  - `PATCH /v1/groups/{group_id}` — update name and/or replace `permission_ids`
  - `DELETE /v1/groups/{group_id}` — 409 if users still assigned
- **Dependencies**: `require_scopes`, tenant from JWT
- **Reuses**: session + Pydantic

### Staff routes (User + single group)

- **Purpose**: Create/list/update staff; assign exactly one group (replaces SAQ UserRole multi-link).
- **Location**: `main/routes/staff.py`
- **Interfaces**:
  - `GET /v1/staff/` — list (`staff:read`)
  - `POST /v1/staff/` — `{ email, name, group_id }` (`staff:manage`) — **no long-term password from admin**; triggers activation email
  - `GET /v1/staff/{staff_id}`
  - `PATCH /v1/staff/{staff_id}` — name, group_id
  - `PATCH /v1/staff/{staff_id}/activate` — re-enable
  - `POST /v1/staff/{staff_id}/resend-activation` — new invite token
  - `DELETE /v1/staff/{staff_id}` — deactivate (soft)
  - `DELETE /v1/staff/{staff_id}/mfa` — admin clear MFA (`staff:manage`)
- **Dependencies**: mailer, last-admin guard (409)
- **Reuses**: groups FK check same tenant

### Auth dependencies

- **Purpose**: Parse Bearer JWT (access vs MFA-challenge); enforce scopes and tenant.
- **Location**: `main/auth/deps.py`, `main/auth/jwt.py`, `main/auth/passwords.py`, `main/auth/scopes.py`, `main/auth/mail.py`, `main/auth/totp.py`
- **Interfaces**:
  - `get_current_staff() -> CurrentStaff` — rejects MFA-challenge tokens
  - `require_scopes(*scopes: str)` — FastAPI `Security` (SAQ-style)
  - `Scopes` constants class
- **Dependencies**: PyJWT, Argon2id, pyotp, cryptography Fernet, settings
- **Reuses**: none yet

### Web UI (minimal)

- **Purpose**: Login (+ MFA step), forgot/reset, activation, MFA setup, groups/staff admin.
- **Location**: `web/app/(auth)/*`, `web/app/(app)/groups|staff|settings/mfa`, `web/app/service/*`
- **Interfaces**: forms → Axios `/api/v1/...`; prefer httpOnly cookie BFF for access token
- **Dependencies**: TanStack Query, RHF+Zod, shadcn/ui
- **Reuses**: existing `web` layout

---

## Data Models

### tenants

```sql
tenants (
  id bigint PK,
  slug text UNIQUE NOT NULL,  -- login key, e.g. megavet
  name text NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now()
)
```

### permissions (global catalog)

```sql
permissions (
  id bigint PK,
  name text UNIQUE NOT NULL,  -- resource:action
  description text NOT NULL
)
```

### groups (tenant Role)

```sql
groups (
  id bigint PK,
  tenant_id bigint NOT NULL REFERENCES tenants(id),
  name text NOT NULL,
  UNIQUE (tenant_id, name)
)
group_permissions (
  group_id bigint REFERENCES groups(id) ON DELETE CASCADE,
  permission_id bigint REFERENCES permissions(id),
  PRIMARY KEY (group_id, permission_id)
)
```

### staff_users

```sql
staff_users (
  id bigint PK,
  tenant_id bigint NOT NULL REFERENCES tenants(id),
  group_id bigint NOT NULL REFERENCES groups(id),
  email text NOT NULL,
  name text NOT NULL,
  password_hash text NULL,              -- null until activation
  is_active boolean NOT NULL DEFAULT false,
  mfa_enabled boolean NOT NULL DEFAULT false,
  created_at timestamptz NOT NULL DEFAULT now(),
  UNIQUE (tenant_id, email)
)
```

### staff_tokens (reset / activation)

```sql
staff_tokens (
  id bigint PK,
  staff_id bigint NOT NULL REFERENCES staff_users(id) ON DELETE CASCADE,
  purpose text NOT NULL,           -- 'password_reset' | 'activation'
  token_hash text NOT NULL UNIQUE,
  expires_at timestamptz NOT NULL,
  used_at timestamptz NULL,
  created_at timestamptz NOT NULL DEFAULT now()
)
```

### staff_mfa_devices

```sql
staff_mfa_devices (
  staff_id bigint PK REFERENCES staff_users(id) ON DELETE CASCADE,
  secret_encrypted bytea NOT NULL,
  confirmed_at timestamptz NULL,
  recovery_codes_hashes text[] NOT NULL DEFAULT '{}'
)
```

**Relationships**: tenant 1—N groups; group N—N permissions; staff N—1 group; staff 0—1 MFA device; staff 1—N tokens.

### JWT claims

```json
{
  "sub": "<staff_id>",
  "tenant_id": 1,
  "scopes": ["staff:read", "tutor:manage", "..."],
  "exp": 0,
  "iat": 0,
  "jti": "<uuid>"
}
```

---

## REST surface (SAQ-aligned)

| Method | Path | Scope | Notes |
| --- | --- | --- | --- |
| POST | `/v1/auth/login` | public | password step; may return `mfa_token` |
| POST | `/v1/auth/mfa` | public | completes login with TOTP/recovery |
| POST | `/v1/auth/forgot-password` | public | OWASP generic response |
| POST | `/v1/auth/reset-password` | public | single-use token |
| POST | `/v1/auth/activate` | public | invite token + password |
| GET | `/v1/me` | access JWT | |
| GET | `/v1/me/scopes` | access JWT | |
| POST/DELETE | `/v1/me/mfa/*` | access JWT | setup / confirm / disable |
| GET | `/v1/permissions/` | `permission:read` | catalog; no POST |
| GET/POST | `/v1/groups/` | read / `role:manage` | |
| GET/PATCH/DELETE | `/v1/groups/{id}` | as needed | DELETE → 409 if in use |
| GET/POST | `/v1/staff/` | `staff:read` / `staff:manage` | create → activation mail |
| PATCH | `/v1/staff/{id}/activate` | `staff:manage` | |
| POST | `/v1/staff/{id}/resend-activation` | `staff:manage` | |
| DELETE | `/v1/staff/{id}/mfa` | `staff:manage` | admin recovery |
| DELETE | `/v1/staff/{id}` | `staff:manage` | deactivate |

List responses: `{ "count", "next", "previous", "results" }` with `page` + `limit` query (SAQ backoffice list pattern). Errors: JSON `{ "detail": "..." }` FastAPI default; never distinguish wrong email vs password.

---

## Error Handling Strategy

| Error Scenario | Handling | User Impact |
| --- | --- | --- |
| Bad credentials / inactive | 401 same message | Generic login failure |
| MFA required | 200 with `mfa_token` only | Second step UI |
| Bad MFA code / rate limit | 401 / 429 | Retry / lockout window |
| Forgot unknown email | 200 same body | No enumeration |
| Invalid reset/activation token | 400 | Request new link |
| Missing/invalid/expired access JWT | 401 | Re-login |
| MFA challenge used as access | 401 | Must finish MFA |
| Missing scope | 403 | Forbidden |
| Delete group with members | 409 | Reassign first |
| Strip last `role:manage` | 409 | Keep one admin |
| Password &lt; 8 chars | 400 | Validation |

---

## Risks & Concerns

| Concern | Location | Impact | Mitigation |
| --- | --- | --- | --- |
| Lab appointments have no auth | `main/routes/appointments.py` | Unauthenticated booking until agenda | Leave public for drills; agenda adds scopes later |
| `db/init` only on empty volume | `docker-compose.yml` | Schema changes need `down -v` locally | Document in tasks |
| JWT secret default | settings | Weak secret in prod | Require `JWT_SECRET` in non-dev |
| Token in browser | web | XSS if localStorage | Prefer httpOnly cookie BFF |
| Mailpit not production mail | Compose | Free catcher only | Swap SMTP env for real provider when needed |

---

## Tech Decisions (non-obvious)

| Decision | Choice | Rationale |
| --- | --- | --- |
| API version prefix | `/v1` | Market REST; SAQ `/v3` is their product — we start at v1 |
| Resource names | `groups` / `permissions` / `staff` | Spec language; SAQ Role/Policy/User mapped 1:1 |
| One group_id on staff | Column FK | AD-009 |
| Persistence | **SQLAlchemy 2 ORM** everywhere in app code | User: market standard; `text()` removed from routes |
| Mail | **Mailpit** (Compose, free) | Free catcher; same SMTP client → real SMTP later |
| MFA | TOTP + recovery codes + MFA challenge JWT; **optional** | OWASP + user 2A |
| Reset/activation | Hashed single-use tokens + mail | OWASP; admin never sets long-term password |
| Scopes in JWT | Explicit string list | AD-009; no bitmap |
| Security baseline | **OWASP** | User confirmed |
| Web included | Login, MFA, reset, activate, groups, staff | Expanded scope |

---

## Project-level follow-up

AD-014 (REST/SAQ) and AD-015 (OWASP auth + ORM + MFA/reset/activation) are in `.specs/STATE.md`. Mailpit is the free day-1 mail backend (Compose service + SMTP settings).
