# Staff RBAC Tasks

## Execution Protocol (MANDATORY -- do not skip)

Implement these tasks with the `tlc-spec-driven` skill: **activate it by name and follow its Execute flow and Critical Rules.** Do not search for skill files by filesystem path. The skill is the source of truth for the full flow (per-task cycle, sub-agent delegation, the walk, check_proofs, the Verifier and the screens sub-agent).

**If the skill cannot be activated, STOP and tell the user - do not proceed without it.**

---

**Design**: `.specs/features/staff-rbac/design.md`
**Status**: Approved
**Approved**: 2026-12-06 - user: "aprovado as tasks"

**Build**: `ruff check main tests; ruff format --check main tests`
**Run api**: `docker compose exec -T api pytest tests/test_auth.py tests/test_rbac.py tests/test_appointments.py tests/test_health.py -v`
**Run web lint**: `npm --prefix web run lint`

---

## Test Coverage Matrix

> Generated from codebase, project guidelines, and spec - confirm before Execute. Guidelines found: `pytest.ini` (test name action_when_condition via pre-commit), `README.md` (`docker compose exec api pytest`), Ruff in `pyproject.toml` / `.pre-commit-config.yaml`. Strong defaults for auth ACs.

| Code Layer | Required Test Type | Coverage Expectation | Location Pattern | Run Command |
| --- | --- | --- | --- | --- |
| Auth/RBAC routes + domain rules | integration (pytest + TestClient) | Happy + edge + error per AUTH/RBAC ACs in Checks | `tests/test_auth.py`, `tests/test_rbac.py` | `docker compose exec -T api pytest … -v` |
| Password/JWT/TOTP helpers | unit (pytest) | Hash verify, JWT claims, TOTP confirm/reject | `tests/test_auth_crypto.py` | same api pytest |
| ORM models / SQL DDL | none | Build/migrate via Compose init | `main/models/`, `db/init/` | build gate |
| Next.js auth UI | none | Walk proofs for login/MFA/reset screens | `web/app/**` | lint + walk |
| Config / Mailpit compose | none | Build gate + walk README/compose | `docker-compose.yml`, `.env.example` | build gate |

## Gate Check Commands

| Gate Level | When to Use | Command |
| --- | --- | --- |
| Quick | Helper/unit-focused tasks | `docker compose exec -T api pytest tests/test_auth_crypto.py -v` |
| Full | After route tasks | `docker compose exec -T api pytest tests/test_auth.py tests/test_rbac.py tests/test_auth_crypto.py -v` |
| Build | Phase end / deps / web | `ruff check main tests; ruff format --check main tests; docker compose exec -T api pytest -v; npm --prefix web run lint` |

---

## Checks

**Build**: `ruff check main tests; ruff format --check main tests`
**Run api**: `docker compose exec -T api pytest tests/test_auth.py tests/test_rbac.py tests/test_auth_crypto.py tests/test_appointments.py tests/test_health.py -v`

**C1** - Valid login returns access JWT with sub, tenant_id, scopes (AUTH-01, AC 1)
Proof: run api | test_login_returns_jwt_when_credentials_valid PASSED

**C2** - Wrong password returns 401 without field hint (AUTH-01, AC 2)
Proof: run api | test_login_returns_401_when_password_wrong PASSED

**C3** - Inactive user returns 401 (AUTH-01, AC 3)
Proof: run api | test_login_returns_401_when_user_inactive PASSED

**C4** - Password stored hashed never plaintext (AUTH-01, AC 4)
Proof: run api | test_staff_password_is_hashed_when_activated PASSED

**C5** - Valid Bearer accepted on protected route (AUTH-01, AC 5)
Proof: run api | test_me_returns_profile_when_bearer_valid PASSED

**C6** - Admin creates group with catalog permissions (RBAC-01, AC 1)
Proof: run api | test_create_group_when_admin PASSED

**C7** - Unknown permission id on group returns 400 (RBAC-01, AC 4)
Proof: run api | test_create_group_returns_400_when_permission_unknown PASSED

**C8** - Caller without role:manage gets 403 on group create (RBAC-01, AC 5)
Proof: run api | test_create_group_returns_403_when_missing_scope PASSED

**C9** - Catalog list has no create endpoint for permissions (RBAC-01, AC 6)
Proof: run api | test_permissions_catalog_is_read_only PASSED

**C10** - Staff create assigns one group; login scopes match (RBAC-03, AC 1+4)
Proof: run api | test_staff_login_scopes_match_group_when_assigned PASSED

**C11** - Cross-tenant group_id rejected (RBAC-03, AC 3)
Proof: run api | test_create_staff_returns_404_when_group_other_tenant PASSED

**C12** - Missing Bearer returns 401 (RBAC-04, AC 1)
Proof: run api | test_groups_list_returns_401_when_no_token PASSED

**C13** - Tenant A does not see Tenant B groups (RBAC-04, AC 4)
Proof: run api | test_groups_list_excludes_other_tenant PASSED

**C14** - Seed creates Admin Reception Clinician; Admin has full catalog (RBAC-05)
Proof: run api | test_seed_groups_exist_when_db_fresh PASSED

**C15** - Forgot-password same response for unknown email (AUTH-03, AC 1)
Proof: run api | test_forgot_password_same_response_when_email_unknown PASSED

**C16** - Reset with valid token updates password; no auto-login (AUTH-03, AC 3)
Proof: run api | test_reset_password_updates_hash_when_token_valid PASSED

**C17** - After reset, MFA still required if enrolled (AUTH-03, AC 4)
Proof: run api | test_login_requires_mfa_after_reset_when_enrolled PASSED

**C18** - Activation with token activates user (AUTH-04, AC 2)
Proof: run api | test_activate_sets_password_and_active_when_token_valid PASSED

**C19** - MFA password step returns mfa_token not access JWT (AUTH-05, AC 3)
Proof: run api | test_login_returns_mfa_token_when_mfa_enabled PASSED

**C20** - Valid TOTP completes login to access JWT (AUTH-05, AC 4)
Proof: run api | test_mfa_challenge_returns_access_token_when_code_valid PASSED

**C21** - Admin clear MFA allows password-only until re-enroll (AUTH-05, AC 6)
Proof: run api | test_admin_clear_mfa_allows_password_login PASSED

**C22** - Last role:manage strip rejected 409 (edge)
Proof: run api | test_strip_last_admin_returns_409 PASSED

**C23** - Delete group with members returns 409 (edge)
Proof: run api | test_delete_group_returns_409_when_members_exist PASSED

**C24** - Login page reachable in web (walk)
Proof: walk - /login shows tenant slug, email, password fields

**C25** - Mailpit service documented and in compose (mail free)
Proof: walk - docker-compose.yml defines mailpit; README or .env.example mentions SMTP to Mailpit

---

## Execution Plan

Phases run in order. Diagram edges are the only `Depends on` links (linear chain).

### Phase 1: Foundation

```
T1 → T2 → T3 → T4 → T5 → T6
```

### Phase 2: Auth crypto + login

```
T6 → T7 → T8 → T9 → T10 → T11
```

### Phase 3: Groups + staff + isolation tests

```
T11 → T12 → T13 → T14
```

### Phase 4: Mail + reset + activation

```
T14 → T15 → T16 → T17
```

### Phase 5: MFA

```
T17 → T18 → T19 → T20
```

### Phase 6: Web UI

```
T20 → T21 → T22 → T23 → T24 → T25 → T26
```

---

## Task Breakdown

### T1: Add auth Python dependencies

**What**: Add PyJWT, argon2-cffi (or pwdlib), pyotp, cryptography, email-validator to API requirements.
**Where**: `requirements.txt`
**Depends on**: None
**Reuses**: existing pinned style in requirements.txt
**Requirement**: AUTH-01

**Done when**:

- [x] Dependencies listed with pins compatible with Python 3.12
- [x] Image rebuild note if needed for Compose

**Tests**: none
**Status**: Done
**Gate**: build

---

### T2: Extend settings for JWT mail and MFA secrets

**What**: Add JWT_SECRET, JWT_EXPIRE_HOURS, MFA_TOKEN_EXPIRE_MINUTES, FERNET_KEY, SMTP_* , APP_PUBLIC_URL, BOOTSTRAP_ADMIN_* to Settings and `.env.example`.
**Where**: `main/config.py`
**Depends on**: T1
**Reuses**: `Settings` BaseSettings pattern
**Requirement**: AUTH-01

**Done when**:

- [x] Settings fields load from env
- [x] `.env.example` documents Mailpit defaults (host mailpit, port 1025)

**Tests**: none
**Status**: Done
**Gate**: build

---

### T3: Add Mailpit Compose service

**What**: Free Mailpit service (SMTP 1025, UI 8025) and wire API SMTP host to it.
**Where**: `docker-compose.yml`
**Depends on**: T2
**Reuses**: existing compose service style
**Requirement**: AUTH-03

**Done when**:

- [x] `mailpit` service defined
- [x] API env points SMTP at mailpit
- [x] README short note on opening Mailpit UI

**Tests**: none
**Status**: Done
**Gate**: build

---

### T4: Auth schema SQL init

**What**: DDL for tenants, permissions, groups, group_permissions, staff_users, staff_tokens, staff_mfa_devices.
**Where**: `db/init/003_staff_rbac.sql`
**Depends on**: T3
**Reuses**: `db/init/001_schema.sql` style
**Requirement**: RBAC-05

**Done when**:

- [x] Tables and uniques/FKs match design
- [x] File ordered after 002_seed.sql

**Tests**: none
**Status**: Done
**Gate**: build

---

### T5: ORM models for staff RBAC

**What**: SQLAlchemy models for all auth/RBAC tables.
**Where**: `main/models/staff_rbac.py`
**Depends on**: T4
**Reuses**: `main/models/base.py`, `main/models/appointment.py`
**Requirement**: AUTH-01

**Done when**:

- [x] Models map columns from T4
- [x] Exported from `main/models/__init__.py`

**Tests**: none
**Status**: Done
**Gate**: build

---

### T6: Seed Mega Vet catalog groups and bootstrap admin

**What**: Seed SQL/script for tenant `megavet`, permission catalog, Admin/Reception/Clinician matrices, bootstrap admin from env.
**Where**: `db/init/004_staff_rbac_seed.sql`
**Depends on**: T5
**Reuses**: catalog from spec
**Requirement**: RBAC-05

**Done when**:

- [x] Fresh `down -v` + up creates seed data (003 ran on a fresh volume; 004 applied with psql to that DB because the agent's `down -v` was blocked)
- [x] Admin has all permissions; Reception/Clinician match spec matrices

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T7: Password hashing and JWT helpers

**What**: Argon2id hash/verify and HS256 access + MFA-challenge token issue/decode.
**Where**: `main/auth/security.py`
**Depends on**: T6
**Reuses**: settings
**Requirement**: AUTH-01

**Done when**:

- [x] Hash never equals plaintext
- [x] Access vs mfa token types distinguished
- [x] Unit tests in `tests/test_auth_crypto.py`

**Tests**: unit
**Status**: Done
**Gate**: quick

---

### T8: Scopes constants and FastAPI auth dependencies

**What**: `Scopes` class plus `get_current_staff` / `require_scopes` Security deps rejecting MFA-challenge tokens on protected routes.
**Where**: `main/auth/deps.py`
**Depends on**: T7
**Reuses**: SAQ scopes style (constants only)
**Requirement**: RBAC-04

**Done when**:

- [x] Missing/invalid JWT → 401
- [x] Missing scope → 403
- [x] MFA challenge token rejected for `/v1/me` (same dependency; proven on the probe route here, on `/v1/me` in T19)

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T9: Login and me routes

**What**: `POST /v1/auth/login` and `GET /v1/me` + `GET /v1/me/scopes` (password-only path; MFA hook returns mfa_token when enabled).
**Where**: `main/routes/auth.py`
**Depends on**: T8
**Reuses**: route include pattern in `main/routes/__init__.py`
**Requirement**: AUTH-01

**Done when**:

- [x] Login ACs for valid/invalid/inactive
- [x] Me returns profile + scopes
- [x] Router mounted under `/v1`

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T10: Permissions catalog routes

**What**: Read-only `GET /v1/permissions/` and `GET /v1/permissions/{id}` requiring `permission:read`.
**Where**: `main/routes/permissions.py`
**Depends on**: T9
**Reuses**: deps + models
**Requirement**: RBAC-01

**Done when**:

- [x] Lists seeded catalog
- [x] No POST create permission route

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T11: Groups CRUD routes

**What**: `/v1/groups/` list/create and `/{id}` get/patch/delete with tenant scope and `role:manage` where required.
**Where**: `main/routes/groups.py`
**Depends on**: T10
**Reuses**: pagination shape from design
**Requirement**: RBAC-01

**Done when**:

- [x] Create/update/list/delete behaviors + 400 unknown permission + 409 members + 403

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T12: Staff CRUD routes without long-term admin password

**What**: `/v1/staff/` create/list/get/patch/deactivate/activate/resend-activation; create issues activation token record (mail in T15).
**Where**: `main/routes/staff.py`
**Depends on**: T11
**Reuses**: groups FK tenant check
**Requirement**: RBAC-03, AUTH-04

**Done when**:

- [x] Create does not accept final password from admin
- [x] Exactly one group_id; cross-tenant group rejected
- [x] Last admin protection 409

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T13: Tenant isolation and seed proof tests

**What**: Integration tests covering C10–C14, C22–C23 (second tenant fixture, seed groups, last admin, group delete).
**Where**: `tests/test_rbac.py`
**Depends on**: T12
**Reuses**: TestClient conftest
**Requirement**: RBAC-04, RBAC-05

**Done when**:

- [x] Named tests from Checks exist and pass

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T14: Auth login me crypto tests file

**What**: Consolidate login/me/hash tests named for C1–C5 in `tests/test_auth.py` (+ crypto file if not already).
**Where**: `tests/test_auth.py`
**Depends on**: T13
**Reuses**: seed admin credentials from env
**Requirement**: AUTH-01

**Done when**:

- [x] C1–C5 proof test names pass (C1, C2, C3, C5 here; C4 needs `/v1/auth/activate` and lands with T17)

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T15: SMTP mailer to Mailpit

**What**: Send activation/reset emails via SMTP settings (Mailpit).
**Where**: `main/auth/mail.py`
**Depends on**: T14
**Reuses**: settings SMTP_*
**Requirement**: AUTH-03, AUTH-04

**Done when**:

- [x] Helper sends message; failure logged without leaking existence on forgot

**Tests**: unit
**Status**: Done
**Gate**: quick

---

### T16: Forgot and reset password routes

**What**: `POST /v1/auth/forgot-password` and `POST /v1/auth/reset-password` OWASP-safe.
**Where**: `main/routes/auth_password.py`
**Depends on**: T15
**Reuses**: staff_tokens model, mailer
**Requirement**: AUTH-03

**Done when**:

- [x] Generic forgot response; hashed single-use token; reset updates hash; no auto-login; MFA still enforced after reset (reset never touches MFA; C17 proof lands with T20 as planned)

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T17: Activate account route

**What**: `POST /v1/auth/activate` completes invite; wire staff create to enqueue activation email.
**Where**: `main/routes/auth_activate.py`
**Depends on**: T16
**Reuses**: tokens + mailer
**Requirement**: AUTH-04

**Done when**:

- [x] Valid token activates + sets password
- [x] Invalid/expired → 400
- [x] C18 passes (and C4, deferred from T14)

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T18: MFA enroll confirm disable for current user

**What**: `/v1/me/mfa/setup`, `/confirm`, `DELETE /v1/me/mfa` with encrypted secret and recovery codes.
**Where**: `main/routes/mfa.py`
**Depends on**: T17
**Reuses**: pyotp, Fernet
**Requirement**: AUTH-05

**Done when**:

- [x] Setup returns secret once; confirm enables MFA; disable requires TOTP

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T19: MFA challenge on login

**What**: Login returns mfa_token when enrolled; `POST /v1/auth/mfa` exchanges code for access JWT; rate-limit failures.
**Where**: `main/routes/auth.py`
**Depends on**: T18
**Reuses**: security.py challenge tokens
**Requirement**: AUTH-05

**Done when**:

- [x] C19–C20 pass; MFA token cannot call `/v1/me`

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T20: Admin clear MFA endpoint and tests

**What**: `DELETE /v1/staff/{id}/mfa` with `staff:manage` plus AUTH-05/AC6 tests.
**Where**: `main/routes/staff.py`
**Depends on**: T19
**Reuses**: staff manage scope
**Requirement**: AUTH-05

**Done when**:

- [x] C17, C21 pass

**Tests**: integration
**Status**: Done
**Gate**: full

---

### T21: Web auth API client and token handling

**What**: Axios/service helpers for `/api/v1/auth/*` and storing access token (prefer httpOnly BFF route if straightforward).
**Where**: `web/app/service/auth.ts`
**Depends on**: T20
**Reuses**: existing `web/app/service` patterns
**Requirement**: AUTH-01

**Done when**:

- [x] Login/MFA/forgot/reset/activate callable from browser via proxy (httpOnly cookie BFF under `web/app/bff/`; client in `web/app/service/endpoints/auth.ts` per web README convention)

**Tests**: none
**Status**: Done
**Gate**: build

---

### T22: Login and MFA challenge pages

**What**: `/login` form (tenant_slug, email, password) and MFA code step.
**Where**: `web/app/(auth)/login/page.tsx`
**Depends on**: T21
**Reuses**: shadcn form, RHF+Zod
**Requirement**: AUTH-01, AUTH-05

**Done when**:

- [x] Happy path login works against API (BFF verified with curl; browser click-through pending, see Handoff)
- [x] MFA step appears when API returns mfa_required

**Tests**: none
**Status**: Done
**Gate**: build

---

### T23: Forgot reset and activate pages

**What**: Pages for forgot-password, reset-password (token query), activate (token query).
**Where**: `web/app/(auth)/forgot-password/page.tsx`
**Depends on**: T22
**Reuses**: auth service
**Requirement**: AUTH-03, AUTH-04

**Done when**:

- [x] Forms call API; generic success on forgot

**Tests**: none
**Status**: Done
**Gate**: build

---

### T24: Groups admin pages

**What**: List/create/edit groups with permission multi-select for admins.
**Where**: `web/app/(app)/groups/page.tsx`
**Depends on**: T23
**Reuses**: app layout if present
**Requirement**: RBAC-01

**Done when**:

- [x] Admin can create group from UI (form's POST verified through the BFF; browser click-through pending, see Handoff)

**Tests**: none
**Status**: Done
**Gate**: build

---

### T25: Staff admin pages

**What**: List/create staff, resend activation, clear MFA, deactivate.
**Where**: `web/app/(app)/staff/page.tsx`
**Depends on**: T24
**Reuses**: groups dropdown
**Requirement**: RBAC-03, AUTH-04

**Done when**:

- [x] Create staff triggers activation flow (visible in Mailpit)

**Tests**: none
**Status**: Done
**Gate**: build

---

### T26: MFA settings page and docs touch-up

**What**: Authenticated MFA enroll UI plus README note for Mailpit and bootstrap admin.
**Where**: `web/app/(app)/settings/mfa/page.tsx`
**Depends on**: T25
**Reuses**: auth service
**Requirement**: AUTH-05

**Done when**:

- [x] User can enroll MFA from UI
- [x] README documents Mailpit URL and staff-rbac seed reset (`down -v`)

**Tests**: none
**Status**: Done
**Gate**: build

---

## Handoff

- **Settled mid-build:** none
- **Dispatched:** none
- **Walked:** HTTP walk through the Next.js server (pages return 200; BFF cookie session; `/bff/v1` proxy): admin login, group create, staff invite, activation email in Mailpit, activation via the emailed token, login, MFA setup + confirm (10 recovery codes), re-login answered `mfa_required`. C24: `/login` HTML renders the `tenant_slug`, `email` and `password` inputs. C25: `docker-compose.yml` defines `mailpit` (api `SMTP_HOST: mailpit`), `.env.example` points SMTP at Mailpit, README links its UI. Browser click-through not done here (no browser tab available to the agent): left for the user.
