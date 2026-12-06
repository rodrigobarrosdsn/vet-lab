# Tutors & Pets Design

**Spec**: `.specs/features/tutors-pets/spec.md`
**Context**: `.specs/features/tutors-pets/context.md`
**Status**: Approved

**Approved**: 2026-12-06 - user: "aprovado o design"

---

## Architecture Overview

Tutors & pets extend the existing Compose SaaS unit (`main` FastAPI + `web` Next.js + PostgreSQL). Persistence follows AD-015 (SQLAlchemy 2 async ORM, no `text()` in routes). Authz reuses staff-rbac `require_scopes` with already-seeded `tutor:*` / `pet:*`. Product vocabulary replaces lab `owners` → `tutors` via an in-place DDL migration that **keeps `pets.id` stable** so lab `appointments.pet_id` FKs do not dangle.

**Chosen approach (DDL):** alter/rename lab tables in place (`005_tutors_pets.sql`) rather than create parallel tables + copy. Same PKs, one migration file, Mega Vet seed tenant attached to migrated rows.

```mermaid
sequenceDiagram
  participant UI as Next.js /tutors
  participant API as FastAPI /v1
  participant DB as PostgreSQL

  UI->>API: GET /v1/tutors?q=... Bearer JWT
  API->>API: require_scopes(tutor:read)
  API->>DB: ORM select tutors where tenant_id + q + is_active
  API-->>UI: {count,next,previous,results}
  UI->>API: POST /v1/pets {tutor_id,name,species}
  API->>API: require_scopes(pet:manage)
  API->>DB: load tutor same tenant + is_active
  API->>DB: insert pet
  API-->>UI: 201 Pet
```

```mermaid
flowchart LR
  subgraph web
    list["/tutors list+search"]
    detail["/tutors/id pets"]
  end
  subgraph api
    tutors["/v1/tutors"]
    pets["/v1/pets"]
  end
  subgraph db
    T[tutors]
    P[pets]
    A[appointments]
  end
  list --> tutors
  detail --> tutors
  detail --> pets
  tutors --> T
  pets --> P
  P --> T
  A --> P
```

**Where the rules run:** tenant filter, `q` search (name|phone), default `is_active=true` list filter, species enum, and “no pet on deactivated tutor” all live in the API (pytest-reachable). The UI only wires controls and hides write buttons from scopes already returned by `GET /v1/me`.

---

## Code Reuse Analysis

### Existing Components to Leverage

| Component | Location | How to Use |
| --- | --- | --- |
| Scope constants | `main/auth/deps.py` `Scopes.TUTOR_*` / `PET_*` | Route guards; already seeded |
| `require_scopes` / JWT tenant | `main/auth/deps.py` | Every tutor/pet route |
| Pagination | `main/pagination.py` | SAQ `page`/`limit` + `count`/`next`/`previous`/`results` |
| Tenant 404 helper pattern | `main/routes/staff.py` `get_tenant_staff` | Mirror as `get_tenant_tutor` / `get_tenant_pet` |
| Soft deactivate pattern | `DELETE`/`PATCH .../activate` on staff | Same HTTP shape for tutors/pets (P2) |
| ORM Base + Appointment | `main/models/base.py`, `appointment.py` | New `Tutor`/`Pet` models; keep `pets.id` FK |
| Route registration | `main/routes/__init__.py` | `include_router` `/v1/tutors`, `/v1/pets` |
| Permission catalog seed | `db/init/004_staff_rbac_seed.sql` | No new permission strings |
| Web BFF + session | `web/app/bff/`, `endpoints/api.ts` | Same `bff.get/post/patch` |
| Staff UI density | `web/app/(app)/staff/page.tsx` | List + forms + toast + scope-gated buttons |
| App nav | `web/app/(app)/layout.tsx` | Add Tutores link |
| React Query + zod + sonner | staff/groups pages | Same stack for tutors/pets forms |

### Integration Points

| System | Integration Method |
| --- | --- |
| PostgreSQL | `db/init/005_tutors_pets.sql` — rename/alter lab tables; seed Mega Vet tenant on rows |
| Appointments (lab) | Keep `pets.id`; update ORM `ForeignKey("pets.id")` unchanged; rename only owner→tutor column |
| staff-rbac groups | Reception already has tutor/pet manage; Clinician read-only — no catalog change |
| agenda / crm-basic (later) | Consume `pet_id` / tutor rows; CRM must not add status columns here |

---

## Components

### DDL migration `005_tutors_pets.sql`

- **Purpose**: Promote lab `owners`/`pets` to product tutors/pets with tenancy and soft-active.
- **Location**: `db/init/005_tutors_pets.sql` (+ adjust `002_seed.sql` comments or leave historical; new seed delta in 005)
- **Interfaces**:
  - `ALTER TABLE owners RENAME TO tutors`
  - Add `tenant_id` (FK tenants), `email`, `notes`, `is_active` (default true), `created_at`
  - `phone` → `NOT NULL` after backfill for any null seed rows (e.g. placeholder)
  - `pets.owner_id` → `tutor_id`; add `tenant_id`, `breed`, `sex`, `birthdate`, `notes`, `is_active`, `created_at`
  - Indexes: `(tenant_id, name)`, `(tenant_id, phone)` for tutor search; `(tenant_id, tutor_id)` for pet list
  - Attach existing rows to Mega Vet seed tenant id
- **Dependencies**: `003`/`004` tenants + staff already present
- **Reuses**: Existing identity PKs on pets

### ORM models `Tutor` / `Pet`

- **Purpose**: Typed persistence for cadastro.
- **Location**: `main/models/tutor.py` (or `tutors_pets.py`); export from `main/models/__init__.py`
- **Interfaces**: Mapped columns matching DDL; `Pet.tutor_id` → `tutors.id`
- **Dependencies**: `Base`, tenants table
- **Reuses**: Appointment continues to FK `pets.id`

### Tutor routes

- **Purpose**: Tenant-scoped tutor CRUD + search.
- **Location**: `main/routes/tutors.py`
- **Interfaces**:
  - `GET /v1/tutors/` — `tutor:read`; query `q?`, `include_inactive?`; paginated
  - `POST /v1/tutors/` — `tutor:manage` → 201
  - `GET /v1/tutors/{id}` — `tutor:read` → 200 / 404
  - `PATCH /v1/tutors/{id}` — `tutor:manage`
  - `DELETE /v1/tutors/{id}` — `tutor:manage` soft-deactivate (P2; set `is_active=false`)
  - `PATCH /v1/tutors/{id}/activate` — `tutor:manage` reactivate (P2)
- **Dependencies**: `get_session`, `require_scopes`, `paginate`
- **Reuses**: staff list/create/404 pattern

### Pet routes (flat)

- **Purpose**: Pets linked to one tutor; list filtered by `tutor_id`.
- **Location**: `main/routes/pets.py`
- **Interfaces**:
  - `GET /v1/pets/` — `pet:read`; **required** `tutor_id`; optional `q` (name), `include_inactive?`
  - `POST /v1/pets/` — `pet:manage`; body includes `tutor_id`; reject inactive tutor (409)
  - `GET /v1/pets/{id}` — `pet:read`
  - `PATCH /v1/pets/{id}` — `pet:manage`
  - `DELETE /v1/pets/{id}` / `PATCH .../activate` — soft lifecycle (P2)
- **Dependencies**: resolve tutor in caller tenant before create
- **Reuses**: same pagination + 404-across-tenant pattern
- **Note**: Flat `/v1/pets` per context Agent's Discretion (not nested under tutors)

### Pydantic schemas

- **Purpose**: Request/response contracts; strip CRM fields.
- **Location**: `main/schemas/tutors.py`, `main/schemas/pets.py`
- **Interfaces**: `TutorCreate`/`Update`/`Schema`/`Page`; `PetCreate`/`Update`/`Schema`/`Page`; species enum `dog|cat|other`; sex `male|female|unknown|null`
- **Dependencies**: pydantic v2
- **Reuses**: page envelope shape from staff/groups schemas

### Pytest suite

- **Purpose**: Prove tenant isolation, scopes, search, validation, soft-active defaults.
- **Location**: `tests/test_tutors.py`, `tests/test_pets.py` (or combined `test_tutors_pets.py`)
- **Interfaces**: httpx ASGI client against seeded Mega Vet + second tenant fixture if needed
- **Dependencies**: `tests/conftest.py` auth helpers from staff-rbac
- **Reuses**: login/token fixtures

### Web Tutores UI

- **Purpose**: Staff cadastro vertical slice.
- **Location**:
  - `web/app/(app)/tutors/page.tsx` — list + search + create
  - `web/app/(app)/tutors/[id]/page.tsx` — detail + pets CRUD
  - `web/app/service/endpoints/tutors.ts`, `pets.ts`
  - `web/app/schemas/tutors/*`, `pets/*`
  - Nav entry in `(app)/layout.tsx`
- **Interfaces**: React Query keys `["tutors", q]`, `["tutor", id]`, `["pets", tutorId]`; scope checks `tutor:manage` / `pet:manage`
- **Dependencies**: BFF session cookie → Bearer upstream
- **Reuses**: staff page density, InputField, Form, toast, empty/loading copy

---

## Data Models

### Tutor

```python
# conceptual — SQLAlchemy Mapped in main/models
id: int
tenant_id: int
name: str  # required, strip whitespace
phone: str  # required, not unique per tenant
email: str | None
notes: str | None
is_active: bool  # default True
created_at: datetime
```

**Relationships**: 1 tutor → N pets; belongs to one tenant.

### Pet

```python
id: int  # stable across migration (appointments FK)
tenant_id: int
tutor_id: int  # required; same-tenant tutor
name: str
species: Literal["dog", "cat", "other"]
breed: str | None
sex: Literal["male", "female", "unknown"] | None
birthdate: date | None
notes: str | None
is_active: bool
created_at: datetime
```

**Relationships**: exactly one tutor; appointments may reference `pet.id`.

### API JSON (illustrative)

```typescript
interface Tutor {
  id: number
  name: string
  phone: string
  email: string | null
  notes: string | null
  is_active: boolean
  created_at: string
}

interface Pet {
  id: number
  tutor_id: number
  name: string
  species: "dog" | "cat" | "other"
  breed: string | null
  sex: "male" | "female" | "unknown" | null
  birthdate: string | null
  notes: string | null
  is_active: boolean
  created_at: string
}
```

No `status` / `origin` / CRM fields on either resource.

---

## Error Handling Strategy

| Error Scenario | Handling | User Impact |
| --- | --- | --- |
| Missing/blank name or phone (tutor) | 422 validation | Inline form / toast |
| Invalid species | 422 | Inline form |
| Tutor/pet id wrong tenant or missing | 404 | Toast / not-found copy |
| Create pet on missing/foreign tutor | 404 (or 400 if `tutor_id` omitted) | Toast |
| Create pet on deactivated tutor | 409 | Toast explaining tutor inactive |
| Missing scope | 403 | Hide write UI; API still enforces |
| No JWT | 401 | Redirect login (layout) |
| Mutating call fails | API error body | Toast / leave form editable |
| Concurrent edits | last-write-wins | Later write wins; no merge UI |

---

## Risks & Concerns

| Concern | Location | Impact | Mitigation |
| --- | --- | --- | --- |
| Lab `owners.phone` nullable; product requires phone | `db/init/001_schema.sql` / `002_seed.sql` | Migration fails NOT NULL | Backfill placeholder before NOT NULL in 005 |
| Appointments FK to `pets.id` | `001_schema.sql`, `appointment.py` | Orphan appointments if pets rebuilt | In-place rename only; never recreate pet rows with new ids |
| Compose init runs SQL once on empty volume | `docker-compose` volume | Dev with old volume misses 005 | Document recreate volume / note in tasks; tests use fresh schema |
| Search `ILIKE %q%` without trigram | new tutors indexes | Fine for day-1 clinic size | btree on `(tenant_id)` + filter; revisit if scale |
| UI-only search would skip tests | N/A | Spec forbids | `q` implemented in API; pytest asserts |
| Soft-deactivate is P2 | spec LIFE-01 | P1 lists may omit deactivate UI initially | API can still ship `is_active` column day-1; endpoints/UI for deactivate in P2 tasks |

---

## Tech Decisions (only non-obvious ones)

| Decision | Choice | Rationale |
| --- | --- | --- |
| DDL strategy | In-place `owners`→`tutors` rename + ALTER | Preserves `pets.id` for appointments; less copy risk |
| Pet routes | Flat `/v1/pets?tutor_id=` | Matches staff resource style; context discretion |
| Soft-delete HTTP | `DELETE` = deactivate; `PATCH .../activate` = reactivate | Same as staff routes — familiar to frontend |
| Default list filter | `is_active=true` unless `include_inactive=true` | Spec LIFE-01; column present from migration even if P2 UI later |
| Sex storage | nullable enum incl. `unknown` | Context discretion |
| No new AD | — | Vocabulary + REST already AD-007/008/014/015; feature-local choices stay here |

---

## Requirement → Design map

| ID | Design coverage |
| --- | --- |
| TUTOR-01 / TUTOR-02 | Tutor routes + schemas + ORM + tests |
| TUTOR-03 | `q` on list tutors (API) |
| PET-01 / PET-02 | Pet routes + tutor resolution + tests |
| UI-01 / UI-02 | `/tutors` + `/tutors/[id]` + nav + scope gating |
| LIFE-01 | `is_active` column + DELETE/activate endpoints (P2 tasks) |
