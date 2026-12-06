# Staff RBAC Specification

**Approved**: 2026-12-06 - user: "os 5 aprovados da sepc"

## Problem Statement

Clinic staff need to sign in to `vet-lab` and only reach what their job allows. Hard-coded roles (admin / reception / clinician) are too rigid: Mega Vet (and later tenants) must compose named groups from a fixed permission catalog, the same shape used in SAQ backoffice (Role ↔ Policy ↔ User), without MFA, permission bitmaps, or encrypted JWT claims on day-1.

## Goals

- [ ] A staff member can authenticate with email+password and receive a JWT scoped to one tenant
- [ ] An authorized admin can create/edit groups by attaching catalog permissions and assign exactly one group per user
- [ ] Every authenticated API call enforces tenant isolation and required scopes (401 / 403)

## Out of Scope

| Feature | Reason |
| --- | --- |
| Institutional site auth | Public marketing only (AD-006) |
| SSO / OAuth / social login | Day-1 is email+password (AD-008) |
| MFA / temporary MFA JWT | SAQ complexity deferred |
| Permission bitmap / encrypted `eux` claims | Slim JWT for day-1 (AD-009) |
| Inventing new permission strings in the UI | Catalog is code/migration seeded, like SAQ |
| Multiple groups per user | One group per user (AD-009) |
| Tutor/pet/agenda/CRM UI and business rules | Separate features; only their permission names live in the catalog here |
| Password reset email flow polish | May be minimal; full branded reset can follow |
| Refresh-token rotation / session list | Access JWT only on day-1 (assumption) |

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

**Open questions:** none - all resolved or logged above.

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

## Edge Cases

- IF login email belongs to another tenant's user THEN the system SHALL treat it as invalid credentials for the login context in use (no cross-tenant login)
- IF the last user with `role:manage` would be stripped of that capability THEN the system SHALL reject the change with HTTP 409
- IF JWT is expired THEN the system SHALL return HTTP 401
- IF group delete is requested while users still reference the group THEN the system SHALL return HTTP 409 (reassign first) OR require force flag — default: 409 without force
- WHEN password does not meet minimum length 8 THEN the system SHALL return HTTP 400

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
| AUTH-01 | P1: Staff login with JWT | Design | Pending |
| AUTH-02 | P1: Staff login with JWT | Design | Pending |
| RBAC-01 | P1: Permission catalog and custom groups | Design | Pending |
| RBAC-02 | P1: Permission catalog and custom groups | Design | Pending |
| RBAC-03 | P1: Assign group to staff user | Design | Pending |
| RBAC-04 | P1: Enforce scopes and tenant on routes | Design | Pending |
| RBAC-05 | P2: Seed groups | Design | Pending |

**ID format:** `AUTH-NN` / `RBAC-NN`

**Status values:** Pending → In Design → In Tasks → Implementing → Verified

**Coverage:** 7 total, 0 mapped to tasks, 7 unmapped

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
- [ ] Institutional site remains unreachable for these APIs (separate deploy; no shared login)
