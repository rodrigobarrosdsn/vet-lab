# Access Parity Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

Successor notes for `access-profiles`. The approved seed names and the approved empty-group criteria stay in that spec. This spec does not rewrite them and is not approved. It conflicts with the AD-016 clauses that refuse the reference permission catalog, start a profile empty, and grow the catalog only when a screen already exists. Those clauses are superseded in part by AD-017. The approved paragraphs in access-profiles remain until this spec is approved.

## Problem Statement

The observed account limits how many users can have access, assigns a job title and areas, copies an existing profile when creating one, allows external access by URL or IP, and checks a large permission catalog grouped by menu. The approved access-profiles spec seeds five job names, lets a new group start with zero permissions, and adds a permission only when a screen exists. That approved text stays. This spec is the unapproved parity target.

## Goals

- [ ] A plan can limit active users with access, without a hardcoded cap of 3
- [ ] A new profile starts as a copy of an existing profile
- [ ] The catalog covers the visible screens and the observed action groups, grouped by menu

## Out of Scope

| Feature | Reason |
| --- | --- |
| Rewriting the approved seed names Administrador, Recepcionista, Veterinário, Esteticista, and Gestor | Those paragraphs stay in `access-profiles` until this spec is approved |
| Deleting the approved empty-group criteria | They stay approved in `access-profiles`. This spec does not apply until it is approved |
| Pasting about 258 checkbox labels | The count was observed. The strings are not copied |
| Removing optional TOTP | AD-015. MFA was not visible on the reference account and stays |
| Company settings and my-profile photo | Parity amendment on `staff-rbac` |
| ABC classification thresholds | The permission group was named. The A, B, and C rule was not observed |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Users, profiles, areas, allowlist, and the catalog shape from the 2026-12-07 inventory | AD-017. Not approved | n |
| Seat cap | The plan stores an optional maximum of active users with access. Empty means no cap. The number 3 is not a product constant | The account had reached its plan limit. The number is not Mega Vet's cap | y |
| Who counts | An inactive user does not count toward the cap | The limit is users with access | n |
| Areas | A user has one or more of Bath and groom, Clinic, and Pet shop | The user form listed those areas | y |
| Job title | Stored as text. Not required by this spec | The field was present. It was not marked required | n |
| Mobile | Stored on the user. Not required by this spec | The user form listed mobile. Email and name already exist | n |
| New profile | Create requires an existing profile to copy. The new profile starts with that profile's permissions. Name is required and unique in the tenant | The observed create path copies one. This conflicts with the approved empty start | y |
| Allowlist empty | No entries means external access is not restricted | An empty list must not lock the tenant out. That failure mode was not shown | n |
| Allowlist match | Each entry is an IP or a URL. WHEN the list is non-empty THEN a request must match an IP entry or a URL entry | The screen is an allowlist of URLs or IPs | n |
| Catalog shape | Permissions are the full set of visible screens and actions, grouped by menu. Groups include menus, clinical chart archive and restore, messaging buttons, ABC classification, sales-on-visit price and discount, Excel and PDF reports, agenda edit, agenda delete, agenda message, and cash and sale item actions | About 258 boxes were visible. The strings are not pasted | y |
| Catalog growth | Adding a specified screen adds its actions. The catalog is not limited to the day-1 staff-rbac list | AD-017 supersedes the thin-catalog clause. access-profiles text stays until approval | n |
| One group | A user still has one profile | AD-009 and AD-016, still in force | y |
| role:manage | A tenant still keeps one staff member who holds `role:manage` | AD-016 remainder stays in force | y |
| Auth | Profile and allowlist writes require `role:manage`. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-009 remainder | y |
| Dimension: partial failure | Profile copy is one transaction. A failed copy leaves no half profile | The copy is the create | y |
| Dimension: idempotency | A duplicate profile name returns HTTP 409 | Unique name | y |
| Dimension: concurrency | Two creates at the seat cap allow only one success | The cap must hold | y |
| Dimension: data lifecycle | Removing access or deactivating a user frees a seat | The cap counts users with access | y |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | Allowlist is local data | y |
| Dimension: state transition | N/A for a profile status machine because none was observed | Copy is the create path | y |
| Dimension: layout | No pixel width. The catalog is grouped by menu | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Plan seat limit ⭐ MVP

**User Story**: As an operator, I want the plan to limit how many staff users have access so that the product can enforce a cap without baking in the number 3.

**Why P1**: The account showed that the plan limit had been reached.

**Acceptance Criteria**:

1. The system SHALL store an optional plan limit on the number of active users with access
2. WHEN the limit is empty THEN the system SHALL NOT reject a new user because of a seat cap
3. WHEN the number of active users with access equals the plan limit THEN the system SHALL reject another user who would have access
4. The system SHALL NOT use 3 as Mega Vet's limit
5. WHEN a user is deactivated THEN the system SHALL stop counting that user toward the limit
6. IF two creates would both cross the limit THEN the system SHALL allow only one of them

**Independent Test**: Set the limit to 2, create two active users, and reject a third. Deactivate one and allow another. With no limit, a fourth user is allowed. No constant 3 is required.

---

### P1: User areas, job title, and mobile ⭐ MVP

**User Story**: As an administrator, I want job title, mobile, and areas on the user so that the user form matches the observed fields.

**Why P1**: Those fields were on the user form. Email, name, and profile already exist in staff-rbac.

**Acceptance Criteria**:

1. WHEN an administrator saves a user THEN the system SHALL store job title, mobile, and one or more areas
2. WHEN areas are set THEN the system SHALL accept only Bath and groom, Clinic, and Pet shop
3. IF no area is selected THEN the system SHALL reject the save with HTTP 422
4. The system SHALL NOT require job title or mobile
5. The system SHALL keep exactly one profile on the user

**Independent Test**: Save a user with Clinic and a blank job title. Reject a user with an unknown area name.

---

### P1: Profile copied from an existing one ⭐ MVP

**User Story**: As an administrator, I want a new profile to start as a copy of an existing one so that the create path matches the observed screen.

**Why P1**: This is the conflict with the approved empty-group rule. It stays unapproved here.

**Acceptance Criteria**:

1. WHEN an administrator creates a profile THEN the system SHALL require a name and an existing profile to copy
2. WHEN the copy is saved THEN the system SHALL give the new profile the same permissions as the source profile
3. IF the name is blank THEN the system SHALL reject the save with HTTP 422
4. IF the name already exists in the tenant THEN the system SHALL return HTTP 409
5. IF no source profile is chosen THEN the system SHALL reject the create with HTTP 422
6. The approved access-profiles rule that a new group may start with zero permissions SHALL remain in that spec until this spec is approved
7. IF the caller lacks `role:manage` THEN the system SHALL return HTTP 403

**Independent Test**: Copy a profile that has two permissions and see those two on the new profile. Create with no source and get HTTP 422. access-profiles still documents the empty start as its approved rule.

---

### P1: Allowlist and catalog ⭐ MVP

**User Story**: As an administrator, I want an IP or URL allowlist and a menu-grouped catalog of screens and actions so that external access and permissions match the observed capability.

**Why P1**: The allowlist and the grouped catalog were observed.

**Acceptance Criteria**:

1. WHEN the external-access list has no entries THEN the system SHALL NOT refuse a request because of that list
2. WHEN the list has entries THEN the system SHALL refuse a request that matches no IP entry and no URL entry
3. The system SHALL group permissions by menu
4. The catalog SHALL cover the visible screens in the parity specs and SHALL include actions for archive and restore, messaging buttons, ABC classification, sales-on-visit price and discount, Excel and PDF reports, agenda edit, agenda delete, agenda message, and cash and sale item actions
5. The system SHALL NOT paste a fixed list of 258 checkbox labels and SHALL NOT cap the catalog at 258
6. The system SHALL NOT define A, B, and C thresholds for ABC classification
7. WHEN a staff member opens the catalog THEN the system SHALL show it grouped by menu
8. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401

**Independent Test**: An empty allowlist allows a normal login. One IP entry rejects a different IP. The catalog screen groups permissions by menu and has no requirement that the count equal 258.

---

## Edge Cases

- IF the last staff member who holds `role:manage` would lose it THEN the system SHALL reject the change with HTTP 409
- IF a copied profile is later edited THEN the system SHALL NOT change the source profile
- WHEN the plan limit is lowered below the current count of active users THEN the system SHALL NOT deactivate anyone and SHALL reject further users who would have access

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| ACCESS-01 | P1: Plan seat limit | Specify | Pending |
| ACCESS-02 | P1: User areas, job title, and mobile | Specify | Pending |
| ACCESS-03 | P1: Profile copied from an existing one | Specify | Pending |
| ACCESS-04 | P1: Allowlist and catalog | Specify | Pending |

**Coverage:** 4 total, 0 mapped to tasks, 4 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. User form, plan limit reached, profile copied from an existing one, URL or IP allowlist, and a menu-grouped catalog of about 258 checkboxes.
- AD-016 approved text stays in access-profiles. AD-017 supersedes the conflicting clauses. AD-015 keeps optional TOTP.

---

## Success Criteria

- [ ] A plan limit can block another active user and is not the number 3
- [ ] New profiles start as copies
- [ ] The catalog is the full screen-and-action set, grouped by menu, without a pasted 258-string list
- [ ] Approved access-profiles seed names stay in that spec
