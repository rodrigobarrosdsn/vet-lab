# Staff RBAC Specification

**Approved**: 2026-12-06 - user: "os 5 aprovados da sepc"

## Problem Statement

Clinic staff need to sign in to `vet-lab` and only reach what their job allows. Hard-coded roles (admin / reception / clinician) are too rigid: Mega Vet (and later tenants) must compose named groups from a fixed permission catalog, the same shape used in SAQ backoffice (Role ↔ Policy ↔ User). Day-1 includes password reset, staff activation, and TOTP MFA, following OWASP auth guidance (no permission bitmaps / encrypted JWT claims).

## Goals

- [ ] A staff member can authenticate with email+password (+ MFA when enrolled) and receive a JWT scoped to one tenant
- [ ] An authorized admin can create/edit groups by attaching catalog permissions and assign exactly one group per user
- [ ] Every authenticated API call enforces tenant isolation and required scopes (401 / 403)
- [ ] Staff can reset a forgotten password and complete activation without bypassing MFA (OWASP)
- [ ] Staff can enroll and use TOTP MFA; admins can clear MFA for recovery

## Out of Scope

| Feature | Reason |
| --- | --- |
| Institutional site auth | Public marketing only (AD-006) |
| SSO / OAuth / social login | Day-1 is email+password (AD-008) |
| Permission bitmap / encrypted `eux` claims | Slim JWT (AD-009); scopes stay explicit strings |
| Inventing new permission strings in the UI | Catalog is code/migration seeded, like SAQ |
| Multiple groups per user | One group per user (AD-009) |
| Tutor/pet/agenda/CRM UI and business rules | Separate features; only their permission names live in the catalog here |
| SMS / email OTP as MFA factor | TOTP app only on day-1 |
| Hardware WebAuthn/passkeys | Later |
| Refresh-token rotation / session list UI | Access JWT; outstanding reset tokens invalidated on password change |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Token shape | JWT HS256 access token; claims include `sub` (user id), `tenant_id`, `scopes` (string list), `exp`, `iat`, `jti` | Matches AD-009; enough for FastAPI dependency checks | y — AD-009 |
| Token lifetime | Access token expires in 8 hours; no refresh token on day-1 | Covers a clinic shift; re-login after expiry | y — user 2026-12-06 |
| Groups per user | Exactly one group | Same as SAQ backoffice UserRole | y — AD-009 |
| Permission catalog mutability | Catalog seeded by migration/code; UI only lists and attaches | Same as SAQ Policy read-only catalog | y — AD-009 |
| Seed tenant | Mega Vet e Pet as first tenant | AD-008 | y — AD-008 |
| Seed groups | `Admin` (all catalog scopes), `Reception`, `Clinician` with sensible defaults; all editable/deletable except last Admin with `role:manage` if that would lock the tenant out | Gives Carol a starting point without freezing names | y — user 2026-12-06 (Reception/Clinician matrices as in catalog section) |
| Password storage | Argon2id (or bcrypt if Argon2 unavailable in image) | Industry default for password hashing | y — user 2026-12-06 |
| Email uniqueness | Email unique per tenant (same person could exist in another tenant later) | Multi-tenant SaaS | y — user 2026-12-06 |
| Who bootstraps first admin | Seed SQL / env bootstrap creates one Admin user for Mega Vet | No self-signup on day-1 | y — user 2026-12-06 |
| Persistence style | SQLAlchemy 2 async **ORM** only for app queries; no `text()` in routes; `db/init` DDL stays | User: market ORM standard; remove project `text()` (2026-12-06) | y — user 2026-12-06 |
| Auth security baseline | OWASP Forgot Password + MFA / ASVS V6 | User confirmed "3 owasp" | y — user 2026-12-06 |
| MFA type | TOTP + recovery codes; admin can clear MFA | Market + SAQ shape | y |
| MFA policy | **Optional** per staff user | User: "2 - a" | y — user 2026-12-06 |
| Password reset | Forgot + token email + set password; no auto-login; does not bypass MFA | OWASP | y |
| Activation | Invite/activation token; admin does not set long-term password | OWASP + SAQ first-access slimmed | y |
| Mail provider day-1 | **Mailpit** in Compose (free SMTP catcher + UI); swappable SMTP later | User needs free alternative | y — user 2026-12-06 |

**Open questions:** none — design can be approved.

---

## User Stories

### P1: Staff login with JWT ⭐ MVP

**User Story**: As a clinic staff member, I want to sign in with email and password so that I can use the SaaS app for my tenant.

**Why P1**: Nothing else in the SaaS is reachable without auth.

**Acceptance Criteria** (each line is one EARS pattern):

1. WHEN a staff member submits a valid email and password for their tenant THEN the system SHALL return HTTP 200 with a JWT access token whose claims include `sub`, `tenant_id`, and `scopes` matching that user's group permissions
2. IF the email or password is wrong THEN the system SHALL return HTTP 401 without revealing which field failed
3. IF the user is inactive THEN the system SHALL return HTTP 401
4. The system SHALL store only a password hash (never plaintext)
5. WHILE the access token is unexpired and valid THEN the system SHALL accept it on protected routes as the caller identity

**Independent Test**: Seed Mega Vet + Admin user; `POST /auth/login` returns JWT; `GET` of a protected route with `Authorization: Bearer` succeeds.

---

### P1: Permission catalog and custom groups ⭐ MVP

**User Story**: As a tenant admin, I want to create named groups and attach permissions from a fixed catalog so that reception and clinicians get different access without a code change.

**Why P1**: Replaces hard-coded roles; required by AD-009.

**Acceptance Criteria**:

1. WHEN an authenticated caller with `role:manage` creates a group with a name and at least one catalog permission id THEN the system SHALL persist the group for that `tenant_id` and return it with its permissions
2. WHEN an authenticated caller with `role:manage` updates a group's name or permission set THEN the system SHALL persist the merge/replace as specified by the API and return the updated group
3. WHEN an authenticated caller with `permission:read` lists the catalog THEN the system SHALL return all seeded permissions (id, name `resource:action`, description)
4. IF a create/update group request references an unknown permission id THEN the system SHALL return HTTP 400
5. IF a caller without `role:manage` attempts to create or update a group THEN the system SHALL return HTTP 403
6. The system SHALL NOT provide an API to create new permission catalog entries at runtime

**Independent Test**: As Admin, create group "Plantão" with `appointment:read` only; list shows it; a user in that group cannot hit a `tutor:create` route (403).

---

### P1: Assign group to staff user ⭐ MVP

**User Story**: As a tenant admin, I want to create staff users and assign exactly one group so that each person gets the right scopes on next login.

**Why P1**: Completes the User → Group → Permissions chain.

**Acceptance Criteria**:

1. WHEN an authenticated caller with `staff:manage` creates a staff user (email, name, password, group_id) for the tenant THEN the system SHALL persist the user hashed password and single group link
2. WHEN an authenticated caller with `staff:manage` changes a user's group THEN the system SHALL replace the previous group link so the user has exactly one group
3. IF create staff is called with a group_id from another tenant THEN the system SHALL return HTTP 400 or 404 without leaking cross-tenant data
4. WHEN the user next logs in after a group change THEN the system SHALL issue a JWT whose `scopes` reflect the new group only
5. IF a caller without `staff:manage` attempts to create or reassign staff THEN the system SHALL return HTTP 403

**Independent Test**: Create user in Reception seed group; login JWT scopes match Reception; reassign to Clinician; new login scopes match Clinician.

---

### P1: Enforce scopes and tenant on routes ⭐ MVP

**User Story**: As the system, I want every protected route to require authentication, tenant match, and required scopes so that unauthorized staff cannot read or change data.

**Why P1**: Security boundary for all later features.

**Acceptance Criteria**:

1. IF a protected route is called without a valid Bearer JWT THEN the system SHALL return HTTP 401
2. IF a valid JWT is missing a required scope for the route THEN the system SHALL return HTTP 403
3. The system SHALL resolve the caller's `tenant_id` from the JWT and SHALL NOT allow a client-supplied tenant id to override it on staff RBAC mutations
4. WHEN listing groups or staff THEN the system SHALL return only rows for the caller's `tenant_id`

**Independent Test**: Call group list without token → 401; with token missing `role:manage` on create → 403; two tenants seeded → tenant A never sees tenant B groups.

---

### P2: Seed groups Admin / Reception / Clinician

**User Story**: As an operator, I want default groups seeded per tenant so that the clinic can start without designing RBAC from scratch.

**Why P2**: Speeds go-live; groups remain editable (AD-009).

**Acceptance Criteria**:

1. WHEN the Mega Vet tenant is seeded THEN the system SHALL create groups named Admin, Reception, and Clinician
2. WHERE Admin is seeded the system SHALL attach every catalog permission to Admin
3. WHEN Reception and Clinician are seeded THEN the system SHALL attach the default matrices documented under Day-1 permission catalog (below)

**Independent Test**: Fresh DB seed; three groups exist; Admin has full catalog.

---

### P1: Password forgot / reset (OWASP) ⭐ MVP

**User Story**: As a staff member, I want to reset my password when I forget it so that I can regain access without an admin setting my password.

**Why P1**: User required; OWASP ASVS 6.4.3 / Forgot Password cheat sheet.

**Acceptance Criteria**:

1. WHEN a caller submits forgot-password with `tenant_slug` + email THEN the system SHALL return the same generic success response whether or not the account exists (no enumeration)
2. WHEN the account exists and is active THEN the system SHALL create a single-use, time-limited reset token (stored hashed) and send a reset link via the configured mail provider
3. WHEN a valid unused reset token is presented with a new password meeting policy THEN the system SHALL update the password hash, invalidate the token and outstanding reset tokens for that user, and SHALL NOT auto-login
4. IF the user has MFA enrolled THEN after password reset the system SHALL still require MFA on the next login (reset must not bypass MFA)
5. IF the token is missing, expired, reused, or forged THEN the system SHALL return HTTP 400 without revealing account state beyond invalid token

**Independent Test**: Request reset for known user → token path sets password → login with old password fails; with MFA enrolled, login still challenges MFA.

---

### P1: Staff activation / first access ⭐ MVP

**User Story**: As a new staff member, I want to activate my account and set my own password so that the admin never knows my long-term password.

**Why P1**: User required; OWASP 6.4.1 / 6.4.6; SAQ first-access slimmed.

**Acceptance Criteria**:

1. WHEN an admin creates staff THEN the system SHALL create the user inactive or with `must_set_password=true` and SHALL issue an activation token (hashed, short-lived) delivered by email — admin does not choose the long-term password (optional one-time invite only)
2. WHEN the invitee completes activation with a valid token and new password THEN the system SHALL activate the user, clear the token, and require a normal login afterward
3. IF activation token is invalid/expired THEN the system SHALL return HTTP 400
4. WHEN an admin with `staff:manage` calls activate on a deactivated user THEN the system SHALL set `is_active=true` without setting a password known to the admin (re-invite / reset if needed)

**Independent Test**: Create staff → activation link sets password → user active → login works; admin never sent the final password in cleartext in API responses.

---

### P1: MFA enroll and login challenge (TOTP) ⭐ MVP

**User Story**: As a staff member, I want to enable authenticator-app MFA so that a stolen password alone cannot open the clinic system.

**Why P1**: User required; OWASP MFA cheat sheet; SAQ MFA shape without full SAQ stack.

**Acceptance Criteria**:

1. WHEN an authenticated staff member starts MFA enrollment THEN the system SHALL return a TOTP secret once (or otpauth URI) and persist the secret encrypted-at-rest pending confirmation
2. WHEN the user confirms with a valid TOTP code THEN the system SHALL mark MFA enrolled and return single-use recovery codes (shown once)
3. WHEN a user with MFA enrolled submits valid password on login THEN the system SHALL return a short-lived MFA challenge token (not the full access JWT) until a valid TOTP (or recovery code) is presented
4. WHEN MFA challenge succeeds THEN the system SHALL return the normal access JWT with scopes
5. IF TOTP/recovery fails beyond rate limits THEN the system SHALL reject with 401/429 without issuing an access JWT
6. WHEN an admin with `staff:manage` clears MFA for a user THEN the system SHALL remove enrollment so the user can re-enroll (recovery path)

**Independent Test**: Enroll MFA → login password-only does not yield access JWT → TOTP completes login; admin clear MFA allows password-only until re-enroll.

---

## Edge Cases

- IF login email belongs to another tenant's user THEN the system SHALL treat it as invalid credentials for the login context in use (no cross-tenant login)
- IF the last user with `role:manage` would be stripped of that capability THEN the system SHALL reject the change with HTTP 409
- IF JWT is expired THEN the system SHALL return HTTP 401
- IF group delete is requested while users still reference the group THEN the system SHALL return HTTP 409 (reassign first) OR require force flag — default: 409 without force
- WHEN password does not meet minimum length 8 THEN the system SHALL return HTTP 400
- IF forgot-password is spammed for one email THEN the system SHALL rate-limit (OWASP)
- IF password is reset THEN existing access JWTs remain short-lived (8h) but outstanding reset/activation tokens for that user SHALL be invalidated; MFA enrollment unchanged
- IF MFA challenge token is used as a normal Bearer on protected routes THEN the system SHALL return HTTP 401

---

## Day-1 permission catalog

Seeded names (stable strings). Later features enforce these; staff-rbac owns catalog + checks on its own routes.

| Name | Description |
| --- | --- |
| `permission:read` | List permission catalog |
| `role:manage` | Create/update/delete groups and their permissions |
| `staff:manage` | Create/update staff users and assign group |
| `staff:read` | List/view staff users |
| `tutor:read` / `tutor:manage` | Tutors (owned by tutors-pets feature) |
| `pet:read` / `pet:manage` | Pets |
| `appointment:read` / `appointment:manage` | Agenda |
| `crm:read` / `crm:manage` | CRM |

**Default Reception:** `staff:read`, `tutor:*`, `pet:*`, `appointment:*`, `crm:*`, `permission:read` (no `role:manage`, no `staff:manage`).
**Default Clinician:** `tutor:read`, `pet:read`, `appointment:*`, `crm:read` (no staff/role manage).
**Default Admin:** all.

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| AUTH-01 | P1: Staff login with JWT | Execute | Verified |
| AUTH-02 | P1: Staff login with JWT | Execute | Verified |
| AUTH-03 | P1: Password forgot / reset | Execute | Verified |
| AUTH-04 | P1: Staff activation / first access | Execute | Verified |
| AUTH-05 | P1: MFA enroll and login challenge | Execute | Verified |
| RBAC-01 | P1: Permission catalog and custom groups | Execute | Verified |
| RBAC-02 | P1: Permission catalog and custom groups | Execute | Verified |
| RBAC-03 | P1: Assign group to staff user | Execute | Verified |
| RBAC-04 | P1: Enforce scopes and tenant on routes | Execute | Verified |
| RBAC-05 | P2: Seed groups | Execute | Verified |
| CO-01 | Parity amendment: company settings | Specify | Pending |
| ME-01 | Parity amendment: my profile | Specify | Pending |

**ID format:** `AUTH-NN` / `RBAC-NN`. `CO-01` and `ME-01` are unapproved parity rows. The approval line at the top does not cover them.

**Status values:** Pending → In Design → In Tasks → Implementing → Verified

**Coverage:** 10 approved rows stay as mapped above. CO-01 and ME-01 are unapproved and unmapped.

---

## Sources

- `.specs/STATE.md` — AD-001, AD-008, AD-009
- `docs/megavet-lab/reuniao-donas-pauta.md` — MVP staff + RBAC intent
- SAQ backoffice Role/Policy/UserRole (`saq-git/apps-v3`) — non-binding shape reference; user: "podemos pegar de lá" / "sim" to slim JWT + composable groups

---

## Success Criteria

- [ ] Admin can compose a custom group and a user in that group only receives those scopes in the JWT
- [ ] Protected routes return 401/403 correctly for missing token / missing scope
- [ ] Tenant A cannot read Tenant B staff or groups
- [ ] Forgot-password and activation work without account enumeration; reset does not bypass MFA
- [ ] TOTP MFA enroll + challenge gate access JWT
- [ ] Institutional site remains unreachable for these APIs (separate deploy; no shared login)

---

## Parity amendment

**Status**: unapproved. The approval line at the top of this file does not cover this section, CO-01, or ME-01. Shipped acceptance criteria above stay as approved on 2026-12-06.

Still missing, specified in `access-parity` (unapproved, backlog until agenda and crm-basic are approved):

| Still missing | Where it is specified |
| --- | --- |
| A plan may limit active users with access. The cap is not the number 3 | `access-parity` |
| Job title, mobile, and areas Bath and groom, Clinic, and Pet shop | `access-parity` |
| New profile starts as a copy of an existing profile | `access-parity` |
| External access allowlist of URLs or IPs | `access-parity` |
| Menu-grouped catalog of visible screens and actions | `access-parity` |

Company settings and my profile are specified here because they are not in `access-parity`.

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Company type | The field is stored. Its options are not invented | Options were not listed | n |
| Geolocation | Latitude and longitude | A map control was not described | n |
| Opening hours | Stored as entered and shown on the next open | A weekly grid was not described | n |
| Company required marks | No company field was marked required. A CNPJ, when present, is 14 digits | Do not invent required marks | n |
| My profile | Photo upload and in-session password change. Optional TOTP stays | AD-015. MFA was not visible on the reference profile | n |

**Open questions:** none

### P1: Company settings

**User Story**: As an administrator, I want to store the clinic's company settings so that the observed company form exists.

**Why this is unapproved**: The 2026-12-06 approval does not cover this story.

**Acceptance Criteria**:

1. WHEN an administrator with `staff:manage` saves company settings THEN the system SHALL store type, CNPJ, state registration, municipal registration, CRMV, commercial email, phones, website, opening hours, address, and geolocation for the tenant
2. IF a CNPJ is provided and is not 14 digits after separators are stripped THEN the system SHALL reject the save with HTTP 422
3. The system SHALL NOT invent a closed list of company types
4. WHEN geolocation is provided THEN the system SHALL store a latitude and a longitude
5. WHEN company settings are opened again THEN the system SHALL show the stored values
6. WHEN the company record is empty THEN the system SHALL show an empty state
7. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
8. IF the caller lacks `staff:manage` THEN the system SHALL return HTTP 403

**Independent Test**: Save a CNPJ of 14 digits and a latitude. Reload shows them. A 13-digit CNPJ returns HTTP 422. Type has no hard-coded enum.

### P1: My profile photo and password

**User Story**: As a staff member, I want to change my photo and my password on my profile so that the observed profile actions exist.

**Why this is unapproved**: The 2026-12-06 approval does not cover this story.

**Acceptance Criteria**:

1. WHEN an authenticated staff member opens my profile THEN the system SHALL show photo and password change
2. WHEN the staff member submits a new password of at least 8 characters THEN the system SHALL update the password
3. IF the new password is shorter than 8 characters THEN the system SHALL reject it with HTTP 400
4. WHEN the staff member uploads a photo THEN the system SHALL store it and show it on the profile
5. The system SHALL keep optional TOTP enrollment
6. The system SHALL NOT remove TOTP because MFA was not visible on the reference account

**Independent Test**: Change the password to 8 characters and sign in with it. Upload a photo and see it. TOTP enrollment is still available.
