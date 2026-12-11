# Access profiles Specification

**Approved**: 2026-12-07 - user: "aprovado"

## Problem Statement

The clinic already has editable groups, but the seeded names are Admin, Reception, and Clinician. The job names the clinic uses are Administrador, Recepcionista, Veterinário, Esteticista, and Gestor. A new group also cannot be saved until at least one permission is checked, so an empty job cannot exist. This feature renames the three seeds, keeps their current permissions, and adds the two empty jobs.

## Goals

- [ ] A fresh Mega Vet tenant has the five job-name groups, with the three existing permission sets preserved under the new names
- [ ] An existing tenant is renamed in place, and current staff stay in the same group
- [ ] An administrator can create a group with a name and no permission checked

## Out of Scope

| Feature | Reason |
| --- | --- |
| About 90 unused permission names | User: catalog grows only when a screen exists |
| Fixed profiles that cannot be created or renamed | User: groups stay editable |
| A permission matrix for Esteticista and Gestor | User: a new profile is born with no permissions |
| Gestor administering staff or groups | User: only `role:manage`, as Admin does today |
| External access, plan user counters, company settings | No screen for them yet |
| Tutors and pets as one client chart | Next differing feature |
| Renaming permission strings (`role:manage` and the rest) | JWTs and route checks already use those strings |
| Copying another product's profile wording or permission list | Names of the five jobs only |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Seed names | Administrador, Recepcionista, Veterinário, Esteticista, Gestor, all editable | User 2026-12-07, seeds_editable | y — AD-016 |
| Permission sets | Administrador keeps every catalog permission. Recepcionista keeps the Reception set. Veterinário keeps the Clinician set. Esteticista and Gestor start empty | User 2026-12-07, keep_and_empty | y — AD-016 |
| Catalog | No new permission name in this feature. `document:manage` stays, and only Administrador has it among the seeds | User 2026-12-07, existing_screens. Admin already holds the whole catalog | y — AD-016 |
| Who administers | Only a group that has `role:manage` can create or edit groups and staff | User 2026-12-07, group_admin_only | y — AD-016 |
| Existing rows | Rename Admin, Reception, and Clinician in place. Staff keep the same `group_id`. Insert Esteticista and Gestor only when missing | Keeps the live Mega Vet admin in the renamed Administrador group | y — agent default, user delegated the mapping by keeping current powers |
| Name clash | If the tenant already has the target name, leave the English group and do not insert a duplicate | Avoids a unique-name conflict on a tenant that was already renamed | y — agent default |
| Empty group | Create and update accept `permission_ids: []`. The last active `role:manage` still cannot be removed | The empty seeds and "a new profile is born with no permissions" require an empty list, which the API rejects today | y — AD-016 |
| Lockout and membership | A group with staff still returns 409 on delete. Removing the last active `role:manage` still returns 409 | Already shipped in staff-rbac; this feature does not loosen it | y — AD-009 |

**Open questions:** none — all resolved or logged above.

---

## User Stories

### P1: Job-name seeds ⭐ MVP

**User Story**: As the clinic administrator, I want the starting profiles to use our job names so that reception and the veterinarian keep the access they already have.

**Why P1**: The names are the difference the user asked to close first.

**Acceptance Criteria**:

1. WHEN the Mega Vet tenant is seeded on an empty database THEN the system SHALL create exactly these groups for that tenant: Administrador, Recepcionista, Veterinário, Esteticista, and Gestor
2. WHEN Administrador is seeded THEN the system SHALL attach every permission in the catalog, including `document:manage`, `role:manage`, and `staff:manage`
3. WHEN Recepcionista is seeded THEN the system SHALL attach only `staff:read`, `permission:read`, `tutor:read`, `tutor:manage`, `pet:read`, `pet:manage`, `appointment:read`, `appointment:manage`, `crm:read`, and `crm:manage`
4. WHEN Veterinário is seeded THEN the system SHALL attach only `tutor:read`, `pet:read`, `appointment:read`, `appointment:manage`, and `crm:read`
5. WHEN Esteticista and Gestor are seeded THEN the system SHALL attach no permission to either group
6. WHEN an existing tenant still has groups named Admin, Reception, and Clinician THEN the system SHALL rename those rows to Administrador, Recepcionista, and Veterinário, keep each row's permission links, and keep each staff member's `group_id`
7. The system SHALL NOT add a permission name that no current screen checks

**Independent Test**: Fresh seed returns the five names and the three matrices above. A database that already has Admin, Reception, and Clinician shows the Portuguese names, the same permission rows, and the same staff memberships, plus Esteticista and Gestor with empty permission lists.

---

### P1: A new profile starts empty ⭐ MVP

**User Story**: As an administrator, I want to create a job and decide its permissions afterwards so that an unused job does not grant access by default.

**Why P1**: Esteticista, Gestor, and any later job are defined as empty until someone checks a permission.

**Acceptance Criteria**:

1. WHEN a caller with `role:manage` creates a group with a name and `permission_ids` empty THEN the system SHALL return HTTP 201 and store the group with no permissions
2. WHEN a caller with `role:manage` replaces a group's permissions with an empty list, and another active staff member still has `role:manage` THEN the system SHALL store that group with no permissions
3. IF a create or update uses a permission id that is not in the catalog THEN the system SHALL return HTTP 400
4. IF the name already exists in the tenant THEN the system SHALL return HTTP 409
5. IF the change would leave the tenant with no active staff member whose group has `role:manage` THEN the system SHALL return HTTP 409 and leave the group unchanged
6. IF the caller does not have `role:manage` THEN the system SHALL return HTTP 403 on create and on update
7. WHEN an administrator saves the new-group form with a name and no permission checked THEN the system SHALL show that group in `/groups` with no permissions

**Independent Test**: `POST /v1/groups` with `permission_ids: []` returns 201 and an empty `permissions` array. The groups screen saves the same case and lists the group.

---

## Edge Cases

- IF the tenant already has a group named Administrador WHEN the rename runs THEN the system SHALL leave the group named Admin in place and SHALL NOT insert a second Administrador. The same rule applies to Recepcionista and Veterinário.
- IF Esteticista or Gestor already exists in the tenant THEN the system SHALL NOT insert a second row and SHALL NOT clear the permissions that row already has.
- WHEN the bootstrap administrator signs in after the rename THEN the system SHALL issue a JWT whose scopes are the Administrador set, including `role:manage` and `document:manage`.

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| PROF-01 | P1: Job-name seeds | Specify | Pending |
| PROF-02 | P1: Job-name seeds | Specify | Pending |
| PROF-03 | P1: Job-name seeds | Specify | Pending |
| PROF-04 | P1: Job-name seeds | Specify | Pending |
| PROF-05 | P1: Job-name seeds | Specify | Pending |
| PROF-06 | P1: Job-name seeds | Specify | Pending |
| PROF-07 | P1: Job-name seeds | Specify | Pending |
| PROF-08 | P1: A new profile starts empty | Specify | Pending |
| PROF-09 | P1: A new profile starts empty | Specify | Pending |
| PROF-10 | P1: A new profile starts empty | Specify | Pending |
| PROF-11 | P1: A new profile starts empty | Specify | Pending |
| PROF-12 | P1: A new profile starts empty | Specify | Pending |
| PROF-13 | P1: A new profile starts empty | Specify | Pending |
| PROF-14 | P1: A new profile starts empty | Specify | Pending |

**Coverage:** 14 total, 0 mapped to tasks, 14 unmapped. Tasks come after approval.

---

## Success Criteria

- [ ] Mega Vet lists Administrador, Recepcionista, Veterinário, Esteticista, and Gestor
- [ ] Recepcionista and Veterinário still pass the access checks they pass today
- [ ] Esteticista and a newly created group grant nothing until an administrator checks a permission

---

## Parity amendment

**Status**: unapproved. The approval line at the top of this file does not cover this section. The approved seed names and the approved empty-group criteria above stay. This section does not rewrite them. Tasks in `tasks.md` stay unapproved.

This conflicts with AD-016's clauses that refuse the reference permission catalog, start a new profile empty, and grow the catalog only when a screen exists. AD-017 supersedes those clauses. The paragraphs above remain the approved record.

The SimplesVet behavior still missing:

| Still missing | Where it is specified |
| --- | --- |
| A plan may limit active users with access. The cap is not the number 3 | `access-parity` (unapproved, backlog) |
| Areas Bath and groom, Clinic, and Pet shop, plus job title and mobile | `access-parity` |
| External access allowlist of URLs or IPs | `access-parity` |
| A new profile starts as a copy of an existing profile | `access-parity`. This conflicts with the approved empty start above |
| A menu-grouped catalog of visible screens and actions, including archive and restore, messaging buttons, ABC classification, sales-on-visit price and discount, Excel and PDF reports, agenda edit, delete, and message, and cash and sale item actions | `access-parity`. The about-258 labels are not pasted |

Approved and unchanged above: seed names Administrador, Recepcionista, Veterinário, Esteticista, and Gestor. Administrador, Recepcionista, and Veterinário keep their current permission sets. Esteticista, Gestor, and a new group may have zero permissions. The catalog in this feature gains a permission only when a screen exists.
