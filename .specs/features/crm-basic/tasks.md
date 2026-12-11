# CRM Basic Tasks

## Execution Protocol (MANDATORY -- do not skip)

Implement these tasks with the `tlc-spec-driven` skill: **activate it by name and follow its Execute flow and Critical Rules.** Do not search for skill files by filesystem path. The skill is the source of truth for the full flow (per-task cycle, sub-agent delegation, the walk, check_proofs, the Verifier and the screens sub-agent).

**If the skill cannot be activated, STOP and tell the user - do not proceed without it.**

---

**Design**: `.specs/features/crm-basic/design.md`
**Status**: Approved
**Approved**: 2026-12-07 - user: "tasks aprovadas"
**Build**: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`
**Run api**: `docker compose exec -T api pytest tests/test_crm_lifecycle.py tests/test_crm.py -v`

Execute agenda first. These tasks read `agenda_appointments`. They do not create that table and they do not write appointments.

---

## Test Coverage Matrix

> Generated from codebase, project guidelines, and spec - confirm before Execute. Guidelines found: `README.md` (pytest via Compose; test names `test_<action>_when_<condition>`), `pytest.ini`, Ruff in `pyproject.toml`. No capture file.

| Code Layer | Required Test Type | Coverage Expectation | Location Pattern | Run Command |
| --- | --- | --- | --- | --- |
| Lifecycle band helper | unit | Calendar edges, missing visit, formula-less labels skip dates | `tests/test_crm_lifecycle.py` | `docker compose exec -T api pytest tests/test_crm_lifecycle.py tests/test_crm.py -v` |
| CRM routes | integration | Every CRM AC and the three edge cases on HTTP | `tests/test_crm.py` | `docker compose exec -T api pytest tests/test_crm_lifecycle.py tests/test_crm.py -v` |
| ORM / SQL DDL | none | `008` applies after agenda `007`. Build gate | `main/models/crm.py`, `db/init/008_crm.sql` | build gate |
| Pydantic schemas | none | `extra=forbid` covered by route tests | `main/schemas/crm.py` | build gate |
| Next.js CRM UI | none | Lint. Filter and catalog screens follow the API labels | `web/app/(app)/crm/**` | lint |

## Gate Check Commands

> Generated from codebase - confirm before Execute.

| Gate Level | When to Use | Command |
| --- | --- | --- |
| Quick | After the band helper, and after origin routes | `docker compose exec -T api pytest tests/test_crm_lifecycle.py tests/test_crm.py -v` |
| Full | After the client filter route | `docker compose exec -T api pytest tests/test_crm_lifecycle.py tests/test_crm.py -v` |
| Build | DDL, models, schemas, and web tasks | `ruff check main tests; ruff format --check main tests; npm --prefix web run lint` |

---

## Checks

**C1** - The lifecycle filter offers only the twelve observed labels, in spec order (CRM-01, AC 1)
Proof: run api | test_list_lifecycle_labels_returns_observed_set_when_read_scope PASSED

**C2** - Returned less than 1 month is a non-archived client whose last done visit is after one calendar month ago (CRM-01, AC 2)
Proof: run api | test_list_clients_returns_recent_visit_when_lifecycle_is_under_one_month PASSED

**C3** - No return 1 to 3 months uses the inclusive older edge and the exclusive newer edge (CRM-01, AC 3)
Proof: run api | test_list_clients_returns_visit_when_lifecycle_is_one_to_three_months PASSED

**C4** - 3 to 6 months returns only that band (CRM-01, AC 4)
Proof: run api | test_list_clients_returns_visit_when_lifecycle_is_three_to_six_months PASSED

**C5** - 6 months to 1 year returns only that band (CRM-01, AC 5)
Proof: run api | test_list_clients_returns_visit_when_lifecycle_is_six_months_to_one_year PASSED

**C6** - 1 to 2 years returns only that band (CRM-01, AC 6)
Proof: run api | test_list_clients_returns_visit_when_lifecycle_is_one_to_two_years PASSED

**C7** - 2 to 3 years returns only that band (CRM-01, AC 7)
Proof: run api | test_list_clients_returns_visit_when_lifecycle_is_two_to_three_years PASSED

**C8** - 3 to 5 years returns only that band (CRM-01, AC 8)
Proof: run api | test_list_clients_returns_visit_when_lifecycle_is_three_to_five_years PASSED

**C9** - More than 5 years is a last done visit on or before five calendar years ago (CRM-01, AC 9)
Proof: run api | test_list_clients_returns_visit_when_lifecycle_is_more_than_five_years PASSED

**C10** - Archived returns clients with `is_archived` set (CRM-01, AC 10)
Proof: run api | test_list_clients_returns_archived_when_lifecycle_is_archived PASSED

**C11** - Assigning an origin rejects a stored `crm_status` of lead (CRM-01, AC 11)
Proof: run api | test_assign_origin_returns_422_when_crm_status_is_lead PASSED

**C12** - A client with no done appointment is outside every ranged band (CRM-01, AC 12)
Proof: run api | test_list_clients_omits_client_when_no_completed_visit PASSED

**C13** - CRM routes without a valid access JWT return HTTP 401 (CRM-01, AC 13)
Proof: run api | test_list_clients_returns_401_when_no_token PASSED

**C14** - A caller without `crm:read` receives HTTP 403 (CRM-01, AC 14)
Proof: run api | test_list_clients_returns_403_when_missing_read_scope PASSED

**C15** - The lifecycle filter is applied by the API (CRM-01, AC 15)
Proof: run api | test_list_clients_applies_lifecycle_in_api_when_query_sent PASSED

**C16** - The label list includes active clients, needs attention, and abandoned (CRM-02, AC 1)
Proof: run api | test_list_lifecycle_labels_includes_formula_less_labels_when_read_scope PASSED

**C17** - The API rejects a body that tries to store lifecycle active (CRM-02, AC 2)
Proof: run api | test_assign_origin_returns_422_when_lifecycle_is_active PASSED

**C18** - Those three labels do not split clients by visit age (CRM-02, AC 3)
Proof: run api | test_list_clients_returns_empty_when_formula_less_label_selected PASSED

**C19** - Mega Vet seed includes the nine observed origin names (CRM-03, AC 1)
Proof: run api | test_list_origins_returns_seed_names_when_megavet PASSED

**C20** - A new non-blank origin is stored and offered on the origin list (CRM-03, AC 2)
Proof: run api | test_create_origin_is_offered_when_name_is_new PASSED

**C21** - A blank origin name returns HTTP 422 (CRM-03, AC 3)
Proof: run api | test_create_origin_returns_422_when_name_blank PASSED

**C22** - A name that already exists, ignoring case, returns HTTP 409 (CRM-03, AC 4)
Proof: run api | test_create_origin_returns_409_when_name_case_differs PASSED

**C23** - Renaming an origin shows the new name on a client that uses it (CRM-03, AC 5)
Proof: run api | test_rename_origin_shows_new_name_when_client_uses_it PASSED

**C24** - Deleting an origin a client still uses returns HTTP 409 (CRM-03, AC 6)
Proof: run api | test_delete_origin_returns_409_when_client_uses_it PASSED

**C25** - An origin outside the old five-name list is accepted (CRM-03, AC 7)
Proof: run api | test_create_origin_returns_201_when_name_is_outside_ad008_list PASSED

**C26** - A caller without `crm:manage` receives HTTP 403 on origin write (CRM-03, AC 8)
Proof: run api | test_create_origin_returns_403_when_missing_manage_scope PASSED

**C27** - A visit exactly one calendar month before today falls in no return 1 to 3 months (edge)
Proof: run api | test_list_clients_places_exact_month_when_visit_is_one_calendar_month_ago PASSED

**C28** - An archived client whose visit was yesterday is returned for archived and omitted from returned less than 1 month (edge)
Proof: run api | test_list_clients_omits_archived_when_lifecycle_is_under_one_month PASSED

**C29** - Lifecycle and origin together return only clients that match both (edge)
Proof: run api | test_list_clients_returns_intersection_when_origin_and_lifecycle_set PASSED

---

## Execution Plan

Phases run in order. Each diagram edge is a `Depends on` link.

### Phase 1: Foundation

```
T1 → T2 → T3 → T4
```

### Phase 2: Catalog and filter API

```
T4 → T5 → T6
```

### Phase 3: CRM screens

```
T6 → T7 → T8 → T9 → T10
```

---

## Task Breakdown

### T1: CRM DDL

**What**: Add `origins`, seed the nine Mega Vet names, and add `tutors.origin_id` plus `tutors.is_archived`.
**Where**: `db/init/008_crm.sql`
**Depends on**: None
**Reuses**: tenant slug `megavet` from `db/init/004_staff_rbac_seed.sql`
**Requirement**: CRM-03

**Done when**:

- [x] Unique index on `(tenant_id, lower(name))`
- [x] Seed names are Facebook, storefront, Google, friend referral, vet referral, Instagram, flyer, radio, and magazine
- [x] `is_archived` defaults to false. No appointment table is created here
- [x] A fresh volume applies `008` after `007`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(crm): add the origin catalog and the archive flag`

---

### T2: Origin ORM and tutor columns

**What**: Map `Origin` and the two tutor columns the filter reads.
**Where**: `main/models/crm.py`
**Depends on**: T1
**Reuses**: `Tutor` in `main/models/tutors_pets.py`
**Requirement**: CRM-03, CRM-01

**Done when**:

- [x] `Origin` maps `id`, `tenant_id`, and `name`, and is exported from `main/models/__init__.py`
- [x] `Tutor` maps `origin_id` and `is_archived`
- [x] No `crm_status` column

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(crm): map origins and the tutor archive flag`

---

### T3: CRM schemas

**What**: Origin and client page schemas that forbid a manual lifecycle write.
**Where**: `main/schemas/crm.py`
**Depends on**: T2
**Reuses**: `main/schemas/tutors.py` `extra=forbid` and the page envelope
**Requirement**: CRM-01, CRM-02, CRM-03

**Done when**:

- [x] Origin create and update require `name` only
- [x] Client origin assign accepts `origin_id` only
- [x] Client response has no `crm_status` field

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(crm): add origin and client filter schemas`

---

### T4: Calendar bands

**What**: Calendar shift and the ranged predicates, plus a clock the tests can freeze.
**Where**: `main/crm/lifecycle.py`
**Depends on**: T3
**Reuses**: stdlib `datetime` only
**Requirement**: CRM-01, CRM-02

**Done when**:

- [x] `shift_calendar` clamps the day to the target month
- [x] Older band edges are inclusive and newer edges are exclusive
- [x] Formula-less labels do not take a visit date
- [x] `main/crm/clock.py` exposes `today()`
- [x] Tests in `tests/test_crm_lifecycle.py` cover month-end clamp, the exact older edge, a missing visit, and a formula-less label
- [x] Gate passes: `docker compose exec -T api pytest tests/test_crm_lifecycle.py -v`
- [x] Test count: 4 tests pass

**Tests**: unit
**Status**: Done
**Gate**: quick
**Commit**: `feat(crm): compute lifecycle bands from calendar dates`

---

### T5: Origin routes and tests

**What**: List, add, rename, and delete origins, and assign one origin to a tutor.
**Where**: `main/routes/crm_origins.py`
**Depends on**: T4
**Reuses**: `require_scopes(Scopes.CRM_READ)` and `Scopes.CRM_MANAGE`, tenant 404
**Requirement**: CRM-03, CRM-01, CRM-02

**Done when**:

- [x] Router is mounted under `/v1/crm`
- [x] Duplicate names return 409. Delete in use returns 409. Blank name returns 422
- [x] Assign and origin writes reject `crm_status` and a stored lifecycle
- [x] Tests cover the eight catalog outcomes plus the two rejected status bodies
- [x] Gate passes: `docker compose exec -T api pytest tests/test_crm_lifecycle.py tests/test_crm.py -v`
- [x] Test count: 10 new tests pass, and the 4 band tests still pass

**Tests**: integration
**Status**: Done
**Gate**: full
**Commit**: `feat(crm): add the editable origin catalog`

---

### T6: Lifecycle filter routes and tests

**What**: Serve the twelve labels and filter tutors from done agenda appointments.
**Where**: `main/routes/crm_clients.py`
**Depends on**: T5
**Reuses**: `AgendaAppointment`, `clock.today`, `main/crm/lifecycle.py`, `paginate`
**Requirement**: CRM-01, CRM-02

**Done when**:

- [x] A completed visit is the max `appointment_date` of `schedule_set = done` and `deleted_at` null on the tutor's pets
- [x] Upcoming appointments are ignored. Formula-less labels return an empty page and do not read those dates
- [x] Archived clients are excluded from ranged bands. `origin_id` intersects the band
- [x] Tests monkeypatch `main.crm.clock.today` and cover every ranged label, archived, 401, 403, the API filter, the empty formula-less page, and the three edges
- [x] Gate passes: `docker compose exec -T api pytest tests/test_crm_lifecycle.py tests/test_crm.py -v`
- [x] Test count: 19 new tests pass

**Tests**: integration
**Status**: Done
**Gate**: full
**Commit**: `feat(crm): filter clients from completed agenda visits`

---

### T7: CRM web client

**What**: Typed client for labels, the client filter, and origins.
**Where**: `web/app/service/endpoints/crm.ts`
**Depends on**: T6
**Reuses**: `web/app/service/endpoints/api.ts`
**Requirement**: CRM-01

**Done when**:

- [x] Calls go to `/v1/crm/lifecycle-labels`, `/v1/crm/clients`, and `/v1/crm/origins`
- [x] The module does not translate the lifecycle strings
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(crm): add the web client for lifecycle and origins`

---

### T8: Lifecycle filter page

**What**: Staff pick one of the twelve labels and an optional origin, and see the API page.
**Where**: `web/app/(app)/crm/page.tsx`
**Depends on**: T7
**Reuses**: `web/app/(app)/tutors/page.tsx`
**Requirement**: CRM-01, CRM-02

**Done when**:

- [x] Options are the strings from `GET /v1/crm/lifecycle-labels`, untranslated
- [x] The page has no control that posts lead, active, or inactive
- [x] Empty copy is `Nenhum cliente neste filtro.`
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(crm): add the lifecycle filter screen`

---

### T9: Origin catalog page

**What**: Add, rename, and delete origins when the caller has `crm:manage`.
**Where**: `web/app/(app)/crm/origins/page.tsx`
**Depends on**: T8
**Reuses**: the groups form density
**Requirement**: CRM-03

**Done when**:

- [x] The list shows the tenant catalog, including the Mega Vet seed
- [x] Write controls hide without `crm:manage`
- [x] A 409 from a duplicate or an in-use delete is shown
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(crm): add the origin catalog screen`

---

### T10: CRM nav link

**What**: Add the CRM entry to the authenticated shell.
**Where**: `web/app/(app)/layout.tsx`
**Depends on**: T9
**Reuses**: the existing `LINKS` list
**Requirement**: CRM-01

**Done when**:

- [x] A link to `/crm` is visible after login
- [x] The agenda link from the agenda feature remains
- [x] Gate passes: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`

**Tests**: none
**Status**: Done
**Gate**: build
**Commit**: `feat(crm): link CRM from the staff shell`

---

## Handoff

**Settled mid-build:** none
**Dispatched:** none
**Walked:** 2026-12-08. Same sign-in, then CRM. The lifecycle control lists the twelve English labels and has no lead, active, or inactive control. active clients and needs attention showed Nenhum cliente neste filtro. returned less than 1 month showed seven rows with Nome, Telefone, Origem, and archived. The origin filter includes Todas and the nine Mega Vet names. /crm/origins lists those names with Renomear and Excluir. Saving magazine showed origin name already exists and did not add a row. No capture, so no picture.

---

## Phase Execution Map

```
Phase 1: T1 → T2 → T3 → T4
Phase 2: T4 → T5 → T6
Phase 3: T6 → T7 → T8 → T9 → T10
```

Execution is sequential. One task finishes, including its gate and its commit, before the next starts. Agenda's tasks are already assumed done before T1 of this file runs.

---

## Task Granularity Check

| Task | Scope | Status |
| --- | --- | --- |
| T1 DDL | 1 migration | Granular |
| T2 ORM | 1 model module | Granular |
| T3 schemas | 1 module | Granular |
| T4 band helper | 1 function module | Granular |
| T5 origin routes | 1 router | Granular |
| T6 client filter | 1 router | Granular |
| T7 client | 1 module | Granular |
| T8 filter page | 1 page | Granular |
| T9 catalog page | 1 page | Granular |
| T10 nav | 1 file | Granular |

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

---

## Test Co-location Validation

| Task | Code Layer | Matrix Requires | Task Says | Status |
| --- | --- | --- | --- | --- |
| T1 | SQL DDL | none | none | OK |
| T2 | ORM | none | none | OK |
| T3 | schema | none | none | OK |
| T4 | domain helper | unit | unit | OK |
| T5 | route | integration | integration | OK |
| T6 | route | integration | integration | OK |
| T7 | client endpoint | none | none | OK |
| T8 | UI | none | none | OK |
| T9 | UI | none | none | OK |
| T10 | UI | none | none | OK |
