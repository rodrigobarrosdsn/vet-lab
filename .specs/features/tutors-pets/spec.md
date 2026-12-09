# Tutors & Pets Specification

**Approved**: 2026-12-06 - user: "aprovado"

## Problem Statement

Reception and clinicians need a multi-tenant cadastro of tutors (clients) and their pets so Mega Vet can stop using spreadsheets/WhatsApp for the core patient link before agenda and CRM. Lab tables `owners` / `pets` exist without `tenant_id` or auth; staff-rbac already seeds `tutor:*` and `pet:*` scopes. This feature owns tutor/pet CRUD only — CRM status/origin belongs to `crm-basic` (AD-008).

## Goals

- [ ] Authorized staff can create, list, search, view, and update tutors for their JWT `tenant_id`
- [ ] Authorized staff can create, list, view, and update pets linked to a tutor in the same tenant
- [ ] Unauthenticated or under-scoped callers receive 401/403; cross-tenant ids return 404 without leakage
- [ ] Staff UI (pt-BR) supports the same flows behind the existing authenticated layout

## Out of Scope

| Feature | Reason |
| --- | --- |
| CRM status (`lead` / `active` / `inactive`) and origins | Owned by `crm-basic` (AD-008) |
| Agenda booking / double-booking | Feature `agenda` |
| Prontuário, vacinas, microchip registry as clinical record | Post-MVP / later clinical features |
| WhatsApp / SMS to tutors | Explicitly out of day-1 MVP |
| Tutor self-service portal / app login | Staff app only (AD-006 boundary) |
| Multi-tutor co-ownership UI | 1 primary tutor per pet (Q1); co-tutors deferred |
| Inventing new permission strings | Catalog already has `tutor:read|manage`, `pet:read|manage` (staff-rbac) |
| Hard DELETE of tutors/pets | Soft-deactivate only (Q5); clinical history lifecycle with `agenda` later |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Tutor required fields | `name` + `phone` (non-empty) | AD-008 | y — AD-008 |
| Tenancy | Every tutor and pet row stores `tenant_id`; all reads/writes filter by JWT `tenant_id` | AD-008, AD-014 | y — AD-008 |
| API shape | Versioned REST under `/v1/tutors` and `/v1/pets` (or nested `/v1/tutors/{id}/pets`), Bearer JWT, SAQ-style pagination (`page`/`limit`, `count`/`next`/`previous`/`results`) | AD-014 + staff-rbac pattern | y — AD-014 |
| Scopes | `tutor:read` list/get/search tutors; `tutor:manage` create/update/(de)activate tutors; `pet:read` list/get pets; `pet:manage` create/update/(de)activate pets | Catalog from staff-rbac; manage includes write | y — staff-rbac catalog |
| Persistence | SQLAlchemy 2 async ORM; new DDL in `db/init`; no `text()` in routes | AD-015 | y — AD-015 |
| Lab rename | Replace product vocabulary `owners` → `tutors` (table/API/UI); migrate lab seed to Mega Vet tenant | Product language is tutor (AD-007/008); lab was study-only | y — AD naming |
| CRM fields | No status/origin columns on tutor in this feature | AD-008 | y — AD-008 |
| Tutor↔pet cardinality | One primary tutor per pet (`pets.tutor_id`); a tutor may have many pets | Matches lab; co-tutors later | y — Q1 rec + continue 2026-12-06 |
| Optional tutor fields day-1 | `email`, `notes` optional; no CPF/address | Thin day-1 | y — Q2 |
| Pet required / optional fields | Required `name`, `species`; optional `breed`, `sex`, `birthdate`, `notes` | Agenda handoff | y — Q3 |
| Species representation | `dog` \| `cat` \| `other` (UI Cão/Gato/Outro) | Clinic focus | y — Q4 |
| Deactivate vs delete | Soft `is_active`; no hard DELETE; tutor deactivate does not cascade pets; reactivate with `*:manage` | Preserves ids | y — Q5 |
| Phone uniqueness | Not unique per tenant | Shared family numbers | y — Q6 |
| Search | Tutors `q` on name\|phone; pets by `tutor_id` + optional name `q` | Reception lookup | y — Q7 |
| UI surfaces | Tutores list/search/CRUD + tutor detail with pets; density like `/staff` | Vertical slice | y — Q8 |
| Empty / loading / error UI | Empty copy; loading; toast/inline errors; hide writes without manage; 401→login | staff-rbac web | y — Q8 |
| Concurrency | Last-write-wins; no ETag day-1 | Sufficient | y — delegated |
| Observability / rate limits | Reuse app logging; no new rate limits beyond auth stack | Auth already rate-limits sensitive auth routes | y — remaining dimensions N/A for this scope |
| Idempotency | Create is not idempotent; clients must not retry blindly on unknown 5xx without checking list | Standard REST create | y — remaining dimensions N/A |
| External deps | None (no mail/SMS for tutors) | Out of scope | y — N/A |

**Open questions:** none — Q1–Q8 locked to recommendations when user continued Specify (2026-12-06).

---

## User Stories

### P1: Tutor CRUD (tenant-scoped) ⭐ MVP

**User Story**: As reception (or any staff with tutor scopes), I want to register and maintain tutors with name and phone so that the clinic has a searchable client cadastro.

**Why P1**: Core day-1 cadastro; blocks agenda and CRM.

**Acceptance Criteria** (each line is one EARS pattern):

1. WHEN an authenticated caller with `tutor:manage` creates a tutor with non-empty `name` and `phone` THEN the system SHALL persist the tutor with `tenant_id` from the JWT and return HTTP 201 with the tutor representation including `id`, `name`, `phone`, and `is_active=true`
2. IF create/update tutor omits `name` or `phone` or sends blank/whitespace-only values THEN the system SHALL return HTTP 422 (or 400) and SHALL NOT persist the change
3. WHEN an authenticated caller with `tutor:read` lists tutors THEN the system SHALL return only tutors for the caller’s `tenant_id`, paginated with `count`, `next`, `previous`, and `results`
4. WHEN an authenticated caller with `tutor:read` gets a tutor by id that belongs to their tenant THEN the system SHALL return HTTP 200 with that tutor
5. IF the tutor id belongs to another tenant or does not exist THEN the system SHALL return HTTP 404
6. WHEN an authenticated caller with `tutor:manage` updates a tutor’s editable fields THEN the system SHALL persist the changes and return the updated tutor
7. IF a caller without `tutor:read` lists or gets tutors THEN the system SHALL return HTTP 403
8. IF a caller without `tutor:manage` creates or updates a tutor THEN the system SHALL return HTTP 403
9. IF the request has no valid access JWT THEN the system SHALL return HTTP 401
10. The system SHALL NOT expose or accept CRM status/origin fields on tutor resources in this feature

**Independent Test**: As Reception JWT, `POST /v1/tutors` then `GET /v1/tutors` shows the row; Clinician without `tutor:manage` gets 403 on POST; Admin of another tenant (if seeded) cannot GET that id (404).

---

### P1: Pet CRUD linked to tutor ⭐ MVP

**User Story**: As reception, I want to register pets under a tutor so that each animal is tied to a client before scheduling.

**Why P1**: Agenda needs `pet_id`; lab already modeled pet→owner.

**Acceptance Criteria**:

1. WHEN an authenticated caller with `pet:manage` creates a pet with `tutor_id`, non-empty `name`, and valid `species` for a tutor in the same tenant THEN the system SHALL persist the pet with that `tenant_id` and return HTTP 201
2. IF `tutor_id` is missing, belongs to another tenant, or does not exist THEN the system SHALL return HTTP 404 (or 400 for missing) and SHALL NOT create the pet
3. IF `name` is blank or `species` is not in the allowed set THEN the system SHALL return HTTP 422 (or 400)
4. WHEN an authenticated caller with `pet:read` lists pets filtered by `tutor_id` for their tenant THEN the system SHALL return only that tutor’s pets in the tenant, paginated
5. WHEN an authenticated caller with `pet:read` gets a pet by id in their tenant THEN the system SHALL return HTTP 200 including `tutor_id`
6. IF the pet id is foreign-tenant or unknown THEN the system SHALL return HTTP 404
7. WHEN an authenticated caller with `pet:manage` updates a pet’s editable fields THEN the system SHALL persist and return the updated pet
8. IF a caller lacks `pet:read` / `pet:manage` for the respective operation THEN the system SHALL return HTTP 403
9. The system SHALL require every pet to reference exactly one tutor (no orphan pets)

**Independent Test**: Create tutor, create two pets; list by `tutor_id` returns both; create with foreign `tutor_id` → 404.

---

### P1: Search tutors ⭐ MVP

**User Story**: As reception, I want to find a tutor by name or phone so that walk-in and phone calls resolve quickly.

**Why P1**: Without search, cadastro does not replace the spreadsheet.

**Acceptance Criteria**:

1. WHEN an authenticated caller with `tutor:read` lists tutors with query param `q` THEN the system SHALL return tutors in the tenant whose `name` or `phone` contains `q` (case-insensitive), paginated
2. WHEN `q` is omitted or empty THEN the system SHALL return the unfiltered tenant tutor page
3. The system SHALL apply search filtering in the API (testable layer), not only in the browser

**Independent Test**: Seed two tutors; `q` matching one’s phone returns only that row.

---

### P1: Staff UI for tutors and pets ⭐ MVP

**User Story**: As clinic staff, I want Tutores screens in the SaaS app so that I can manage cadastro without using the API directly.

**Why P1**: Day-1 operators are reception/clinicians on the web app.

**Acceptance Criteria**:

1. WHEN an authenticated staff member opens the Tutores list THEN the system SHALL show tutors for their tenant with a search control wired to the tutors list API
2. WHEN a staff member with `tutor:manage` submits a valid create/edit tutor form THEN the system SHALL persist via the API and show the tutor in the list/detail
3. WHEN a staff member opens a tutor detail THEN the system SHALL show that tutor’s pets and, where `pet:manage` is present, allow create/edit pet
4. WHILE the staff member has `tutor:read` but not `tutor:manage` THEN the system SHALL allow viewing/searching tutors and SHALL NOT show create/edit tutor controls
5. WHILE the staff member has `pet:read` but not `pet:manage` THEN the system SHALL allow viewing pets and SHALL NOT show create/edit pet controls
6. IF the session is unauthenticated THEN the system SHALL redirect to login (existing app layout behaviour)
7. WHEN a list has zero results THEN the system SHALL show an explicit empty state (not a blank table only)
8. WHEN a mutating API call fails THEN the system SHALL show an error toast or inline form error and leave the user able to retry

**Independent Test**: Log in as Reception; create tutor + pet in UI; log in as Clinician (read-only on tutors/pets writes); confirm write controls hidden and POST via UI unavailable.

---

### P2: Soft-deactivate tutor/pet

**User Story**: As reception, I want to deactivate a tutor or pet without destroying the row so that wrong or departed clients leave the active list but keep their id.

**Why P2**: Soft-deactivate confirmed (Q5); ship after P1 CRUD/UI unless capacity allows same batch.

**Acceptance Criteria**:

1. WHEN an authenticated caller with `tutor:manage` deactivates a tutor THEN the system SHALL set `is_active=false` and return the tutor
2. WHEN an authenticated caller with `pet:manage` deactivates a pet THEN the system SHALL set `is_active=false` and return the pet
3. WHEN listing tutors/pets without an explicit include-inactive flag THEN the system SHALL return only `is_active=true` rows by default
4. WHEN an authenticated caller with the matching manage scope reactivates THEN the system SHALL set `is_active=true`
5. The system SHALL NOT provide a hard-DELETE endpoint for tutors or pets in this feature

**Independent Test**: Deactivate tutor; default list omits it; get-by-id still returns it for manage/read; reactivate restores list visibility.

---

## Edge Cases

- IF create pet references a deactivated tutor THEN the system SHALL reject with HTTP 409 (or 400)
- IF two staff update the same tutor concurrently THEN the system SHALL accept last-write-wins (no merge)
- IF `limit` exceeds 100 on list endpoints THEN the system SHALL reject or clamp per existing `page_params` (`le=100`)
- IF `phone` is shared by multiple tutors THEN the system SHALL allow all rows and search may return multiple matches
- WHEN migrating lab `owners`/`pets` seed data THEN the system SHALL attach them to the Mega Vet seed tenant only (fictitious names remain)
- IF appointments still FK to `pets.id` from the lab schema THEN tutors-pets SHALL keep pet primary keys stable across the rename/migration so the lab appointments table does not dangle

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| TUTOR-01 | P1: Tutor CRUD | Execute | Implemented |
| TUTOR-02 | P1: Tutor CRUD | Execute | Implemented |
| TUTOR-03 | P1: Search tutors | Execute | Implemented |
| PET-01 | P1: Pet CRUD linked to tutor | Execute | Implemented |
| PET-02 | P1: Pet CRUD linked to tutor | Execute | Implemented |
| UI-01 | P1: Staff UI for tutors and pets | Execute | Implemented |
| UI-02 | P1: Staff UI for tutors and pets | Execute | Implemented |
| LIFE-01 | P2: Soft-deactivate tutor/pet | Execute | Implemented |

**ID format:** `TUTOR-NN` / `PET-NN` / `UI-NN` / `LIFE-NN`

**Status values:** Pending → In Design → In Tasks → Implementing → Verified

**Coverage:** 8 total, 8 mapped in `tasks.md` (T1–T13 on main). Status stays Implemented: proofs 40 pass / 0 fail and the ILIKE wildcard finding is closed (`cf0bc9b`, `6f81e70`). `validate_verification.py` has not exited 0, so these rows are not Verified.

---

## Sources

- `.specs/STATE.md` — AD-007 (order), AD-008 (tutor fields + CRM boundary), AD-014 (REST), AD-015 (ORM)
- `.specs/features/staff-rbac/` — scopes `tutor:*` / `pet:*`, JWT tenant, pagination, web layout patterns
- `db/init/001_schema.sql` — lab `owners` / `pets` / `appointments` FK shape (migration input, not product vocabulary)
- `docs/megavet-lab/reuniao-donas-pauta.md` — day-1 cadastro + busca + vínculo tutor↔pet

---

## Success Criteria

- [ ] Reception can create a tutor (name+phone) and attach pets, then find the tutor by name or phone
- [ ] Clinician with read-only tutor/pet scopes can view but not mutate
- [ ] Tenant isolation holds on every tutor/pet route (404 across tenants)
- [ ] No CRM status/origin fields ship in this feature
- [ ] Lab seed pets remain reachable under Mega Vet after rename/migration without breaking `appointments.pet_id` FKs

---

## Parity amendment

**Status**: unapproved. The approval line at the top of this file does not cover this section. Shipped acceptance criteria above stay as approved on 2026-12-06. This section does not re-approve the shipped name-and-phone slice as the full client chart.

The SimplesVet behavior still missing from the shipped feature:

| Still missing | Where it is specified |
| --- | --- |
| Five-step wizard, natural person and legal entity, contacts, CEP address, consents, client code, clinical search, animal panes, client-list export | `client-chart` (unapproved, backlog) |
| Species and breed catalogs, including the account's species list. Not dog, cat, or other | `clinical-catalogs` (unapproved, backlog) |
| Lifecycle filter and editable origins. Not lead, active, and inactive | `crm-basic` (unapproved, next spec) |
| Timeline entries for visit, weight, pathology, exam, photos, vaccine, prescription, notes, and video | `clinical-record` (unapproved, backlog) |
| Animal sex male, female, or undetermined. Sterilization showed only a castrated value | `client-chart`. The rest of the sterilization enum was not visible |

Shipped and still the approved baseline until those specs are approved: name and phone required, optional email and notes, pet name, species dog or cat or other, breed, sex, birth date, notes, search by name or phone, soft deactivate, one primary tutor per pet.
