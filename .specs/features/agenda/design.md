# Agenda Design

**Spec**: `.specs/features/agenda/spec.md`
**Status**: Draft

---

## Architecture Overview

Agenda is the clinic scheduling surface on the existing Compose unit (`main` FastAPI, `web` Next.js, PostgreSQL). It conforms to AD-014 (versioned REST under `/v1`, Bearer JWT, per-route scopes, no SAQ packages), AD-015 (SQLAlchemy 2 async ORM, no `text()` in routes), AD-009 (one group per staff user, scopes already on the access JWT), and AD-017 (only the behavior the agenda spec states).

The lab drill stays where it is: `POST/GET /appointments` in `main/routes/appointments.py` and the `appointments` table. Product scheduling is a new table, `agenda_appointments`, mounted at `/v1/appointments`. The lab overlap TODO is not the product rule. The spec allows two appointments to share a professional and a time, so this feature adds no exclusion constraint.

Visit-type status labels are rows the clinic saves. This design does not ship a built-in status list. The upcoming/done split is a separate stored set, `schedule_set`, with only the two words the spec uses (`upcoming`, `done`). It is not a clinical status name. CRM-basic, later, treats `schedule_set = done` as the completed visit and reads `appointment_date`. This feature does not build hospitalization, package sales, or the client wizard.

```mermaid
sequenceDiagram
  participant UI as Next.js /agenda
  participant API as FastAPI /v1
  participant DB as PostgreSQL

  UI->>API: POST /v1/appointments Bearer JWT
  API->>API: require_scopes(appointment:manage)
  API->>DB: ORM load visit type, status, staff, tutor, pet
  API->>DB: insert agenda_appointments
  API-->>UI: 201 phone, breed, active_packages []
  UI->>API: GET /v1/appointments?span&on&set&view
  API->>API: require_scopes(appointment:read)
  API->>DB: ORM filter tenant, span, schedule_set, deleted_at
  API-->>UI: page of the same rows for summary and full
```

```mermaid
flowchart LR
  subgraph web
    board["/agenda"]
    form["/agenda/new and /agenda/id"]
    types["/agenda/visit-types"]
    settings["/agenda/settings"]
    scale["/agenda/scale"]
  end
  subgraph api
    appt["/v1/appointments"]
    vt["/v1/visit-types"]
    ags["/v1/agenda-settings"]
    sh["/v1/shift-scale"]
  end
  subgraph db
    AA[agenda_appointments]
    VT[visit_types]
    AS[agenda_settings]
    SC[shift_month_confirmations]
  end
  board --> appt
  form --> appt
  types --> vt
  settings --> ags
  scale --> sh
  appt --> AA
  vt --> VT
  ags --> AS
  sh --> SC
  AA --> VT
```

**Where the rules run:** span windows, upcoming versus done, duration bounds, visit-type status membership, client resolution, animal link, professional tenant check, settings day order, and the month confirmation all run in the API (pytest). Summary versus full does not change the row set. The browser only switches controls, paints empty, loading, and error, and hides write actions when `GET /v1/me` lacks `appointment:manage`. `active_packages` is computed in the API and is an empty list in this feature.

**Week window (unobserved in the spec):** the API owns it. A week is Monday through Sunday containing the anchor date `on`. A month is the calendar month of `on`. A day is `on` alone. Inclusive on both ends.

---

## Code Reuse Analysis

### Existing Components to Leverage

| Component | Location | How to Use |
| --- | --- | --- |
| Scope constants | `main/auth/deps.py` `Scopes.APPOINTMENT_READ` / `APPOINTMENT_MANAGE` | Route guards. Do not add permission strings |
| `require_scopes` | `main/auth/deps.py` | Every product agenda route. Missing Bearer is 401. Missing scope is 403 |
| Pagination | `main/pagination.py` `page_params` | `page` and `limit`, `limit` at most 100. Above 100 is 422 from `Query(le=100)`, not a clamp |
| Tenant 404 | `main/routes/tutors.py` `get_tenant_tutor` | Same shape for an appointment, visit type, or settings row in another tenant |
| Tutor and pet rows | `main/models/tutors_pets.py` | Client is a `tutors` row. Animal is a `pets` row. Phone and breed are read from those columns |
| Staff row | `main/models/staff_rbac.py` `staff_users` | Professional must be a staff user in the JWT tenant |
| Page envelope | `main/schemas/tutors.py` | `count`, `next`, `previous`, `results` |
| Router mount | `main/routes/__init__.py` | Add `/v1/...` routers. Leave the lab `/appointments` include as it is |
| Permission seed | `db/init/004_staff_rbac_seed.sql` | `appointment:read` and `appointment:manage` already exist |
| Web BFF | `web/app/bff/`, `web/app/service/endpoints/api.ts` | Same `bff` client and Bearer session |
| Staff UI density | `web/app/(app)/tutors/page.tsx`, `web/app/(app)/staff/page.tsx` | List, form, toast, scope-gated buttons |
| App nav | `web/app/(app)/layout.tsx` | Add an Agenda link |
| Pytest fixtures | `tests/conftest.py` `client`, `db`, `make_staff`, `admin_headers`, `bearer` | Auth and a direct session for `chart_number` and `deleted_at` |
| Lab appointment test | `tests/test_appointments.py` | Must keep passing against `/appointments` |

### Integration Points

| System | Integration Method |
| --- | --- |
| PostgreSQL | `db/init/007_agenda.sql` creates product tables and adds nullable `pets.chart_number`. It does not alter lab `appointments` |
| Tutors and pets | Resolve the client from `tutors.name` or `pets.chart_number`. Persist `pet_id`. Do not add the client wizard or animal form |
| Packages | `active_packages_for(tutor_id)` returns `[]`. No package table. `sales-pos` fills this read later |
| CRM-basic | Reads `agenda_appointments` where `schedule_set = done` and `deleted_at` is null. Agenda does not import CRM |
| client-chart | Later write path for `pets.chart_number`. This feature only reads it |
| Groups | No catalog change. One group per user stays in staff-rbac |

---

## Components

### DDL `007_agenda.sql`

- **Purpose**: Product scheduling tables, separate from the lab `appointments` table.
- **Location**: `db/init/007_agenda.sql`
- **Interfaces**:
  - `visit_types` (`id`, `tenant_id`, `name`, `agenda_flow` text null, `attendance_model` text null)
  - `visit_type_statuses` (`id`, `visit_type_id`, `label` text). Unique `(visit_type_id, label)`
  - `visit_type_areas` (`visit_type_id`, `area` text). Check `area` in `Bath and groom`, `Clinic`, `Pet shop`
  - `agenda_appointments` (`id`, `tenant_id`, `visit_type_id`, `visit_type_status_id`, `professional_id` FK `staff_users`, `tutor_id`, `pet_id`, `appointment_date` date, `start_time` time, `duration_minutes` int, `recurring` boolean not null default false, `schedule_set` text not null default `upcoming` check in `upcoming`/`done`, `deleted_at` timestamptz null, `created_at`)
  - `agenda_settings` (`id`, `tenant_id`, `description` text, `recurring_block` text null, `interval` text null)
  - `agenda_setting_days` (`agenda_setting_id`, `day_label` text, `start_time` time, `end_time` time)
  - `agenda_setting_users` (`agenda_setting_id`, `staff_user_id`)
  - `shift_month_confirmations` (`tenant_id`, `year`, `month`, `confirmed_at`, `staff_user_id`). Unique `(tenant_id, year, month)`
  - `pets.chart_number` text null. No uniqueness. No animal form
- **Dependencies**: `004` tenants and staff, `005` tutors and pets
- **Reuses**: existing primary keys on `tutors`, `pets`, `staff_users`

### ORM models

- **Purpose**: Mapped columns for the tables above. Routes query these models, not `text()`.
- **Location**: `main/models/agenda.py`
- **Interfaces**: `VisitType`, `VisitTypeStatus`, `VisitTypeArea`, `AgendaAppointment`, `AgendaSetting`, `AgendaSettingDay`, `AgendaSettingUser`, `ShiftMonthConfirmation`
- **Dependencies**: `Base`, `007`
- **Reuses**: export from `main/models/__init__.py`. Lab `Appointment` stays mapped to `appointments`

### Active-package read

- **Purpose**: The appointment payload shows packages already marked active. This feature does not sell them.
- **Location**: `main/agenda/packages.py`
- **Interfaces**: `async def active_packages_for(session, tenant_id: int, tutor_id: int) -> list` returns `[]`
- **Dependencies**: none beyond the session signature, so `sales-pos` can replace the body later
- **Reuses**: nothing from a package table, because none exists

### Visit-type routes

- **Purpose**: Catalog the clinic edits. Names are ordinary rows, including the observed names and any other non-blank name.
- **Location**: `main/routes/visit_types.py`
- **Interfaces**:
  - `GET /v1/visit-types/` — `appointment:read`, paginated
  - `POST /v1/visit-types/` — `appointment:manage`. Body: `name`, `agenda_flow` optional text, `attendance_model` optional text, `areas` list, `statuses` list of labels
  - `GET /v1/visit-types/{id}` — `appointment:read`
- **Dependencies**: ORM models, `require_scopes`, `paginate`
- **Reuses**: tutor list/create and 404 pattern
- **Rules**: strip `name`; blank is 422 and nothing is stored. Each area, when present, must be one of the three spec strings; any other string is 422. `agenda_flow` and `attendance_model` are stored as given, including values that are not in any fixed list. Status labels are stored as given. No seed of the eleven observed names and no built-in status rows.

### Appointment routes

- **Purpose**: Create, list, update, and soft-delete one booking.
- **Location**: `main/routes/agenda_appointments.py`
- **Interfaces**:
  - `POST /v1/appointments/` — `appointment:manage` → 201
  - `GET /v1/appointments/` — `appointment:read`. Query: `span` `day|week|month`, `on` date, `set` `upcoming|done`, `view` `summary|full`, `page`, `limit`
  - `GET /v1/appointments/{id}` — `appointment:read`
  - `PUT /v1/appointments/{id}` — `appointment:manage`. Same required fields as create
  - `DELETE /v1/appointments/{id}` — `appointment:manage`. Sets `deleted_at`. Row remains
- **Dependencies**: visit type, staff, tutor, pet, `active_packages_for`
- **Reuses**: `page_params`, tenant 404
- **Create and update body**: `visit_type_id`, `duration_minutes`, `appointment_date`, `professional_id`, `start_time`, `visit_type_status_id`, exactly one of `client_name` or `chart_number`, `animal_id`, `recurring` default false, `schedule_set` default `upcoming`. Extra keys are forbidden.
- **Rules, all in this module before commit**:
  - Missing visit type, date, professional, start, status, client selector, or animal → 422 and no insert
  - Both client selectors, or neither → 422
  - `duration_minutes` under 5, over 720, or not a multiple of 5 → 422
  - Status id must belong to the selected visit type. If that type has no status rows, 422, and the handler does not look up a built-in list
  - `client_name` matches `lower(tutors.name)` in the tenant. Zero or more than one tutor → 422
  - `chart_number` matches `pets.chart_number` exactly. Distinct tutor ids must be exactly one, else 422
  - `animal_id` must be a pet of that tutor in the tenant, else 422
  - `professional_id` must be a `staff_users` row in the tenant, else 422
  - `recurring` false stores one row with `recurring` false. `recurring` true stores one row with `recurring` true. No extra occurrence rows
  - Overlap is allowed. Two commits for the same professional and time both succeed
  - No version column. A later PUT replaces the earlier one
  - Response includes `client_phone` from `tutors.phone`, `animal_breed` from `pets.breed` (null when unset), and `active_packages` from `active_packages_for`
  - List filters `tenant_id`, `deleted_at is null`, `appointment_date` inside the span, and `schedule_set`. `view=summary` and `view=full` return the same ids and the same fields
  - Other tenant, missing id, or already deleted → 404
  - One `session.commit` per successful save. A 422 path does not commit

### Agenda settings routes

- **Purpose**: Store the observed settings block. `interval` and `recurring_block` stay unstructured text because their inner fields were not opened.
- **Location**: `main/routes/agenda_settings.py`
- **Interfaces**:
  - `GET /v1/agenda-settings/` — `appointment:read`, paginated
  - `POST /v1/agenda-settings/` — `appointment:manage`
- **Dependencies**: staff users in the tenant
- **Reuses**: paginate, 422 validation style
- **Body**: `description`, `recurring_block` optional text, `interval` optional text, `days` as `{day_label, start_time, end_time}`, `user_ids`. Blank description → 422. A day whose `end_time` is strictly before `start_time` → 422. Equal times are stored. Each `user_id` must be staff in the tenant, else 422. `day_label` is stored as given. No weekday enum.

### Shift scale routes

- **Purpose**: Month view and confirm-whole-month. No detail screen and no extra fields.
- **Location**: `main/routes/shift_scale.py`
- **Interfaces**:
  - `GET /v1/shift-scale/{year}/{month}` — `appointment:read`. Body keys only `year`, `month`, `confirmed`, `confirmed_at`
  - `POST /v1/shift-scale/{year}/{month}/confirmation` — `appointment:manage`. Upserts the one confirmation row
- **Dependencies**: caller staff id
- **Reuses**: tenant from the JWT
- **Rules**: `month` outside 1–12 → 422. Response schema has no detail keys. A second confirm updates `confirmed_at` on the same row.

### Pydantic schemas

- **Purpose**: Contracts with `extra=forbid`.
- **Location**: `main/schemas/visit_types.py` for the catalog. `main/schemas/agenda.py` for appointments, settings, and the shift scale
- **Interfaces**: create, update, and page models for the routes above. `schedule_set` is only `upcoming` or `done`. Area strings are only the three spec values. `agenda_flow` and `attendance_model` are `str | None`, not enums
- **Dependencies**: pydantic v2
- **Reuses**: tutor page envelope

### Pytest

- **Purpose**: Prove every agenda acceptance criterion that is an API outcome, plus the three edge cases. UI empty, loading, and error are walks.
- **Location**: `tests/test_agenda.py`
- **Interfaces**: httpx client from `tests/conftest.py`. Chart number and the surviving deleted row are set or read through the `db` fixture, not through a new animal form
- **Dependencies**: Mega Vet tenant, `make_staff`, `admin_headers`
- **Reuses**: `tests/test_appointments.py` stays red/green on the lab route and is part of the full gate

### Web Agenda UI

- **Purpose**: Staff screens for the same rules. No capture file, so layout is the existing app density, not a copied calendar grid.
- **Location**:
  - `web/app/service/endpoints/agenda.ts`
  - `web/app/(app)/agenda/page.tsx` — span, set, view, empty, loading, error with retry
  - `web/app/(app)/agenda/new/page.tsx` — create
  - `web/app/(app)/agenda/[id]/page.tsx` — update and delete
  - `web/app/(app)/agenda/visit-types/page.tsx`
  - `web/app/(app)/agenda/settings/page.tsx`
  - `web/app/(app)/agenda/scale/page.tsx` — month and confirm. No detail form
  - Nav entry in `web/app/(app)/layout.tsx`
- **Interfaces**: React Query keys `["agenda", span, on, set, view]`. Write controls render only when scopes include `appointment:manage`
- **Dependencies**: BFF session
- **Reuses**: tutors page loading copy `Carregando...`, toast, form fields
- **Copy**: empty state `Nenhum agendamento neste período.` Error `Não foi possível carregar a agenda.` with button `Tentar de novo`. Lifecycle and status identifiers are not translated. Visit-type status options are the labels returned for that type. The page does not embed a fallback status list.

---

## Data Models

### VisitType

```python
id: int
tenant_id: int
name: str
agenda_flow: str | None
attendance_model: str | None
areas: list[str]  # Bath and groom | Clinic | Pet shop
statuses: list[str]  # labels the clinic saved
```

**Relationships**: one visit type has many status labels and many area rows. Appointments point at one type and one of its status rows.

### AgendaAppointment

```python
id: int
tenant_id: int
visit_type_id: int
visit_type_status_id: int
professional_id: int  # staff_users.id
tutor_id: int
pet_id: int
appointment_date: date
start_time: time
duration_minutes: int  # 5 through 720, step 5
recurring: bool
schedule_set: Literal["upcoming", "done"]
deleted_at: datetime | None
client_phone: str  # response only, from tutors.phone
animal_breed: str | None  # response only, from pets.breed
active_packages: list  # response only, [] in this feature
```

**Relationships**: belongs to one tenant, one tutor (the spec's client), one pet (the spec's animal), one staff user, one visit type, and one status row of that type. CRM reads done, non-deleted rows. The date it reads is `appointment_date`.

### AgendaSetting

```python
id: int
tenant_id: int
description: str
recurring_block: str | None
interval: str | None
days: list[dict]  # day_label, start_time, end_time
user_ids: list[int]
```

**Relationships**: days and users are child rows. Users reference `staff_users` in the same tenant.

### ShiftMonthConfirmation

```python
tenant_id: int
year: int
month: int
confirmed: bool  # response
confirmed_at: datetime | None
```

**Relationships**: one row per tenant and month. No child detail.

---

## Error Handling Strategy

| Error Scenario | Handling | User Impact |
| --- | --- | --- |
| No Bearer or invalid access JWT | 401 from `require_scopes` | UI redirects to login, same as tutors |
| Missing `appointment:read` or `appointment:manage` | 403 | Write controls stay hidden when the scope is absent. A direct call still gets 403 |
| Missing required field, bad duration, unknown area, end before start, client not exactly one, animal not linked, professional outside the tenant, status not on the type, type with zero statuses | 422, no commit | Form shows the API error and can be sent again |
| Other tenant or missing appointment | 404 | No cross-tenant body |
| `limit` above 100 | 422 from `page_params` | List does not silently shrink the page |
| List request failed | UI error state and retry calling refetch | The board stays on the agenda route |
| Empty page | `count` 0 and the empty sentence | Not an error |
| Package read | Always `[]` | Save still returns 201 |

---

## Risks & Concerns

| Concern | Location (file:line) | Impact | Mitigation |
| --- | --- | --- | --- |
| Lab route has no auth and a comment that wants overlap rejected with 409 | `main/routes/appointments.py:24` | A product fix there would ban double booking, which the spec allows, and would change the lab drill | New `agenda_appointments` table and `/v1/appointments`. Do not edit the lab handler. Full gate still runs `tests/test_appointments.py` |
| Lab DDL says nothing stops overlap and `ends_at > starts_at` | `db/init/001_schema.sql:26` | Reusing that table would force a duration shape the product spec does not use | `007` does not alter `appointments` |
| Tutors have no chart number | `main/models/tutors_pets.py:35` | Name-or-chart resolution cannot see a number that is not stored | Nullable `pets.chart_number` in `007`. Agenda does not write it. Tests set it with the `db` fixture. client-chart, when approved, writes this column and does not add a second one |
| No package table | `main/models/` | The form cannot show real packages yet | `active_packages_for` returns `[]`. The create test covers the empty-package edge. `sales-pos` replaces the function later |
| Upcoming versus done has no observed membership rule | `.specs/features/agenda/spec.md` | A guessed clinical status or a "past means done" rule would invent data | `schedule_set` stores only `upcoming` or `done`. Create defaults to `upcoming`. Visit-type status labels stay free text |
| No captures | `.specs/features/agenda/` | Screen proofs cannot be pixel diffs | Walk proofs for empty, loading, and error. API tests for the row rules |
| `page_params` already rejects `limit` above 100 | `main/pagination.py:15` | The spec also allows clamping | Tech decision: reject, so agenda matches tutors |

---

## Tech Decisions

| Decision | Choice | Rationale |
| --- | --- | --- |
| Product table versus lab `appointments` | New `agenda_appointments` | Lab table is the overlap drill and has no tenant |
| HTTP shape | REST `/v1` and existing scopes | AD-014 and AD-009. No SAQ import. No new permission names |
| Persistence | SQLAlchemy ORM | AD-015. No `text()` in routes |
| Upcoming / done | Column `schedule_set` | The spec names the two sets and does not name the gesture or a status enum |
| Completed visit for CRM | `schedule_set = done` and `appointment_date` | CRM must read what agenda stores. Upcoming rows are not completed visits |
| Recurrence | One row, boolean `recurring` | Extra repeat fields were not listed |
| Delete | `deleted_at`, hidden from day, week, and month, GET 404 | The row may remain |
| Overlap | Allowed | No conflict rule was observed |
| `limit` above 100 | 422 | Existing `page_params` |
| Week start | Monday | The week boundary was not observed. The API, not the browser, chooses the dates |
| `interval` and `recurring_block` | Opaque text | Inner fields were not opened |
| Scale payload | `year`, `month`, `confirmed`, `confirmed_at` only | Detail screen was not opened |
| Packages | Empty list | Selling them is `sales-pos` |
| Chart number | Read `pets.chart_number` | The wizard that edits it is `client-chart` |
| Concurrency | Last write wins | No version token was observed |
| Create idempotency | Not idempotent | No idempotency key was observed |

Feature-local. No new `AD-NNN`. The active decisions above already cover REST, ORM, scopes, and parity.
