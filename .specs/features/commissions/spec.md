# Commissions Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

The commissions module shows open commissions and statements. No rate, base, or column list was observed. This spec makes those two screens real and does not invent a percentage.

## Goals

- [ ] Staff can open a list of open commissions
- [ ] Staff can open commission statements
- [ ] No commission formula is fixed until one is observed

## Out of Scope

| Feature | Reason |
| --- | --- |
| Sale net calculation | Feature `sales-pos` |
| A guessed commission percent | Not observed |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Open commissions and statements from the 2026-12-07 inventory | AD-017. Not approved | n |
| Formula | The screens exist. This spec does not define a rate, a base, or a column set | None of those were shown | n |
| Who is paid | A commission row can name a staff member. How the amount is produced is not specified | Statements imply a person. The math was not shown | n |
| Auth | Reads use the commissions permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Dimension: validation | N/A for a rate because no rate is specified | Nothing to bound | y |
| Dimension: partial failure | Opening a screen is a single read | No save wizard was observed | y |
| Dimension: idempotency | N/A because this spec does not define a generate action | Not observed | y |
| Dimension: concurrency | N/A because no write rule is specified | Not observed | y |
| Dimension: data lifecycle | Statements stay after they are opened. No expiry was observed | Not shown | y |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | No payroll vendor was named | y |
| Dimension: state transition | Open commissions are the unsettled set. What marks them settled was not shown and is not invented | The screen is named open | n |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Open commissions and statements ⭐ MVP

**User Story**: As a manager, I want open commissions and statements so that the module the account shows is present.

**Why P1**: Those two screens were observed.

**Acceptance Criteria**:

1. WHEN a staff member with the commissions permission opens open commissions THEN the system SHALL show the unsettled commission rows for the tenant
2. WHEN a staff member opens statements THEN the system SHALL show commission statements for the tenant
3. WHEN either list is empty THEN the system SHALL show an empty state
4. IF the load fails THEN the system SHALL show an error and a retry
5. The system SHALL NOT require a commission percentage
6. The system SHALL NOT add columns that were not observed
7. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
8. IF the caller lacks the commissions permission THEN the system SHALL return HTTP 403

**Independent Test**: An authorized staff member opens both screens and sees an empty state on a tenant with no rows. The API schema has no required percent field.

---

## Edge Cases

- IF the caller belongs to another tenant THEN the system SHALL NOT return this tenant's commission rows

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| COMM-01 | P1: Open commissions and statements | Specify | Pending |

**Coverage:** 1 total, 0 mapped to tasks, 1 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Open commissions and statements. No field list.
- AD-017.

---

## Success Criteria

- [ ] Both screens open for an authorized staff member
- [ ] The spec does not freeze a commission rate
