# Tutors & Pets Tasks

## Execution Protocol (MANDATORY -- do not skip)

Implement these tasks with the `tlc-spec-driven` skill: **activate it by name and follow its Execute flow and Critical Rules.** Do not search for skill files by filesystem path. The skill is the source of truth for the full flow (per-task cycle, sub-agent delegation, the walk, check_proofs, the Verifier and the screens sub-agent).

**If the skill cannot be activated, STOP and tell the user - do not proceed without it.**

---

**Design**: `.specs/features/tutors-pets/design.md`
**Status**: Approved
**Approved**: 2026-12-06 - user: "aprovado as tasks"
**Build**: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`
**Run api**: `docker compose exec -T api pytest tests/test_tutors.py tests/test_pets.py -v`

---

## Test Coverage Matrix

> Generated from codebase, project guidelines, and spec - confirm before Execute. Guidelines found: `README.md` (pytest via Compose; test names `test_<action>_when_<condition>`), `pytest.ini`, Ruff in `pyproject.toml` / `.pre-commit-config.yaml`. Strong defaults for tutor/pet ACs.

| Code Layer | Required Test Type | Coverage Expectation | Location Pattern | Run Command |
| --- | --- | --- | --- | --- |
| Tutor/pet routes + domain rules | integration (pytest + TestClient) | Happy + edge + error per TUTOR/PET/LIFE ACs in Checks | `tests/test_tutors.py`, `tests/test_pets.py` | `docker compose exec -T api pytest tests/test_tutors.py tests/test_pets.py -v` |
| ORM models / SQL DDL | none | Compose init + build gate | `main/models/`, `db/init/` | build gate |
| Pydantic schemas | none | Validated via route integration tests | `main/schemas/` | build gate |
| Next.js Tutores UI | none | Walk proofs for list/detail/empty/scopes | `web/app/(app)/tutors/**` | lint + walk |
| Client endpoints / zod | none | Walk + lint | `web/app/service/endpoints/`, `web/app/schemas/` | lint |

## Gate Check Commands

| Gate Level | When to Use | Command |
| --- | --- | --- |
| Quick | After first route/test slice | `docker compose exec -T api pytest tests/test_tutors.py -v` |
| Full | After tutor + pet route tasks | `docker compose exec -T api pytest tests/test_tutors.py tests/test_pets.py -v` |
| Build | Phase end / DDL / web | `ruff check main tests; ruff format --check main tests; docker compose exec -T api pytest tests/test_tutors.py tests/test_pets.py -v; npm --prefix web run lint` |

---

## Checks

**Build**: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint`
**Run api**: `docker compose exec -T api pytest tests/test_tutors.py tests/test_pets.py -v`

**C1** - Create tutor with name+phone returns 201, tenant from JWT, is_active true (TUTOR-01, AC 1)
Proof: run api | test_create_tutor_returns_201_when_manage_scope PASSED

**C2** - Blank name or phone on create/update returns 422/400 and does not persist (TUTOR-01, AC 2)
Proof: run api | test_create_tutor_returns_422_when_name_or_phone_blank PASSED

**C3** - List tutors returns only caller tenant, paginated SAQ envelope (TUTOR-01, AC 3)
Proof: run api | test_list_tutors_returns_only_caller_tenant PASSED

**C4** - Get tutor by id in tenant returns 200 (TUTOR-01, AC 4)
Proof: run api | test_get_tutor_returns_200_when_in_tenant PASSED

**C5** - Foreign-tenant or missing tutor id returns 404 (TUTOR-01, AC 5)
Proof: run api | test_get_tutor_returns_404_when_other_tenant PASSED

**C6** - Update tutor with manage persists and returns updated body (TUTOR-01, AC 6)
Proof: run api | test_update_tutor_persists_when_manage_scope PASSED

**C7** - Without tutor:read list/get returns 403 (TUTOR-01, AC 7)
Proof: run api | test_list_tutors_returns_403_when_missing_read_scope PASSED

**C8** - Without tutor:manage create/update returns 403 (TUTOR-01, AC 8)
Proof: run api | test_create_tutor_returns_403_when_missing_manage_scope PASSED

**C9** - No JWT on tutor routes returns 401 (TUTOR-01, AC 9)
Proof: run api | test_list_tutors_returns_401_when_no_token PASSED

**C10** - Tutor JSON has no CRM status/origin fields (TUTOR-01, AC 10)
Proof: run api | test_tutor_response_excludes_crm_fields PASSED

**C11** - Create pet with tutor_id+name+species returns 201 same tenant (PET-01, AC 1)
Proof: run api | test_create_pet_returns_201_when_manage_scope PASSED

**C12** - Missing/foreign tutor_id on create pet rejected without persist (PET-01, AC 2)
Proof: run api | test_create_pet_returns_404_when_tutor_other_tenant PASSED

**C13** - Blank name or invalid species returns 422/400 (PET-01, AC 3)
Proof: run api | test_create_pet_returns_422_when_species_invalid PASSED

**C14** - List pets by tutor_id returns only that tutor's pets in tenant (PET-01, AC 4)
Proof: run api | test_list_pets_returns_only_tutor_pets_in_tenant PASSED

**C15** - Get pet by id in tenant returns 200 with tutor_id (PET-01, AC 5)
Proof: run api | test_get_pet_returns_200_when_in_tenant PASSED

**C16** - Foreign-tenant or unknown pet id returns 404 (PET-01, AC 6)
Proof: run api | test_get_pet_returns_404_when_other_tenant PASSED

**C17** - Update pet with manage persists (PET-01, AC 7)
Proof: run api | test_update_pet_persists_when_manage_scope PASSED

**C18** - Missing pet:read/manage returns 403 on respective ops (PET-01, AC 8)
Proof: run api | test_create_pet_returns_403_when_missing_manage_scope PASSED

**C19** - Pet always references one tutor; no orphan create (PET-01, AC 9)
Proof: run api | test_create_pet_returns_400_when_tutor_id_missing PASSED

**C20** - Tutor list q matches name or phone case-insensitive (TUTOR-03, AC 1)
Proof: run api | test_list_tutors_filters_by_q_on_name_or_phone PASSED

**C21** - Empty/omitted q returns unfiltered tenant page (TUTOR-03, AC 2)
Proof: run api | test_list_tutors_ignores_empty_q PASSED

**C22** - Search filtering runs in API (TUTOR-03, AC 3)
Proof: run api | test_list_tutors_filters_by_q_on_name_or_phone PASSED

**C23** - Tutores list shows tenant tutors with search wired to API (UI-01, AC 1)
Proof: walk - /tutors shows search control and tutor rows from API

**C24** - Manage scope can create/edit tutor via UI (UI-01, AC 2)
Proof: walk - Reception creates tutor on /tutors and sees it in list

**C25** - Tutor detail shows pets; pet:manage can create/edit (UI-01, AC 3)
Proof: walk - /tutors/{id} lists pets and create pet form when manage

**C26** - tutor:read without manage hides tutor write controls (UI-02, AC 4)
Proof: walk - Clinician /tutors has no create/edit tutor controls

**C27** - pet:read without manage hides pet write controls (UI-02, AC 5)
Proof: walk - Clinician tutor detail has no create/edit pet controls

**C28** - Unauthenticated session redirects to login (UI-02, AC 6)
Proof: walk - /tutors without session redirects to /login

**C29** - Zero results shows explicit empty state (UI-02, AC 7)
Proof: walk - /tutors with no matches shows empty copy

**C30** - Failed mutate shows toast/inline error and allows retry (UI-02, AC 8)
Proof: walk - failed tutor create shows error toast or inline error

**C31** - Deactivate tutor sets is_active false (LIFE-01, AC 1)
Proof: run api | test_deactivate_tutor_sets_inactive_when_manage_scope PASSED

**C32** - Deactivate pet sets is_active false (LIFE-01, AC 2)
Proof: run api | test_deactivate_pet_sets_inactive_when_manage_scope PASSED

**C33** - Default list returns only active tutors/pets (LIFE-01, AC 3)
Proof: run api | test_list_tutors_excludes_inactive_by_default PASSED

**C34** - Reactivate with manage sets is_active true (LIFE-01, AC 4)
Proof: run api | test_reactivate_tutor_sets_active_when_manage_scope PASSED

**C35** - No hard-DELETE endpoint for tutors/pets (LIFE-01, AC 5)
Proof: run api | test_delete_tutor_soft_deactivates_not_hard_delete PASSED

**C36** - Create pet on deactivated tutor returns 409 (edge)
Proof: run api | test_create_pet_returns_409_when_tutor_inactive PASSED

**C37** - Shared phone allowed; search may return multiple (edge)
Proof: run api | test_create_tutor_allows_duplicate_phone_in_tenant PASSED

---

## Execution Plan

Phases run in order. Diagram edges are the only `Depends on` links (linear chain within and across phases).

### Phase 1: Foundation

```
T1 → T2 → T3 → T4
```

### Phase 2: Tutor API

```
T4 → T5 → T6
```

### Phase 3: Pet API + lifecycle

```
T6 → T7 → T8
```

### Phase 4: Staff UI

```
T8 → T9 → T10 → T11 → T12 → T13
```

---

## Task Breakdown

### T1: Tutors/pets DDL migration

**What**: In-place rename `owners`→`tutors`, alter pets (`owner_id`→`tutor_id`), add tenant_id / optional fields / is_active; backfill Mega Vet tenant; keep pet PKs.
**Where**: `db/init/005_tutors_pets.sql`
**Depends on**: None
**Reuses**: `db/init/001_schema.sql`, `003_staff_rbac.sql` tenants
**Requirement**: TUTOR-01, PET-01

**Done when**:

- [x] `tutors` and `pets` match design columns; appointments still FK `pets.id`
- [x] Seed lab rows attached to Mega Vet tenant; null phones backfilled before NOT NULL
- [x] Fresh volume applies 005 after 004

**Tests**: none
**Status**: Done
**Gate**: build

---

### T2: ORM Tutor and Pet models

**What**: SQLAlchemy 2 models for tutors and pets with Mapped columns from T1.
**Where**: `main/models/tutors_pets.py`
**Depends on**: T1
**Reuses**: `main/models/base.py`, `main/models/appointment.py` FK to pets
**Requirement**: TUTOR-01, PET-01

**Done when**:

- [x] `Tutor` and `Pet` map all design fields
- [x] Exported from `main/models/__init__.py`
- [x] Appointment still references `pets.id`

**Tests**: none
**Status**: Done
**Gate**: build

---

### T3: Tutor Pydantic schemas

**What**: Create/Update/Schema/Page schemas for tutors; no CRM fields; strip blank name/phone.
**Where**: `main/schemas/tutors.py`
**Depends on**: T2
**Reuses**: `main/schemas/staff.py` page envelope shape
**Requirement**: TUTOR-01, TUTOR-02

**Done when**:

- [x] Create requires name+phone; Update editable fields only
- [x] Page envelope `count/next/previous/results`
- [x] No status/origin fields

**Tests**: none
**Status**: Done
**Gate**: build

---

### T4: Pet Pydantic schemas

**What**: Create/Update/Schema/Page for pets; species enum dog|cat|other; optional sex enum.
**Where**: `main/schemas/pets.py`
**Depends on**: T3
**Reuses**: tutor page envelope pattern
**Requirement**: PET-01, PET-02

**Done when**:

- [x] Create requires tutor_id, name, species
- [x] Species/sex enums match design
- [x] Page envelope matches SAQ style

**Tests**: none
**Status**: Done
**Gate**: build

---

### T5: Tutor CRUD routes + tests

**What**: `/v1/tutors` list/get/create/update with scopes, tenant 404, register router; pytest for TUTOR-01 ACs 1–10 and 401.
**Where**: `main/routes/tutors.py`
**Depends on**: T4
**Reuses**: `main/routes/staff.py` patterns, `paginate`, `Scopes.TUTOR_*`
**Requirement**: TUTOR-01, TUTOR-02

**Done when**:

- [x] Routes wired in `main/routes/__init__.py` under `/v1/tutors`
- [x] Tenant filter + 404 cross-tenant; scopes 403; no JWT 401
- [x] Tests in `tests/test_tutors.py` cover C1–C10
- [x] Gate: quick passes

**Tests**: integration
**Status**: Done
**Gate**: quick

---

### T6: Tutor search `q` + tests

**What**: List tutors filters by case-insensitive `q` on name|phone; empty q = unfiltered; tests C20–C22.
**Where**: `main/routes/tutors.py`
**Depends on**: T5
**Reuses**: SQLAlchemy `ilike` on ORM columns
**Requirement**: TUTOR-03

**Done when**:

- [x] `q` applied in API select, not only UI
- [x] Tests prove name and phone match; empty q returns full tenant page
- [x] Gate: quick passes

**Tests**: integration
**Status**: Done
**Gate**: quick

---

### T7: Pet CRUD routes + tests

**What**: Flat `/v1/pets` list (required tutor_id)/get/create/update; reject foreign/missing tutor; register router; pytest C11–C19 + C36–C37 edges that apply.
**Where**: `main/routes/pets.py`
**Depends on**: T6
**Reuses**: tutor get_tenant helper pattern, `Scopes.PET_*`
**Requirement**: PET-01, PET-02

**Done when**:

- [x] Routes under `/v1/pets`; list requires tutor_id
- [x] Create pet on inactive tutor → 409; duplicate phone tutors still allowed (tutor side already)
- [x] Tests in `tests/test_pets.py` cover C11–C19, C36
- [x] Gate: full passes

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T8: Soft-deactivate tutor/pet endpoints + tests

**What**: `DELETE` soft-deactivates; `PATCH .../activate` reactivates; default lists exclude inactive; no hard delete; tests C31–C35, C37.
**Where**: `main/routes/tutors.py`
**Depends on**: T7
**Reuses**: staff DELETE/activate HTTP shape; also add matching pet endpoints in `main/routes/pets.py` in this task
**Requirement**: LIFE-01

**Done when**:

- [x] Tutor and pet deactivate/reactivate work with manage scopes
- [x] Default list omits inactive; get-by-id still returns inactive for read
- [x] Row remains in DB after DELETE
- [x] Tests cover C31–C35 and C37
- [x] Gate: full passes

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T9: Web tutor and pet API clients

**What**: Typed BFF clients for tutors and pets list/create/update/deactivate/activate.
**Where**: `web/app/service/endpoints/tutors.ts`
**Depends on**: T8
**Reuses**: `web/app/service/endpoints/staff.ts`, `bff` from `api.ts`; add `pets.ts` alongside in this task
**Requirement**: UI-01

**Done when**:

- [x] TutorsApi and PetsApi expose methods used by UI
- [x] Types match API JSON (no CRM fields)
- [x] Lint clean for touched files

**Tests**: none
**Status**: Done
**Gate**: build

---

### T10: Web zod schemas for tutor/pet forms

**What**: Client validation schemas for tutor and pet create/edit (name/phone required; species enum).
**Where**: `web/app/schemas/tutors/tutor-schema.ts`
**Depends on**: T9
**Reuses**: `web/app/schemas/staff/staff-schema.ts`; add pet schema file in this task
**Requirement**: UI-01

**Done when**:

- [x] Tutor schema requires name+phone
- [x] Pet schema requires name+species
- [x] Messages pt-BR via existing schema-message utils if used

**Tests**: none
**Status**: Done
**Gate**: build

---

### T11: Tutores list page

**What**: `/tutors` list with search, empty/loading states, create form when `tutor:manage`, toast on errors.
**Where**: `web/app/(app)/tutors/page.tsx`
**Depends on**: T10
**Reuses**: `web/app/(app)/staff/page.tsx` density, React Query, sonner
**Requirement**: UI-01, UI-02

**Done when**:

- [x] Search wired to `q` API
- [x] Write controls hidden without manage
- [x] Empty state copy when zero results
- [x] Failed create shows toast/inline error

**Tests**: none
**Status**: Done
**Gate**: build

---

### T12: Tutor detail page with pets

**What**: `/tutors/[id]` shows tutor + pets list; create/edit pet when `pet:manage`; hide writes without scopes.
**Where**: `web/app/(app)/tutors/[id]/page.tsx`
**Depends on**: T11
**Reuses**: Tutores list patterns, PetsApi
**Requirement**: UI-01, UI-02

**Done when**:

- [x] Pets loaded by tutor_id
- [x] Pet write controls gated on pet:manage
- [x] Errors toasted; retry possible

**Tests**: none
**Status**: Done
**Gate**: build

---

### T13: App nav Tutores link

**What**: Add Tutores to authenticated layout nav next to Equipe/Grupos.
**Where**: `web/app/(app)/layout.tsx`
**Depends on**: T12
**Reuses**: existing `LINKS` array
**Requirement**: UI-01

**Done when**:

- [x] Nav link to `/tutors` labeled Tutores
- [x] Unauthenticated still redirects via existing layout behaviour
- [x] `npm --prefix web run lint` passes

**Tests**: none
**Status**: Done
**Gate**: build

---

## Handoff

**Settled mid-build:** none
**Dispatched:** Verifier FAIL on tutor search ILIKE wildcards, closed by `cf0bc9b` and `6f81e70`. Proofs 40 pass / 0 fail (`proofs.md` at `bee9cbc`). `validate_verification.py` has not exited 0; lessons were not distilled. The clean-tree check stays blocked by local untracked `.cursor/mcp.json` and an empty `uv.lock`.
**Walked:** Staff UI (2026-12-06). Sign-in is /login, clinic megavet. Seed groups: Reception has tutor:manage and pet:manage; Clinician has tutor:read and pet:read and not manage. The only seeded password account is the bootstrap admin. As that admin on /staff, invited Reception (reception.walk@gmail.com) and Clinician (clinician.walk@gmail.com), opened each Mailpit activation link on /activate, then signed in on /login. C28: /tutors with no session redirected to /login (Entrar no vet-lab). C23: Reception on /tutors saw search "Buscar por nome ou telefone" and tutor rows from the API; searching 11988887777 left only Ana Walk. C24: Reception submitted Novo tutor Ana Walk / 11988887777 and that row appeared in the list, first, newest id first. C25: Reception opened /tutors/298, saw "Nenhum pet cadastrado" and Novo pet, created Bidu (Cão), and the table showed Bidu, Cão, Ativo, Editar. C26: Sair, then Clinician on /tutors saw the search and rows including Ana Walk, and no Novo tutor, Cadastrar, or Editar. C27: Clinician on /tutors/298 saw Ana Walk and Bidu, and no Novo pet or Editar. C29: Reception searched zzz-sem-tutor-walk and the page showed "Nenhum tutor encontrado." with no table. C30: Reception submitted an empty Novo tutor; Nome and Telefone showed "Este campo é obrigatório."; the form stayed and the next submit created Ana Walk. Switching Reception to Clinician in the same tab first kept Reception write controls; after sign-in clears the cached session, that path shows Clinician with no write controls.

---

## Phase Execution Map

```
Phase 1 → Phase 2 → Phase 3 → Phase 4

Phase 1:  T1 → T2 → T3 → T4
Phase 2:  T5 → T6
Phase 3:  T7 → T8
Phase 4:  T9 → T10 → T11 → T12 → T13
```

Execution is strictly sequential. Total 13 tasks → offer batch sub-agents at Execute (~7-task batches: Phase1+2 | Phase3+4 or Phase1 | Phase2+3 | Phase4).
