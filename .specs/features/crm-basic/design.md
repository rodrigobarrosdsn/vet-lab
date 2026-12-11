# CRM Basic Design

**Spec**: `.specs/features/crm-basic/spec.md`
**Status**: Draft

---

## Architecture Overview

CRM-basic is the client lifecycle filter and the editable origin catalog on the same Compose unit as agenda. It conforms to AD-014 (REST `/v1`, Bearer JWT, no SAQ packages), AD-015 (SQLAlchemy 2 async ORM, no `text()` in routes), AD-009 (scopes already on the JWT; `crm:read` and `crm:manage` stay the only CRM permission strings), and AD-017 (the lifecycle labels in the spec, not the superseded manual `lead` / `active` / `inactive` field).

Agenda owns appointments. CRM does not write them. A completed visit is an `agenda_appointments` row with `schedule_set = done`, `deleted_at` null, for a pet of that tutor. The date used in every ranged band is that row's `appointment_date`. The latest such date on the client's animals is the last completed visit. A client with no done appointment is outside every ranged band. Upcoming appointments are not completed visits.

This feature does not build the client wizard, hospitalization, or POS. It does not define a day count for `active clients`, `needs attention`, or `abandoned`.

```mermaid
sequenceDiagram
  participant UI as Next.js /crm
  participant API as FastAPI /v1/crm
  participant DB as PostgreSQL

  UI->>API: GET /v1/crm/clients?lifecycle&origin_id Bearer JWT
  API->>API: require_scopes(crm:read)
  API->>DB: ORM tutors plus max done agenda_appointments.appointment_date
  API->>API: band edges from clock.today
  API-->>UI: page, no stored lead/active/inactive
  UI->>API: POST /v1/crm/origins
  API->>API: require_scopes(crm:manage)
  API->>DB: insert origins for JWT tenant
  API-->>UI: 201 or 409
```

```mermaid
flowchart LR
  subgraph web
    filter["/crm"]
    origins["/crm/origins"]
  end
  subgraph api
    clients["/v1/crm/clients"]
    labels["/v1/crm/lifecycle-labels"]
    catalog["/v1/crm/origins"]
  end
  subgraph db
    T[tutors]
    O[origins]
    A[agenda_appointments]
  end
  filter --> clients
  filter --> labels
  origins --> catalog
  clients --> T
  clients --> A
  catalog --> O
  T --> O
```

**Where the rules run:** band edges, archived exclusion, the empty result for the three labels without a formula, origin uniqueness, and the combined origin filter all run in the API. The pure date helper lives in `main/crm/lifecycle.py` and is what the route calls. The browser only sends the selected label and origin id.

**Execute agenda first.** CRM reads `agenda_appointments`. It does not create that table.

---

## Code Reuse Analysis

### Existing Components to Leverage

| Component | Location | How to Use |
| --- | --- | --- |
| Scope constants | `main/auth/deps.py` `Scopes.CRM_READ` / `CRM_MANAGE` | Route guards. No new permission strings |
| `require_scopes` | `main/auth/deps.py` | 401 without a valid access JWT, 403 without the scope |
| Pagination | `main/pagination.py` | Same `page` / `limit` envelope as tutors. `limit` above 100 is 422 |
| Tutor model | `main/models/tutors_pets.py` | Client is a tutor. Add `origin_id` and `is_archived` on that class |
| Pet model | `main/models/tutors_pets.py` | Join pets to reach the client's animals |
| Agenda appointment | `main/models/agenda.py` `AgendaAppointment` | Read done rows. Do not write them here |
| Page envelope and `extra=forbid` | `main/schemas/tutors.py` | CRM schemas reject `crm_status`, `lifecycle` as a write field, and `lead` / `active` / `inactive` |
| Router mount | `main/routes/__init__.py` | `/v1/crm/...` |
| Permission seed | `db/init/004_staff_rbac_seed.sql` | Already has `crm:read` and `crm:manage` |
| Web shell | `web/app/(app)/tutors/page.tsx`, `web/app/(app)/layout.tsx` | Filter page, catalog page, nav link |
| Pytest | `tests/conftest.py` | `db` inserts a done appointment and flips `is_archived`. No archive screen in this feature |

### Integration Points

| System | Integration Method |
| --- | --- |
| PostgreSQL | `db/init/008_crm.sql` creates `origins`, seeds the nine Mega Vet names, adds `tutors.origin_id` and `tutors.is_archived` |
| Agenda | Read-only ORM filter on `agenda_appointments`. Completed means `schedule_set = done` and `deleted_at is null` |
| client-chart | Owns the wizard and the archive/restore actions. This feature reads `is_archived` and does not add those screens. client-chart later writes the same two columns |
| intelligence | May read these segments later. No home-panel widget here |
| AD-008 origin list | Not a constraint. The catalog is editable. The five old names are not a ceiling |

---

## Components

### DDL `008_crm.sql`

- **Purpose**: Origin catalog and the two tutor columns the filter needs.
- **Location**: `db/init/008_crm.sql`
- **Interfaces**:
  - `origins` (`id`, `tenant_id`, `name` text not null)
  - Unique index on `(tenant_id, lower(name))`
  - Seed for tenant slug `megavet` only, these names: Facebook, storefront, Google, friend referral, vet referral, Instagram, flyer, radio, magazine
  - `tutors.origin_id` nullable FK to `origins`
  - `tutors.is_archived` boolean not null default false
- **Dependencies**: `005` tutors, `004` Mega Vet tenant. Does not create appointment tables
- **Reuses**: Mega Vet slug from `004`

### ORM

- **Purpose**: `Origin` model and the two new tutor columns.
- **Location**: `main/models/crm.py` for `Origin`. Column maps on `Tutor` in `main/models/tutors_pets.py`
- **Interfaces**: `Origin.id`, `tenant_id`, `name`. `Tutor.origin_id`, `Tutor.is_archived`
- **Dependencies**: `Base`
- **Reuses**: export `Origin` from `main/models/__init__.py`

### Clock and band helper

- **Purpose**: Calendar-month and calendar-year edges, with a frozen today in tests.
- **Location**: `main/crm/clock.py`, `main/crm/lifecycle.py`
- **Interfaces**:
  - `today() -> date` returns `date.today()`
  - `shift_calendar(day, months=0, years=0) -> date` moves by calendar months and years. The day clamps to the last day of the target month
  - `FORMULA_LESS = ("active clients", "needs attention", "abandoned")`
  - `RANGED` predicates below. They take the last completed visit date, `is_archived`, and `today`
- **Dependencies**: stdlib `datetime` only
- **Reuses**: nothing from an external calendar library
- **Band edges** for a non-archived client whose last done `appointment_date` is `V`, and `T = today()`:
  - `returned less than 1 month`: `V > shift(T, months=-1)`
  - `no return 1 to 3 months`: `V <= shift(T, months=-1)` and `V > shift(T, months=-3)`
  - `3 to 6 months`: `V <= shift(T, months=-3)` and `V > shift(T, months=-6)`
  - `6 months to 1 year`: `V <= shift(T, months=-6)` and `V > shift(T, years=-1)`
  - `1 to 2 years`: `V <= shift(T, years=-1)` and `V > shift(T, years=-2)`
  - `2 to 3 years`: `V <= shift(T, years=-2)` and `V > shift(T, years=-3)`
  - `3 to 5 years`: `V <= shift(T, years=-3)` and `V > shift(T, years=-5)`
  - `more than 5 years`: `V <= shift(T, years=-5)`
  - Archived tutors match none of those eight
  - `V is None` matches none of those eight
  - The older edge is inclusive. The newer edge belongs to the newer band. A visit exactly one calendar month before `T` is in `no return 1 to 3 months`, not in `returned less than 1 month`
- **Formula-less labels**: the helper records that those three labels do not take a visit date. The route must not query `agenda_appointments` when one of them is selected, and it returns an empty page. That is the stand-in until a later approved spec shows a predicate. It is not a day count.

### Origin routes

- **Purpose**: Editable catalog. Rename keeps the same id so clients show the new name. Delete of an origin a client still uses is 409.
- **Location**: `main/routes/crm_origins.py`
- **Interfaces**:
  - `GET /v1/crm/origins/` — `crm:read`, paginated, the tenant's rows
  - `POST /v1/crm/origins/` — `crm:manage`, body `{name}` → 201
  - `PATCH /v1/crm/origins/{id}` — `crm:manage`, body `{name}`
  - `DELETE /v1/crm/origins/{id}` — `crm:manage`
  - `PUT /v1/crm/clients/{tutor_id}/origin` — `crm:manage`, body `{origin_id}`. This is the client origin field, not the client wizard
- **Dependencies**: tutors in the tenant, unique index
- **Reuses**: tenant 404, `extra=forbid`
- **Rules**: strip name. Blank → 422. Case-insensitive duplicate in the tenant → 409, including a second `magazine` on Mega Vet. Rename updates `origins.name` only. Clients keep `origin_id`, so the joined name changes. Delete when any tutor in the tenant has that `origin_id` → 409. Delete when unused removes the row. `origin_id` must be an origin in the tenant, else 404. A body that includes `crm_status`, `lifecycle`, `lead`, `active`, or `inactive` → 422 because the schema forbids extra and write-only status fields. Last rename wins. No version column.

### Lifecycle routes

- **Purpose**: Offer the twelve labels and return the tutors that match the selected one.
- **Location**: `main/routes/crm_clients.py`
- **Interfaces**:
  - `GET /v1/crm/lifecycle-labels` — `crm:read`. Exactly these strings, in this order: `active clients`, `returned less than 1 month`, `no return 1 to 3 months`, `3 to 6 months`, `6 months to 1 year`, `needs attention`, `1 to 2 years`, `2 to 3 years`, `abandoned`, `3 to 5 years`, `more than 5 years`, `archived`
  - `GET /v1/crm/clients/` — `crm:read`. Query `lifecycle` (required), `origin_id` optional, `page`, `limit`
- **Dependencies**: `clock.today`, `lifecycle.py`, `AgendaAppointment`, `Tutor`, `Pet`, `Origin`
- **Reuses**: `paginate` after the filtered select
- **Rules**:
  - Unknown `lifecycle` → 422
  - `archived` returns tutors with `is_archived` true, and does not require a visit
  - A ranged label uses the ORM: max `appointment_date` of done, non-deleted appointments on the tutor's pets, then the edges in the helper. Archived tutors are excluded. Tutors with no done appointment are excluded
  - A formula-less label returns `count` 0 and `results` `[]` and does not read appointment dates
  - When `origin_id` is present, the page is the intersection with `tutors.origin_id`
  - `is_active` is not an extra filter. Archive is `is_archived` only
  - Response tutor objects have `id`, `name`, `phone`, `origin_id`, `origin_name`, `is_archived`. They have no `crm_status` and no writable lifecycle
  - The select is SQLAlchemy `select` / `func.max`. No `text()`

### Pydantic schemas

- **Purpose**: Origin create/update and the client page. No manual status field.
- **Location**: `main/schemas/crm.py`
- **Interfaces**: `OriginCreate`, `OriginUpdate`, `OriginSchema`, `OriginPage`, `ClientOriginAssign`, `CrmClientSchema`, `CrmClientPage`. `model_config extra=forbid`
- **Dependencies**: pydantic v2
- **Reuses**: tutor page envelope

### Pytest

- **Purpose**: Band math with a fixed today, and HTTP proofs for every CRM criterion.
- **Location**: `tests/test_crm_lifecycle.py`, `tests/test_crm.py`
- **Interfaces**: unit tests call `shift_calendar` and the ranged predicate. API tests monkeypatch `main.crm.clock.today` and insert done appointments through the `db` fixture
- **Dependencies**: agenda tables and model already migrated
- **Reuses**: `make_staff`, `admin_headers`, `db`

### Web CRM UI

- **Purpose**: The filter and the origin catalog. Labels on the wire stay the English spec strings.
- **Location**:
  - `web/app/service/endpoints/crm.ts`
  - `web/app/(app)/crm/page.tsx`
  - `web/app/(app)/crm/origins/page.tsx`
  - Nav entry in `web/app/(app)/layout.tsx`
- **Interfaces**: query keys `["crm-clients", lifecycle, originId]`, `["crm-origins"]`. Origin writes require `crm:manage` on the client
- **Dependencies**: BFF
- **Reuses**: tutors list density
- **Copy**: the select options are the twelve API strings, untranslated. Empty page: `Nenhum cliente neste filtro.` Chrome link label: `CRM`

---

## Data Models

### Origin

```python
id: int
tenant_id: int
name: str  # unique per tenant, case-insensitive
```

**Relationships**: many tutors may point at one origin. Seeded only for Mega Vet. Other tenants start empty and add rows through the API.

### Tutor columns this feature adds

```python
origin_id: int | None
is_archived: bool  # default False
```

**Relationships**: `origin_id` references `origins` in the same tenant. `is_archived` is the archived lifecycle, not `is_active`. CRM writes `origin_id` through the assign route. CRM does not write `is_archived`. Tests and, later, client-chart set that flag.

### Completed visit (read model, not a CRM table)

```python
# agenda_appointments row CRM reads
schedule_set: Literal["done"]
deleted_at: None
appointment_date: date
pet_id -> pets.tutor_id
```

**Relationships**: last completed visit is the max `appointment_date` among those rows for the tutor's pets. CRM has no visit table of its own.

---

## Error Handling Strategy

| Error Scenario | Handling | User Impact |
| --- | --- | --- |
| No valid access JWT | 401 | Redirect to login |
| Missing `crm:read` on a read, or `crm:manage` on a write | 403 | Catalog write controls hidden without `crm:manage` |
| Blank origin name | 422 | Form stays editable |
| Duplicate origin name, any case | 409 | The existing row stays |
| Delete origin still referenced | 409 | The origin stays on the client |
| Unknown lifecycle label | 422 | The filter does not guess a band |
| Forbidden status keys on assign or origin write | 422 | No `lead` / `active` / `inactive` is stored |
| Origin or tutor in another tenant | 404 | No cross-tenant body |
| Formula-less label | 200 and an empty page | The control still lists the label |
| Client with no done appointment | Omitted from ranged bands | They can still match `archived` when the flag is set |

---

## Risks & Concerns

| Concern | Location (file:line) | Impact | Mitigation |
| --- | --- | --- | --- |
| Tutors have no origin and no archive flag | `main/models/tutors_pets.py:19` | The filter and the rename rule need both | `008` adds `origin_id` and `is_archived`. No wizard and no archive screen. client-chart reuses these columns |
| Completed visit depends on agenda rows that do not exist until agenda ships | `main/models/appointment.py:9` | Reading the lab `appointments` table would use `starts_at` and no done set | CRM reads `agenda_appointments` only. Execute agenda before these tasks. Lab `Appointment` stays untouched |
| Three labels have no shown formula | `.specs/features/crm-basic/spec.md` | A day count would invent the predicate the spec forbids | Those three return an empty page and do not read visit dates. The labels stay on the control |
| `is_active` already means soft-deactivated tutor | `main/models/tutors_pets.py:29` | Using it as archived would mix two flags | Archived is `is_archived` only |
| Case-insensitive uniqueness needs an expression index | `db/init/` | Two routes checking in Python can race | Unique index on `(tenant_id, lower(name))`. The route maps the integrity error to 409 |
| No captures | `.specs/features/crm-basic/` | No pixel proof | API tests for the bands. Walk for the filter and the catalog screens |

---

## Tech Decisions

| Decision | Choice | Rationale |
| --- | --- | --- |
| Lifecycle storage | Derived, not a column | The spec forbids a manual lead, active, or inactive value |
| Completed visit | Read agenda `schedule_set = done` and `appointment_date` | Agenda owns the visit. CRM does not store a second clock |
| Formula-less labels | Listed, empty result, no date query | No day count was shown |
| Month length | `shift_calendar`, not 30-day steps | The labels say months and years |
| Band edges | Older inclusive, newer exclusive | Stops one client matching two ranged labels |
| Archived | `tutors.is_archived`, excluded from ranged bands | The flag is not the ranged clock. Yesterday plus archived is archived only |
| Origins | Tenant catalog, Mega Vet seed of nine names | Observed names, not a closed enum, and not the AD-008 five |
| Client origin field | `PUT /v1/crm/clients/{id}/origin` | One field so rename and delete-in-use are reachable. Not the five-step wizard |
| Uniqueness race | Database unique index | Matches the 409 assumption |
| Today | `main.crm.clock.today`, monkeypatched in tests | The spec's independent test uses a fixed today. The public API does not grow an `as_of` parameter |
| Permissions | Existing `crm:read` and `crm:manage` | AD-009. No 258-name catalog |
| HTTP and ORM | `/v1/crm/...`, SQLAlchemy `select` | AD-014 and AD-015. No SAQ import |

Feature-local. No new `AD-NNN`.
