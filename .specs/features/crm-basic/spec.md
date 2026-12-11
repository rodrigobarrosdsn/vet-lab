# CRM Basic Specification

**Approved**: 2026-12-07 - user: "aprovado"

## Problem Statement

The clinic's CRM is the observed client lifecycle, not a manual lead, active, or inactive flag. Origins are an editable catalog, not a fixed list of five values. Staff need to filter clients by those segments and origins. The approved tutors-pets spec still has no CRM fields. This spec does not re-approve that slice.

## Goals

- [ ] Staff can filter clients by the observed lifecycle labels
- [ ] Ranged lifecycle labels follow the time since the last completed visit
- [ ] Staff can add and rename origins, including the names observed on the account

## Out of Scope

| Feature | Reason |
| --- | --- |
| Manual status lead, active, or inactive | Superseded clause of AD-008. The lifecycle is not that field |
| Five-step client wizard, animal form, clinical search | Feature `client-chart` |
| Home panel widget chrome | Feature `intelligence` reads these segments |
| Vendor success map, training, customer area, referral | Not product features (AD-017) |
| A guessed day count for needs attention or abandoned | Those predicates were not displayed |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Lifecycle and origins from the 2026-12-07 inventory | AD-017 | n |
| Last return | The last completed visit date on the client's animals. A client with no completed visit is not in a ranged band | The labels speak about return. No other clock was named | n |
| Month length | Ranges use calendar months and calendar years from the current date | The labels say months and years, not a fixed 30-day step | n |
| Band edges | The older edge is inclusive. The newer edge belongs to the newer band | Stops a client matching two ranged labels | n |
| Archived versus bands | The lifecycle value archived means the client archived flag. Ranged bands include only clients who are not archived | The client list also has an active or archived filter, owned with the flag by `client-chart` | n |
| Active clients, needs attention, abandoned | The filter offers these three labels. They are not a manual lead, active, or inactive field. No day count was shown, so this spec does not define one | The inventory names them and says this is not the old manual status | n |
| Origin seed | The Mega Vet tenant starts with Facebook, storefront, Google, friend referral, vet referral, Instagram, flyer, radio, and magazine. Staff can add more | Those origins were configured on the account. They are not a closed enum | n |
| Origin delete | An origin that a client still uses cannot be deleted. Rename is allowed | Keeps history without a guessed archive screen | n |
| Auth | Reads require `crm:read`. Catalog writes require `crm:manage` | Existing catalog | y |
| Dimension: validation | Origin name is required and unique per tenant, case-insensitive | Blank and duplicate names were not useful catalog rows | y |
| Dimension: partial failure | Origin save and client filter are single requests | No multi-step CRM wizard was observed | y |
| Dimension: idempotency | Adding the same origin name twice returns the existing row's conflict, HTTP 409 | Unique name | y |
| Dimension: concurrency | Last write wins on origin rename | No version token was observed | y |
| Dimension: data lifecycle | Origins are not expired on a timer | No TTL was observed | y |
| Dimension: observability | Reuse application logs | No CRM metric was observed | y |
| Dimension: external dependency | None | Classification uses visits already stored | y |
| Dimension: state transition | Lifecycle is derived. Staff do not type it | AD-017 replaces the manual status | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Lifecycle filter ⭐ MVP

**User Story**: As reception, I want to filter clients by lifecycle so that I can see who returned recently and who has been away.

**Why P1**: This is the observed CRM.

**Acceptance Criteria**:

1. WHEN a staff member with `crm:read` opens the lifecycle filter THEN the system SHALL offer only these labels: active clients, returned less than 1 month, no return 1 to 3 months, 3 to 6 months, 6 months to 1 year, needs attention, 1 to 2 years, 2 to 3 years, abandoned, 3 to 5 years, more than 5 years, and archived
2. WHEN the staff member selects returned less than 1 month THEN the system SHALL return non-archived clients whose last completed visit is after the date one calendar month before today
3. WHEN the staff member selects no return 1 to 3 months THEN the system SHALL return non-archived clients whose last completed visit is on or before one calendar month before today and after three calendar months before today
4. WHEN the staff member selects 3 to 6 months THEN the system SHALL return non-archived clients whose last completed visit is on or before three calendar months before today and after six calendar months before today
5. WHEN the staff member selects 6 months to 1 year THEN the system SHALL return non-archived clients whose last completed visit is on or before six calendar months before today and after one calendar year before today
6. WHEN the staff member selects 1 to 2 years THEN the system SHALL return non-archived clients whose last completed visit is on or before one calendar year before today and after two calendar years before today
7. WHEN the staff member selects 2 to 3 years THEN the system SHALL return non-archived clients whose last completed visit is on or before two calendar years before today and after three calendar years before today
8. WHEN the staff member selects 3 to 5 years THEN the system SHALL return non-archived clients whose last completed visit is on or before three calendar years before today and after five calendar years before today
9. WHEN the staff member selects more than 5 years THEN the system SHALL return non-archived clients whose last completed visit is on or before five calendar years before today
10. WHEN the staff member selects archived THEN the system SHALL return clients marked archived
11. The system SHALL NOT store lifecycle as a manually edited lead, active, or inactive value
12. WHEN a client has no completed visit THEN the system SHALL NOT place that client in a ranged band
13. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
14. IF the caller lacks `crm:read` THEN the system SHALL return HTTP 403
15. The system SHALL apply the filter in the API, not only in the browser

**Independent Test**: With a fixed today, a client whose last visit was 10 days ago appears only in returned less than 1 month. A client whose last visit was six years ago appears only in more than 5 years. A client with no visit appears in neither.

---

### P1: Labels without a shown formula ⭐ MVP

**User Story**: As reception, I want the lifecycle control to include active clients, needs attention, and abandoned so that the filter matches the observed list.

**Why P1**: Those labels were on the control. Their day counts were not.

**Acceptance Criteria**:

1. WHEN a staff member opens the lifecycle filter THEN the system SHALL include active clients, needs attention, and abandoned
2. The system SHALL NOT implement those three labels as a manual status the staff member types
3. The system SHALL NOT classify active clients, needs attention, or abandoned by a day count

**Independent Test**: The filter payload lists the three labels. No API field accepts lead, active, or inactive as a stored CRM status.

---

### P1: Origin catalog ⭐ MVP

**User Story**: As an administrator, I want to maintain how clients found the clinic so that the origin list can change.

**Why P1**: Origins were an editable catalog on the account.

**Acceptance Criteria**:

1. WHEN the Mega Vet tenant is seeded THEN the system SHALL include origins named Facebook, storefront, Google, friend referral, vet referral, Instagram, flyer, radio, and magazine
2. WHEN a staff member with `crm:manage` adds an origin with a non-blank name THEN the system SHALL store it for that tenant and offer it on the client origin field and the origin filter
3. IF the origin name is blank THEN the system SHALL reject the save with HTTP 422
4. IF the name already exists in the tenant, ignoring case THEN the system SHALL return HTTP 409
5. WHEN a staff member with `crm:manage` renames an origin THEN the system SHALL show the new name on clients who already use it
6. IF a staff member deletes an origin that a client still uses THEN the system SHALL reject the delete with HTTP 409
7. The system SHALL NOT limit origins to the AD-008 list referral, Instagram, Google, referrer, and other
8. IF the caller lacks `crm:manage` on a write THEN the system SHALL return HTTP 403

**Independent Test**: Seed shows the nine names. Add magazine is a conflict on Mega Vet. Add a tenth name, rename it, and see the new name on a client that used it.

---

## Edge Cases

- IF the last visit is exactly one calendar month before today THEN the system SHALL place the client in no return 1 to 3 months, not in returned less than 1 month
- IF the client is archived and the last visit was yesterday THEN the system SHALL return that client for archived and SHALL NOT return that client for returned less than 1 month
- WHEN the origin filter is combined with a lifecycle label THEN the system SHALL return only clients that match both

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| CRM-01 | P1: Lifecycle filter | T6, T8 | Mapped |
| CRM-02 | P1: Labels without a shown formula | T6, T8 | Mapped |
| CRM-03 | P1: Origin catalog | T5, T9 | Mapped |

**Coverage:** 3 total, 3 mapped to tasks, 0 unmapped.

---

## Sources

- Observation inventory 2026-12-07. Lifecycle labels and the origin names configured on the account.
- AD-017. AD-008's coarse statuses and fixed origins are superseded in part.

---

## Success Criteria

- [ ] Ranged labels follow the last completed visit and do not overlap
- [ ] Staff cannot save a manual lead, active, or inactive CRM status
- [ ] Mega Vet can keep the observed origins and add another one
