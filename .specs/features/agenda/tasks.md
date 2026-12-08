# Agenda Tasks

## Execution Protocol (MANDATORY -- do not skip)

Implement these tasks with the `tlc-spec-driven` skill: **activate it by name and follow its Execute flow and Critical Rules.** Do not search for skill files by filesystem path. The skill is the source of truth for the full flow (per-task cycle, sub-agent delegation, the walk, check_proofs, the Verifier and the screens sub-agent).

**If the skill cannot be activated, STOP and tell the user - do not proceed without it.**

---

**Design**: `.specs/features/agenda/design.md`
**Status**: Approved
**Approved**: 2026-12-07 - user: "tasks aprovadas"
**Build**: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`
**Run api**: `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v`

---

## Test Coverage Matrix

> Generated from codebase, project guidelines, and spec - confirm before Execute. Guidelines found: `README.md` (pytest via Compose; test names `test_<action>_when_<condition>`), `pytest.ini`, Ruff in `pyproject.toml`. UI has no capture file, so screen checks are walks.

| Code Layer | Required Test Type | Coverage Expectation | Location Pattern | Run Command |
| --- | --- | --- | --- | --- |
| Agenda routes and domain rules | integration | Every AGENDA AC that is an HTTP outcome, plus the three edge cases | `tests/test_agenda.py` | `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v` |
| ORM models / SQL DDL | none | Compose init applies `007` after `006`. Build gate | `main/models/agenda.py`, `db/init/007_agenda.sql` | build gate |
| Pydantic schemas | none | Rejected by route tests through `extra=forbid` | `main/schemas/visit_types.py`, `main/schemas/agenda.py` | build gate |
| Next.js agenda UI | none | Walks for empty, loading, and error. Lint | `web/app/(app)/agenda/**` | lint + walk |
| Client endpoints | none | Lint | `web/app/service/endpoints/agenda.ts` | lint |

## Gate Check Commands

> Generated from codebase - confirm before Execute.

| Gate Level | When to Use | Command |
| --- | --- | --- |
| Quick | After the first route slice | `docker compose exec -T api pytest tests/test_agenda.py -v` |
| Full | After appointment routes, and whenever the lab drill must stay green | `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v` |
| Build | DDL, models, schemas, and web tasks | `ruff check main tests; ruff format --check main tests; npm --prefix web run lint` |

---

## Checks

**C1** - Day, week, and month each return only appointments inside that window (AGENDA-01, AC 1)
Proof: run api | test_list_appointments_returns_day_week_and_month_when_read_scope PASSED

**C2** - Upcoming and done each return only that `schedule_set` (AGENDA-01, AC 2)
Proof: run api | test_list_appointments_filters_set_when_upcoming_or_done PASSED

**C3** - Summary and full return the same appointment ids (AGENDA-01, AC 3)
Proof: run api | test_list_appointments_returns_same_ids_when_summary_or_full PASSED

**C4** - An empty agenda shows an empty state (AGENDA-01, AC 4)
Proof: walk - /agenda with no rows shows Nenhum agendamento neste período.

**C5** - The agenda shows a loading state while the list request is in flight (AGENDA-01, AC 5)
Proof: walk - /agenda shows Carregando... before the list resolves

**C6** - A failed agenda request shows an error and a retry (AGENDA-01, AC 6)
Proof: walk - failed /agenda load shows Não foi possível carregar a agenda. and Tentar de novo calls the list again

**C7** - Agenda routes without a valid access JWT return HTTP 401 (AGENDA-01, AC 7)
Proof: run api | test_list_appointments_returns_401_when_no_token PASSED

**C8** - A caller without `appointment:read` receives HTTP 403 (AGENDA-01, AC 8)
Proof: run api | test_list_appointments_returns_403_when_missing_read_scope PASSED

**C9** - A complete booking returns HTTP 201 for the JWT tenant (AGENDA-02, AC 1)
Proof: run api | test_create_appointment_returns_201_when_required_fields_present PASSED

**C10** - A missing required field returns HTTP 422 and stores no row (AGENDA-02, AC 2)
Proof: run api | test_create_appointment_returns_422_when_required_field_missing PASSED

**C11** - Duration under 5 minutes, over 12 hours, or not a multiple of 5 returns HTTP 422 (AGENDA-02, AC 3)
Proof: run api | test_create_appointment_returns_422_when_duration_out_of_bounds PASSED

**C12** - A status is saved only when it belongs to the selected visit type (AGENDA-02, AC 4)
Proof: run api | test_create_appointment_returns_422_when_status_not_on_visit_type PASSED

**C13** - A visit type with no status rejects the save and does not invent a status list (AGENDA-02, AC 5)
Proof: run api | test_create_appointment_returns_422_when_visit_type_has_no_status PASSED

**C14** - Recurrence off stores one non-recurring row (AGENDA-02, AC 6)
Proof: run api | test_create_appointment_stores_one_row_when_recurrence_off PASSED

**C15** - Recurrence on stores one row marked recurring (AGENDA-02, AC 7)
Proof: run api | test_create_appointment_stores_one_recurring_row_when_recurrence_on PASSED

**C16** - Name or chart number resolves exactly one client in the tenant (AGENDA-02, AC 8)
Proof: run api | test_create_appointment_resolves_one_client_when_name_or_chart_number PASSED

**C17** - Zero matches or more than one match returns HTTP 422 (AGENDA-02, AC 9)
Proof: run api | test_create_appointment_returns_422_when_client_match_is_not_one PASSED

**C18** - The save response includes the client phone, the animal breed, and active packages (AGENDA-02, AC 10)
Proof: run api | test_create_appointment_returns_phone_breed_and_packages_when_client_resolved PASSED

**C19** - An animal that is not linked to the resolved client returns HTTP 422 (AGENDA-02, AC 11)
Proof: run api | test_create_appointment_returns_422_when_animal_not_linked PASSED

**C20** - A professional who is not staff in the tenant returns HTTP 422 (AGENDA-02, AC 12)
Proof: run api | test_create_appointment_returns_422_when_professional_not_in_tenant PASSED

**C21** - A caller without `appointment:manage` receives HTTP 403 on create (AGENDA-02, AC 13)
Proof: run api | test_create_appointment_returns_403_when_missing_manage_scope PASSED

**C22** - Duration rejection is enforced by the API (AGENDA-02, AC 14)
Proof: run api | test_create_appointment_rejects_duration_in_api_when_browser_is_absent PASSED

**C23** - A visit type with a non-blank name stores name, agenda flow, areas, statuses, and attendance model (AGENDA-03, AC 1)
Proof: run api | test_create_visit_type_returns_201_when_name_present PASSED

**C24** - A blank visit-type name returns HTTP 422 (AGENDA-03, AC 2)
Proof: run api | test_create_visit_type_returns_422_when_name_blank PASSED

**C25** - The observed name return is stored as an ordinary row (AGENDA-03, AC 3)
Proof: run api | test_create_visit_type_stores_row_when_name_is_return PASSED

**C26** - A name outside the observed list is stored too (AGENDA-03, AC 4)
Proof: run api | test_create_visit_type_stores_row_when_name_is_outside_observed_list PASSED

**C27** - An area other than Bath and groom, Clinic, or Pet shop returns HTTP 422 (AGENDA-03, AC 5)
Proof: run api | test_create_visit_type_returns_422_when_area_unknown PASSED

**C28** - Agenda flow and attendance model accept free text (AGENDA-03, AC 6)
Proof: run api | test_create_visit_type_stores_flow_when_value_is_free_text PASSED

**C29** - Agenda settings with a description store the block, the interval, the days, and the users (AGENDA-04, AC 1)
Proof: run api | test_create_agenda_settings_returns_201_when_description_present PASSED

**C30** - A blank settings description returns HTTP 422 (AGENDA-04, AC 2)
Proof: run api | test_create_agenda_settings_returns_422_when_description_blank PASSED

**C31** - A day whose end is before its start returns HTTP 422 (AGENDA-04, AC 3)
Proof: run api | test_create_agenda_settings_returns_422_when_day_end_before_start PASSED

**C32** - The shift scale returns a month view (AGENDA-04, AC 4)
Proof: run api | test_get_shift_scale_returns_month_when_read_scope PASSED

**C33** - Confirming the month stores that confirmation (AGENDA-04, AC 5)
Proof: run api | test_confirm_shift_scale_stores_month_when_manage_scope PASSED

**C34** - The month payload has no scale-detail fields (AGENDA-04, AC 6)
Proof: run api | test_get_shift_scale_omits_detail_fields_when_month_loaded PASSED

**C35** - Update applies the same required-field rules as create (AGENDA-05, AC 1)
Proof: run api | test_update_appointment_returns_422_when_required_field_missing PASSED

**C36** - Delete hides the appointment from day, week, and month (AGENDA-05, AC 2)
Proof: run api | test_delete_appointment_hides_row_from_views_when_manage_scope PASSED

**C37** - Another tenant or a missing appointment returns HTTP 404 (AGENDA-05, AC 3)
Proof: run api | test_get_appointment_returns_404_when_other_tenant_or_missing PASSED

**C38** - Two saves of the same appointment keep the last write (edge)
Proof: run api | test_update_appointment_keeps_second_write_when_two_saves PASSED

**C39** - `limit` above 100 is rejected (edge)
Proof: run api | test_list_appointments_returns_422_when_limit_above_100 PASSED

**C40** - A client with no active package still saves, and `active_packages` is empty (edge)
Proof: run api | test_create_appointment_returns_201_when_active_packages_empty PASSED

**C41** - A saved professional missing from the first staff page stays selected
Proof: `node --experimental-strip-types --test "web/app/(app)/agenda/professional-options.test.ts"`

---

## Execution Plan

Phases run in order. Each diagram edge is a `Depends on` link. Tasks inside a phase run in that order.

### Phase 1: Foundation

```
T1 → T2 → T3 → T4
```

### Phase 2: Catalog and booking

```
T4 → T5 → T6 → T7
```

### Phase 3: Change, settings, scale

```
T7 → T8 → T9 → T10
```

### Phase 4: Appointment screens

```
T10 → T11 → T12 → T13 → T14
```

### Phase 5: Catalog screens

```
T14 → T15 → T16 → T17 → T18
```

---

## Task Breakdown

### T1: Agenda DDL

**What**: Add product scheduling tables and nullable `pets.chart_number` without altering lab `appointments`.
**Where**: `db/init/007_agenda.sql`
**Depends on**: None
**Reuses**: `db/init/005_tutors_pets.sql` tutors, pets, and staff from `004`
**Requirement**: AGENDA-02, AGENDA-03, AGENDA-04

**Done when**:

- [x] Tables match the design, including `schedule_set` limited to `upcoming` and `done`, and areas limited to the three spec strings
- [x] Lab `appointments` is unchanged
- [x] A fresh volume applies `007` after `006`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add scheduling tables separate from the lab drill`

---

### T2: Agenda ORM models

**What**: Map the `007` tables with SQLAlchemy 2 `Mapped` columns.
**Where**: `main/models/agenda.py`
**Depends on**: T1
**Reuses**: `main/models/base.py`
**Requirement**: AGENDA-02

**Done when**:

- [x] Models cover visit types, statuses, areas, appointments, settings, days, users, and shift confirmations
- [x] Models are exported from `main/models/__init__.py`
- [x] Lab `Appointment` still maps to `appointments`
- [x] `Pet.chart_number` is mapped so agenda can resolve a client by chart number

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): map scheduling tables with the async ORM`

---

### T3: Visit-type schemas

**What**: Pydantic create and page schemas for visit types. Areas are the three spec strings. Flow and attendance model are free text.
**Where**: `main/schemas/visit_types.py`
**Depends on**: T2
**Reuses**: `main/schemas/tutors.py` page envelope and `extra=forbid`
**Requirement**: AGENDA-03

**Done when**:

- [x] Blank-stripped name is required
- [x] No enum of agenda-flow or attendance-model values
- [x] No built-in status list on the schema

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add visit-type request and response schemas`

---

### T4: Appointment, settings, and scale schemas

**What**: Pydantic contracts for bookings, settings, and the month confirmation payload.
**Where**: `main/schemas/agenda.py`
**Depends on**: T3
**Reuses**: `main/schemas/visit_types.py` page envelope
**Requirement**: AGENDA-02, AGENDA-04, AGENDA-05

**Done when**:

- [x] Create requires the spec fields and exactly one of `client_name` or `chart_number`
- [x] `schedule_set` accepts only `upcoming` and `done`, default `upcoming`
- [x] Shift-scale response fields are only `year`, `month`, `confirmed`, and `confirmed_at`
- [x] Settings and scale models are in this same module. `interval` and `recurring_block` stay text

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add appointment, settings, and scale schemas`

---

### T5: Visit-type routes and tests

**What**: `GET/POST /v1/visit-types` with scopes, tenant 404, and the catalog rules.
**Where**: `main/routes/visit_types.py`
**Depends on**: T4
**Reuses**: `main/routes/tutors.py`, `require_scopes`, `paginate`
**Requirement**: AGENDA-03

**Done when**:

- [x] Router is mounted at `/v1/visit-types`
- [x] Tests in `tests/test_agenda.py` cover the six visit-type outcomes
- [x] Gate passes: `docker compose exec -T api pytest tests/test_agenda.py -v`
- [x] Test count: 6 tests pass

**Tests**: integration
**Status**: Done
**Gate**: quick
**Commit**: `feat(agenda): add the visit-type catalog API`

---

### T6: Create appointment route and tests

**What**: `POST /v1/appointments` validates duration, status, client, animal, and professional, then returns phone, breed, and an empty package list.
**Where**: `main/routes/agenda_appointments.py`
**Depends on**: T5
**Reuses**: `main/agenda/packages.py` returning `[]`, tutor and pet ORM, `staff_users`
**Requirement**: AGENDA-02

**Done when**:

- [x] One commit on success. A 422 path does not insert
- [x] Recurrence stores one row. Overlap is allowed
- [x] Tests cover the create outcomes, the API-only duration rejection, and the empty package list
- [x] Gate passes: `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v`
- [x] Test count: 15 new tests pass, and the lab appointment test still passes

**Tests**: integration
**Status**: Done
**Gate**: full
**Commit**: `feat(agenda): validate and store a clinic appointment`

---

### T7: List appointments route and tests

**What**: `GET /v1/appointments` filters by day, week, or month, by upcoming or done, and returns the same ids for summary and full.
**Where**: `main/routes/agenda_appointments.py`
**Depends on**: T6
**Reuses**: `page_params` so `limit` above 100 is 422
**Requirement**: AGENDA-01

**Done when**:

- [x] Week is Monday through Sunday containing `on`. Deleted rows are excluded
- [x] Tests cover span, set, identical summary and full ids, 401, 403, and `limit` above 100
- [x] Gate passes: `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v`
- [x] Test count: 6 new tests pass

**Tests**: integration
**Status**: Done
**Gate**: full
**Commit**: `feat(agenda): filter the agenda by span and set`

---

### T8: Update and delete appointment routes and tests

**What**: `PUT` uses the create rules. `DELETE` sets `deleted_at` and removes the row from every span.
**Where**: `main/routes/agenda_appointments.py`
**Depends on**: T7
**Reuses**: the create validator from T6
**Requirement**: AGENDA-05

**Done when**:

- [x] Missing id or other tenant returns 404
- [x] The deleted row remains readable through the `db` fixture and is absent from list views
- [x] Tests cover update validation, delete, 404, and last write wins
- [x] Gate passes: `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v`
- [x] Test count: 4 new tests pass

**Tests**: integration
**Status**: Done
**Gate**: full
**Commit**: `feat(agenda): update and soft-delete appointments`

---

### T9: Agenda settings routes and tests

**What**: `POST/GET /v1/agenda-settings` require a description and reject a day that ends before it starts.
**Where**: `main/routes/agenda_settings.py`
**Depends on**: T8
**Reuses**: `paginate`, staff tenant check
**Requirement**: AGENDA-04

**Done when**:

- [x] `interval` and `recurring_block` are stored as text
- [x] `day_label` is not coerced to a weekday enum
- [x] Tests cover save, blank description, and end before start
- [x] Gate passes: `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v`
- [x] Test count: 3 new tests pass

**Tests**: integration
**Status**: Done
**Gate**: full
**Commit**: `feat(agenda): store agenda settings blocks`

---

### T10: Shift scale routes and tests

**What**: Month read and confirm-whole-month, with no detail fields.
**Where**: `main/routes/shift_scale.py`
**Depends on**: T9
**Reuses**: JWT tenant and staff id
**Requirement**: AGENDA-04

**Done when**:

- [x] `GET /v1/shift-scale/{year}/{month}` returns only `year`, `month`, `confirmed`, `confirmed_at`
- [x] `POST .../confirmation` records one row for that month
- [x] Tests cover the month view, the confirmation, and the closed key set
- [x] Gate passes: `docker compose exec -T api pytest tests/test_agenda.py tests/test_appointments.py -v`
- [x] Test count: 3 new tests pass

**Tests**: integration
**Status**: Done
**Gate**: full
**Commit**: `feat(agenda): confirm a shift-scale month without a detail form`

---

### T11: Agenda web client

**What**: Typed client for the agenda endpoints used by the screens.
**Where**: `web/app/service/endpoints/agenda.ts`
**Depends on**: T10
**Reuses**: `web/app/service/endpoints/api.ts`
**Requirement**: AGENDA-01

**Done when**:

- [x] Functions call `/v1/appointments`, `/v1/visit-types`, `/v1/agenda-settings`, and `/v1/shift-scale`
- [x] No fallback status list is hard-coded
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add the web client for scheduling endpoints`

---

### T12: Agenda board page

**What**: Day, week, month, upcoming, done, summary, and full, plus empty, loading, and error with retry.
**Where**: `web/app/(app)/agenda/page.tsx`
**Depends on**: T11
**Reuses**: `web/app/(app)/tutors/page.tsx` query and empty-state pattern
**Requirement**: AGENDA-01

**Done when**:

- [x] Controls call `GET /v1/appointments` with `span`, `on`, `set`, and `view`
- [x] Empty copy is `Nenhum agendamento neste período.`
- [x] Loading copy is `Carregando...`
- [x] Error copy is `Não foi possível carregar a agenda.` and `Tentar de novo` refetches
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add the agenda board with empty, loading, and error states`

---

### T13: New appointment page

**What**: Create form that posts the required fields and shows phone, breed, and packages from the API.
**Where**: `web/app/(app)/agenda/new/page.tsx`
**Depends on**: T12
**Reuses**: tutors form fields and toast
**Requirement**: AGENDA-02

**Done when**:

- [x] Status options are the labels returned for the selected visit type
- [x] The page does not embed a built-in status list
- [x] Phone, breed, and `active_packages` render from the API payload
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add the new-appointment form`

---

### T14: Edit and delete appointment page

**What**: Update and delete one appointment with the same required fields as create.
**Where**: `web/app/(app)/agenda/[id]/page.tsx`
**Depends on**: T13
**Reuses**: the new-appointment field set
**Requirement**: AGENDA-05

**Done when**:

- [x] Save sends `PUT /v1/appointments/{id}`
- [x] Delete sends `DELETE` and leaves the board
- [x] A 404 or 422 from the API is shown and can be retried
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add appointment edit and delete`

---

### T15: Visit-type page

**What**: Staff with `appointment:manage` can save a visit type. The page does not offer a closed name list.
**Where**: `web/app/(app)/agenda/visit-types/page.tsx`
**Depends on**: T14
**Reuses**: groups page form density
**Requirement**: AGENDA-03

**Done when**:

- [x] Areas offered are only Bath and groom, Clinic, and Pet shop
- [x] Agenda flow and attendance model are free-text inputs
- [x] Write controls hide without `appointment:manage`
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add the visit-type catalog screen`

---

### T16: Agenda settings page

**What**: Form for description, recurring block, interval, days, and users.
**Where**: `web/app/(app)/agenda/settings/page.tsx`
**Depends on**: T15
**Reuses**: staff list for the user picker
**Requirement**: AGENDA-04

**Done when**:

- [x] Description is required in the form and the API error is shown on 422
- [x] The page does not add fields the settings spec does not name
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add the agenda settings screen`

---

### T17: Shift scale page

**What**: Month view and a control that confirms the whole month. No detail form.
**Where**: `web/app/(app)/agenda/scale/page.tsx`
**Depends on**: T16
**Reuses**: the scale client from T11
**Requirement**: AGENDA-04

**Done when**:

- [x] The page shows the month and whether it is confirmed
- [x] Confirm calls the confirmation endpoint
- [x] The page has no detail-field editor
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): add the month shift scale screen`

---

### T18: Agenda nav link

**What**: Add the Agenda entry to the authenticated shell.
**Where**: `web/app/(app)/layout.tsx`
**Depends on**: T17
**Reuses**: the existing `LINKS` list
**Requirement**: AGENDA-01

**Done when**:

- [x] A link to `/agenda` is visible after login
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(agenda): link the agenda from the staff shell`

---

## Handoff

**Settled mid-build:** none
**Dispatched:** none
**Walked:** 2026-12-08. Sign-in is clinic megavet at /login as admin@megavet.local, then Agenda. Day, week, and month on 2026-12-08 upcoming summary listed rows; each span change showed Carregando.... Month done summary listed only done rows; full added Telefone, Raça, and Pacotes. Day 2099-01-15 showed Nenhum agendamento neste período. With the appointments request blocked, the board showed Não foi possível carregar a agenda. and Tentar de novo; after unblocking, retry showed Carregando... and then the empty sentence. Novo agendamento starts at 30 minutes with Telefone and Raça as dashes; visit type return visit offered status booked. /agenda/1 showed the saved visit, phone, breed, Nenhum pacote ativo., Salvar, and Excluir. The professional control showed the saved professional Test Staff. Tipos de visita lists areas Bath and groom, Clinic, and Pet shop. Configurações da agenda shows description, block, interval, days, and users; it was not saved. Escala 2026-12 shows year, month, confirmed true, and confirmed_at, with no detail fields; Confirmar mês was not clicked. No capture, so no picture.

---

## Phase Execution Map

```
Phase 1: T1 → T2 → T3 → T4
Phase 2: T4 → T5 → T6 → T7
Phase 3: T7 → T8 → T9 → T10
Phase 4: T10 → T11 → T12 → T13 → T14
Phase 5: T14 → T15 → T16 → T17 → T18
```

Execution is sequential. One task finishes, including its gate and its commit, before the next starts.

---

## Task Granularity Check

| Task | Scope | Status |
| --- | --- | --- |
| T1 DDL | 1 migration | Granular |
| T2 ORM | 1 module | Granular |
| T3 visit-type schema | 1 module | Granular |
| T4 appointment schema | 1 module | Granular |
| T5 visit-type routes | 1 router | Granular |
| T6 create appointment | 1 route module | Granular |
| T7 list | same router, one read | Granular |
| T8 update and delete | same router, one write pair | Granular |
| T9 settings | 1 router | Granular |
| T10 scale | 1 router | Granular |
| T11 client | 1 module | Granular |
| T12 to T17 | 1 page each | Granular |
| T18 nav | 1 file | Granular |

---

## Diagram-Definition Cross-Check

| Task | Depends On | Diagram |
| --- | --- | --- |
| T1 | None | start of phase 1 |
| T2 | T1 | T1 → T2 |
| T3 | T2 | T2 → T3 |
| T4 | T3 | T3 → T4 |
| T5 | T4 | T4 → T5 |
| T6 | T5 | T5 → T6 |
| T7 | T6 | T6 → T7 |
| T8 | T7 | T7 → T8 |
| T9 | T8 | T8 → T9 |
| T10 | T9 | T9 → T10 |
| T11 | T10 | T10 → T11 |
| T12 | T11 | T11 → T12 |
| T13 | T12 | T12 → T13 |
| T14 | T13 | T13 → T14 |
| T15 | T14 | T14 → T15 |
| T16 | T15 | T15 → T16 |
| T17 | T16 | T16 → T17 |
| T18 | T17 | T17 → T18 |

---

## Test Co-location Validation

| Task | Code Layer | Matrix Requires | Task Says | Status |
| --- | --- | --- | --- | --- |
| T1 | SQL DDL | none | none | OK |
| T2 | ORM | none | none | OK |
| T3 | schema | none | none | OK |
| T4 | schema | none | none | OK |
| T5 | route | integration | integration | OK |
| T6 | route | integration | integration | OK |
| T7 | route | integration | integration | OK |
| T8 | route | integration | integration | OK |
| T9 | route | integration | integration | OK |
| T10 | route | integration | integration | OK |
| T11 | client endpoint | none | none | OK |
| T12 | UI | none | none | OK |
| T13 | UI | none | none | OK |
| T14 | UI | none | none | OK |
| T15 | UI | none | none | OK |
| T16 | UI | none | none | OK |
| T17 | UI | none | none | OK |
| T18 | UI | none | none | OK |
