# Access profiles Tasks

## Execution Protocol (MANDATORY -- do not skip)

Implement these tasks with the `tlc-spec-driven` skill: **activate it by name and follow its Execute flow and Critical Rules.** Do not search for skill files by filesystem path. The skill is the source of truth for the full flow (per-task cycle, sub-agent delegation, the walk, check_proofs, the Verifier and the screens sub-agent).

**If the skill cannot be activated, STOP and tell the user - do not proceed without it.**

---

**Design**: skipped. No `design.md`. The work follows the current seed, group routes, and groups form.
**Status**: Draft
**Build**: `ruff check main tests; ruff format --check main tests; npm --prefix web run lint -- --max-warnings=0`
**Run api**: `docker compose exec -T api pytest -v`

Waiting for the user to approve these tasks. Execute starts after that approval is written here in the user's words.

---

## Test Coverage Matrix

> Generated from codebase, project guidelines, and spec - confirm before Execute. Guidelines found: `README.md` (`docker compose exec api pytest`), `pytest.ini` (`testpaths = tests`), `pyproject.toml` (Ruff), `.pre-commit-config.yaml` (test names `test_<action>_when_<condition>`; commit prefixes `feat|fix|refactor|docs|test|chore`; web hook `npm --prefix web run lint -- --max-warnings=0`). No web unit runner: `web/package.json` scripts are `dev`, `build`, `start`, `lint`.

| Code Layer | Required Test Type | Coverage Expectation | Location Pattern | Run Command |
| --- | --- | --- | --- | --- |
| Seed SQL and in-place rename | integration | Fresh job names and matrices; rename keeps links and `staff.group_id`; name clash and existing empty jobs | `db/init/004_staff_rbac_seed.sql`, `db/init/006_document_templates.sql`, `db/init/007_access_profiles.sql`, `tests/test_access_profiles.py` | `docker compose exec -T api pytest tests/test_access_profiles.py -v` |
| Mega Vet group lookups in the suite | integration | Every megavet seed lookup uses the job name; `make_tenant()` groups stay as the fixture creates them | `tests/test_rbac.py`, `tests/test_document_templates.py`, `tests/test_auth.py`, `tests/test_tutors.py`, `tests/test_pets.py`, `tests/conftest.py` | `docker compose exec -T api pytest -v` |
| Bootstrap group lookup | integration | New admin lands on Administrador; JWT after rename includes `role:manage` and `document:manage` | `main/auth/bootstrap.py`, `tests/test_access_profiles.py` | `docker compose exec -T api pytest tests/test_access_profiles.py -v` |
| Group create and update | integration | Empty `permission_ids` stored; unknown id 400; duplicate name 409; last `role:manage` 409 and unchanged; missing scope 403 | `main/schemas/groups.py`, `main/routes/groups.py`, `tests/test_access_profiles.py`, `tests/test_rbac.py` | `docker compose exec -T api pytest tests/test_access_profiles.py tests/test_rbac.py -v` |
| New-group form | walk | A name with no permission checked saves, and `/groups` lists that group with no permissions | `web/app/schemas/groups/group-schema.ts` | `npm --prefix web run lint -- --max-warnings=0` |

## Gate Check Commands

> Generated from codebase - confirm before Execute. Pytest runs inside the `api` container (`-T` so the command does not wait for a TTY). `-v` prints `PASSED` on the test's line.

| Gate Level | When to Use | Command |
| --- | --- | --- |
| Quick | Seed, rename, and bootstrap tests in the new file | `docker compose exec -T api pytest tests/test_access_profiles.py -v` |
| RBAC | After Mega Vet names change in `tests/test_rbac.py` | `docker compose exec -T api pytest tests/test_rbac.py tests/test_access_profiles.py -v` |
| Documents | After `tests/test_document_templates.py` | `docker compose exec -T api pytest tests/test_document_templates.py -v` |
| Auth | After `tests/test_auth.py` and the conftest default | `docker compose exec -T api pytest tests/test_auth.py -v` |
| Tutors | After `tests/test_tutors.py` | `docker compose exec -T api pytest tests/test_tutors.py -v` |
| Pets | After `tests/test_pets.py` | `docker compose exec -T api pytest tests/test_pets.py -v` |
| Full | After group create/update behavior | `docker compose exec -T api pytest -v` |
| Build | Form schema, and the proof run | `ruff check main tests; ruff format --check main tests; docker compose exec -T api pytest -v; npm --prefix web run lint -- --max-warnings=0` |

## Seed names in tests

Mega Vet seed groups are Administrador, Recepcionista, and Veterinário. `make_tenant()` still inserts Admin and Reception for the tenant it creates. Leave those strings. `tests/conftest.py` `make_staff` defaults to megavet, so its default group name becomes Recepcionista in T5. A call that passes `tenant=other` (or any tenant from `make_tenant()`) and `"Admin"` or `"Reception"` stays on those fixture names.

`document:manage` is already in the catalog. This feature adds no permission name. `main/auth/guards.py` already returns 409 when a change would remove the last active `role:manage`. Keep that guard. `BOOTSTRAP_ADMIN_NAME` in `main/config.py` is the person's display name and stays `Admin`.

The document-template editor is uncommitted in this tree. When a task touches `db/init/006_document_templates.sql`, `tests/test_rbac.py`, or `tests/test_document_templates.py`, change only what that task names. Leave the rest of those edits in place.

Test function names below are the Checks proofs. Use those names. Pre-commit rejects a test whose name has no `when_` condition.

---

## Execution Plan

Phases run in order. Tasks inside a phase run in order.

### Phase 1: Seed files

```
T1 → T2
```

### Phase 2: Mega Vet cutover

```
T2 → T3 → T4 → T5 → T6 → T7
```

### Phase 3: Empty permission API

```
T7 → T8 → T9
```

### Phase 4: New-group form

```
T9 → T10
```

---

## Task Breakdown

### Phase 1: Seed files

### T1: Rename existing groups in place

**What**: Add an idempotent migration that renames Admin, Reception, and Clinician in place, and inserts Esteticista and Gestor only when that tenant does not already have them.
**Where**: `db/init/007_access_profiles.sql`
**Depends on**: None
**Reuses**: `db/init/006_document_templates.sql` (applied once on a database that already ran init), `group_permissions` keyed by `group_id`
**Requirement**: PROF-06

**Done when**:

- [ ] For each tenant, Admin becomes Administrador only when that tenant has no Administrador. Reception becomes Recepcionista, and Clinician becomes Veterinário, under the same rule. The row keeps its id, so permission links and `staff.group_id` stay.
- [ ] When the Portuguese name already exists, the English row keeps its name and the file does not insert a second Portuguese row.
- [ ] Esteticista and Gestor are inserted for a tenant that lacks them, with no permissions. A row that already exists keeps the permissions it already has.
- [ ] The file does not insert a permission name, and it has no `BEGIN` or `COMMIT`, so a test can roll it back.
- [ ] `tests/test_access_profiles.py` runs the file's statements on the open test session, asserts, and does not commit. Rollback leaves megavet as it was when the test started.
- [ ] Tests, with these names: `test_rename_keeps_permissions_and_staff_when_english_groups_exist` (run the statements twice and still have one row per job name), `test_rename_leaves_english_group_when_target_name_exists` (all three pairs), `test_rename_keeps_permissions_when_job_already_exists` (Esteticista and Gestor).
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_access_profiles.py -v`

**Tests**: integration
**Gate**: quick

**Commit**: `feat: rename existing job groups in place`

---

### T2: Seed the five job names on a fresh database

**What**: An empty database gets Administrador, Recepcionista, Veterinário, Esteticista, and Gestor from `004`, and `document:manage` is granted to Administrador.
**Where**: `db/init/004_staff_rbac_seed.sql`
**Depends on**: T1
**Reuses**: the current catalog insert in `004` and the `document:manage` insert in `006`
**Requirement**: PROF-01, PROF-02, PROF-03, PROF-04, PROF-05, PROF-07

**Done when**:

- [ ] `004` inserts those five groups for `megavet` and does not insert Admin, Reception, or Clinician.
- [ ] Administrador is joined to every permission `004` inserts. Recepcionista is joined only to `staff:read`, `permission:read`, `tutor:read`, `tutor:manage`, `pet:read`, `pet:manage`, `appointment:read`, `appointment:manage`, `crm:read`, `crm:manage`. Veterinário is joined only to `tutor:read`, `pet:read`, `appointment:read`, `appointment:manage`, `crm:read`. Esteticista and Gestor get no `group_permissions` rows.
- [ ] `004` inserts no permission name that is not already in that file's catalog list.
- [ ] `db/init/006_document_templates.sql` grants `document:manage` with `g.name = 'Administrador'`. The table, the permission insert, and the rest of that uncommitted file stay.
- [ ] After `004` then `006`, `007` changes nothing: the Portuguese rows exist, and the two empty jobs exist.
- [ ] README's seed bullet names the five job groups and says an existing database needs `007` applied once.
- [ ] Tests, with these names, read the init files and fail when a name or set is missing: `test_fresh_seed_lists_five_job_groups_when_init_sql_read`, `test_fresh_seed_grants_administrador_catalog_when_init_sql_read`, `test_fresh_seed_grants_recepcionista_set_when_init_sql_read`, `test_fresh_seed_grants_veterinario_set_when_init_sql_read`, `test_fresh_seed_leaves_esteticista_and_gestor_empty_when_init_sql_read`, `test_fresh_seed_adds_no_permission_name_when_init_sql_read`.
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_access_profiles.py -v`

**Tests**: integration
**Gate**: quick

**Commit**: `feat: seed clinic job names for a fresh database`

---

### Phase 2: Mega Vet cutover

### T3: Point the RBAC tests at the Mega Vet job names

**What**: Apply `007` to the running database, then make `tests/test_rbac.py` assert the five job groups and the unchanged catalog.
**Where**: `tests/test_rbac.py`
**Depends on**: T2
**Reuses**: `CATALOG`, `RECEPTION`, and `CLINICIAN` in that file; `document:manage` is already in `CATALOG` in this working tree
**Requirement**: PROF-01, PROF-02, PROF-03, PROF-04, PROF-05, PROF-07

**Done when**:

- [ ] `007` is applied once to the running Postgres: `docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /docker-entrypoint-initdb.d/007_access_profiles.sql'`. It is safe to run again.
- [ ] `test_seed_groups_exist_when_db_fresh` is replaced by `test_megavet_lists_five_job_groups_when_seeded`, `test_administrador_holds_catalog_when_seeded` (the set equals every catalog name, including `document:manage`, `role:manage`, and `staff:manage`), `test_recepcionista_holds_reception_set_when_seeded`, `test_veterinario_holds_clinician_set_when_seeded`, `test_esteticista_and_gestor_hold_no_permissions_when_seeded`, and `test_catalog_names_unchanged_when_profiles_seeded` (exactly the current `CATALOG` set).
- [ ] Mega Vet lookups in this file use Administrador, Recepcionista, and Veterinário. Lookups of a `make_tenant()` group stay Admin or Reception. The name rule at the top of this file applies.
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_rbac.py tests/test_access_profiles.py -v`
- [ ] Document, auth, tutor, and pet tests still name the old megavet groups until T4–T7. Their gates are those later tasks.

**Tests**: integration
**Gate**: rbac

**Commit**: `test: expect Mega Vet groups under the job names`

---

### T4: Point document-template tests at the Mega Vet job names

**What**: Document-template tests that sign in as a Mega Vet seed group use Administrador and Veterinário.
**Where**: `tests/test_document_templates.py`
**Depends on**: T3
**Reuses**: `_headers` in that file
**Requirement**: PROF-01

**Done when**:

- [ ] The default group and every megavet `"Admin"` argument become Administrador. Megavet `"Clinician"` becomes Veterinário.
- [ ] `"Admin"` passed with `tenant=other` stays, because `make_tenant()` still creates Admin.
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_document_templates.py -v`

**Tests**: integration
**Gate**: documents

**Commit**: `test: follow renamed groups in document template tests`

---

### T5: Point auth tests at the Mega Vet job names

**What**: Auth tests and the default `make_staff` group follow the renamed Mega Vet groups.
**Where**: `tests/test_auth.py`
**Depends on**: T4
**Reuses**: `make_staff` in `tests/conftest.py`
**Requirement**: PROF-01

**Done when**:

- [ ] Megavet `"Reception"` becomes Recepcionista, including the `/v1/me` assertion that the group name is Recepcionista. Megavet `"Clinician"` becomes Veterinário.
- [ ] `make_staff`'s default `group_name` in `tests/conftest.py` becomes `Recepcionista`. `make_tenant()` still creates Admin (full catalog) and Reception (`staff:read` only).
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_auth.py -v`

**Tests**: integration
**Gate**: auth

**Commit**: `test: follow renamed groups in auth tests`

---

### T6: Point tutor tests at the Mega Vet job names

**What**: Tutor tests that use a Mega Vet seed group use Recepcionista, Veterinário, and Administrador.
**Where**: `tests/test_tutors.py`
**Depends on**: T5
**Reuses**: `_headers` in that file
**Requirement**: PROF-01

**Done when**:

- [ ] Megavet Reception, Clinician, and Admin become Recepcionista, Veterinário, and Administrador. `"Admin"` with `tenant=other` stays.
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_tutors.py -v`

**Tests**: integration
**Gate**: tutors

**Commit**: `test: follow renamed groups in tutor tests`

---

### T7: Point pet tests at the Mega Vet job names

**What**: Pet tests that use a Mega Vet seed group use Recepcionista, Veterinário, and Administrador.
**Where**: `tests/test_pets.py`
**Depends on**: T6
**Reuses**: `_headers` in that file
**Requirement**: PROF-01

**Done when**:

- [ ] Megavet Reception, Clinician, and Admin become Recepcionista, Veterinário, and Administrador. `"Admin"` with `tenant=other` stays.
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_pets.py -v`
- [ ] The suite is green: `docker compose exec -T api pytest -v`

**Tests**: integration
**Gate**: pets

**Commit**: `test: follow renamed groups in pet tests`

---

### Phase 3: Empty permission API

### T8: Resolve the bootstrap admin on Administrador

**What**: `bootstrap_admin` looks up the group named Administrador. A login after the rename still carries `role:manage` and `document:manage`.
**Where**: `main/auth/bootstrap.py`
**Depends on**: T7
**Reuses**: `asyncio.run` in `tests/test_auth_crypto.py`; `get_session` after the `client` fixture has started the app
**Requirement**: PROF-02

**Done when**:

- [ ] The lookup is `Group.name == "Administrador"`. `BOOTSTRAP_ADMIN_NAME` stays `Admin`.
- [ ] `test_bootstrap_admin_joins_administrador_when_created`: a tenant whose group is Administrador gets the new staff on that group.
- [ ] `test_bootstrap_admin_skips_when_group_still_named_admin`: `make_tenant()`'s Admin group does not receive the bootstrap staff.
- [ ] `test_bootstrap_login_includes_manage_scopes_when_renamed`: the bootstrap admin's access token includes `role:manage` and `document:manage`.
- [ ] Call `bootstrap_admin` through `asyncio.run` and one session from `get_session()`. Do not add pytest-asyncio.
- [ ] Gate check passes: `docker compose exec -T api pytest tests/test_access_profiles.py -v`

**Tests**: integration
**Gate**: quick

**Commit**: `feat: attach bootstrap admin to Administrador`

---

### T9: Accept a group with no permissions

**What**: Create and update accept `permission_ids: []`. Unknown ids, duplicate names, the last `role:manage`, and a caller without that scope keep their current HTTP statuses.
**Where**: `main/schemas/groups.py`
**Depends on**: T8
**Reuses**: `load_permissions` and `commit_or_conflict` in `main/routes/groups.py`; `ensure_role_manager_remains` in `main/auth/guards.py`
**Requirement**: PROF-08, PROF-09, PROF-10, PROF-11, PROF-12, PROF-13

**Done when**:

- [ ] `GroupCreateSchema.permission_ids` and `GroupUpdateSchema.permission_ids` no longer use `min_length=1`. An empty list is valid. Omitting the field on create is still invalid. Omitting it on update still means "leave permissions as they are".
- [ ] `load_permissions` returns `[]` for an empty id list and does not answer 400. An id outside the catalog is still 400, on create and on update.
- [ ] The last-`role:manage` check runs before the group's permissions are replaced. A 409 leaves the group unchanged. `guards.py` stays as it is.
- [ ] `test_create_group_returns_201_when_permission_ids_empty`: `POST /v1/groups/` with a name and `permission_ids: []` returns 201 and `"permissions": []`.
- [ ] `test_update_group_clears_permissions_when_another_role_manager_remains`: patch to `[]` returns 200 and stores no permissions while another active staff member still has `role:manage`.
- [ ] `test_group_returns_409_when_name_exists`: a duplicate name on create and on update returns 409, and the update does not rename the group.
- [ ] `test_clear_permissions_returns_409_when_last_role_manager`: `permission_ids: []` on the only active role-manager group returns 409, and that group's permission names are the same as before the request.
- [ ] `test_create_group_returns_400_when_permission_unknown` and `test_update_group_returns_400_when_permission_unknown` still pass.
- [ ] `test_create_group_returns_403_when_missing_scope` still covers create and update, and also sends `permission_ids: []` on both. The caller is a Mega Vet group without `role:manage`.
- [ ] Gate check passes: `docker compose exec -T api pytest -v`
- [ ] No test is deleted, skipped, or weakened.

**Tests**: integration
**Gate**: full

**Commit**: `feat: allow a group with no permissions`

---

### Phase 4: New-group form

### T10: Save the new-group form with nothing checked

**What**: The new-group form submits a name when every permission checkbox is unchecked, and `/groups` lists that group with no permissions.
**Where**: `web/app/schemas/groups/group-schema.ts`
**Depends on**: T9
**Reuses**: `web/app/(app)/groups/page.tsx`, which already joins `group.permissions` and already posts `permission_ids`
**Requirement**: PROF-14

**Done when**:

- [ ] `permission_ids` accepts an empty array. The "Escolha pelo menos uma permissão." check is gone.
- [ ] The list cell stays the joined permission names, so an empty list renders no permission names.
- [ ] Walk: sign in at `/login` as the bootstrap admin for clinic `megavet`, open `/groups`, submit the new-group form with a name and no permission checked, and the groups table shows that name with no permission names.
- [ ] Gate check passes: `ruff check main tests; ruff format --check main tests; docker compose exec -T api pytest -v; npm --prefix web run lint -- --max-warnings=0`

**Tests**: walk
**Gate**: build

**Commit**: `feat: save a new group with no permission checked`

---

## Checks

**C1** - A fresh Mega Vet seed creates exactly Administrador, Recepcionista, Veterinário, Esteticista, and Gestor (PROF-01, AC 1)
Proof: run api | test_fresh_seed_lists_five_job_groups_when_init_sql_read PASSED
Proof: run api | test_megavet_lists_five_job_groups_when_seeded PASSED

**C2** - Administrador holds every catalog permission, including `document:manage`, `role:manage`, and `staff:manage` (PROF-02, AC 2)
Proof: run api | test_fresh_seed_grants_administrador_catalog_when_init_sql_read PASSED
Proof: run api | test_administrador_holds_catalog_when_seeded PASSED

**C3** - Recepcionista holds only `staff:read`, `permission:read`, `tutor:read`, `tutor:manage`, `pet:read`, `pet:manage`, `appointment:read`, `appointment:manage`, `crm:read`, and `crm:manage` (PROF-03, AC 3)
Proof: run api | test_fresh_seed_grants_recepcionista_set_when_init_sql_read PASSED
Proof: run api | test_recepcionista_holds_reception_set_when_seeded PASSED

**C4** - Veterinário holds only `tutor:read`, `pet:read`, `appointment:read`, `appointment:manage`, and `crm:read` (PROF-04, AC 4)
Proof: run api | test_fresh_seed_grants_veterinario_set_when_init_sql_read PASSED
Proof: run api | test_veterinario_holds_clinician_set_when_seeded PASSED

**C5** - Esteticista and Gestor hold no permission (PROF-05, AC 5)
Proof: run api | test_fresh_seed_leaves_esteticista_and_gestor_empty_when_init_sql_read PASSED
Proof: run api | test_esteticista_and_gestor_hold_no_permissions_when_seeded PASSED

**C6** - Admin, Reception, and Clinician are renamed in place; permission links and `staff.group_id` stay (PROF-06, AC 6)
Proof: run api | test_rename_keeps_permissions_and_staff_when_english_groups_exist PASSED

**C7** - The catalog gains no permission name (PROF-07, AC 7)
Proof: run api | test_fresh_seed_adds_no_permission_name_when_init_sql_read PASSED
Proof: run api | test_catalog_names_unchanged_when_profiles_seeded PASSED

**C8** - `POST /v1/groups/` with a name and `permission_ids: []` returns 201 and stores no permissions (PROF-08, AC 1)
Proof: run api | test_create_group_returns_201_when_permission_ids_empty PASSED

**C9** - Replacing permissions with `[]` stores no permissions when another active staff member still has `role:manage` (PROF-09, AC 2)
Proof: run api | test_update_group_clears_permissions_when_another_role_manager_remains PASSED

**C10** - An unknown permission id on create or update returns 400 (PROF-10, AC 3)
Proof: run api | test_create_group_returns_400_when_permission_unknown PASSED
Proof: run api | test_update_group_returns_400_when_permission_unknown PASSED

**C11** - A duplicate group name on create or update returns 409 (PROF-11, AC 4)
Proof: run api | test_group_returns_409_when_name_exists PASSED

**C12** - Clearing the last active `role:manage` returns 409 and leaves the group unchanged (PROF-12, AC 5)
Proof: run api | test_clear_permissions_returns_409_when_last_role_manager PASSED

**C13** - A caller without `role:manage` receives 403 on create and on update (PROF-13, AC 6)
Proof: run api | test_create_group_returns_403_when_missing_scope PASSED

**C14** - Saving the new-group form with a name and no permission checked lists that group on `/groups` with no permissions (PROF-14, AC 7)
Proof: walk - /groups, signed in as the bootstrap admin, submits a name with no permission checked and lists that group with no permissions

**C15** - When the Portuguese name already exists, the English group stays and no duplicate is inserted (PROF-06, edge)
Proof: run api | test_rename_leaves_english_group_when_target_name_exists PASSED

**C16** - An existing Esteticista or Gestor is not inserted again and keeps its permissions (PROF-05, edge)
Proof: run api | test_rename_keeps_permissions_when_job_already_exists PASSED

**C17** - After the rename, the bootstrap admin's JWT includes `role:manage` and `document:manage`, and a new bootstrap user is created on Administrador (PROF-02, edge)
Proof: run api | test_bootstrap_login_includes_manage_scopes_when_renamed PASSED
Proof: run api | test_bootstrap_admin_joins_administrador_when_created PASSED
Proof: run api | test_bootstrap_admin_skips_when_group_still_named_admin PASSED

---

## Handoff

**Settled mid-build:** none
**Dispatched:** none
**Walked:** none

---

## Phase Execution Map

```
Phase 1 → Phase 2 → Phase 3 → Phase 4

Phase 1:  T1 → T2
Phase 2:  T2 → T3 → T4 → T5 → T6 → T7
Phase 3:  T7 → T8 → T9
Phase 4:  T9 → T10
```

Ten tasks, four phases. Execute offers batch workers when the user has approved these tasks, because the count is over one batch. This map matches each `Depends on`.
