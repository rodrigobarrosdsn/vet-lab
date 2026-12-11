# NPS Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

NPS has settings, responses, and a panel. The settings page did not render. Response fields and the score scale were not shown. This spec opens the three screens and does not invent the settings form or the scale.

## Goals

- [ ] Staff can open NPS settings, responses, and the panel
- [ ] Settings fields stay unspecified
- [ ] The panel lists stored responses without a guessed scale

## Out of Scope

| Feature | Reason |
| --- | --- |
| A 0 to 10 scale or any other scale | Not observed |
| Settings fields | The settings page did not render |
| Messaging delivery of a survey | No survey automation was in the nine |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | NPS settings, responses, and panel from the 2026-12-07 inventory | AD-017. Not approved | n |
| Settings | The settings screen exists. Its fields were not rendered and are not added | The page did not render | n |
| Responses | A response can be stored and listed. The score scale and the comment fields were not shown and are not fixed | Do not invent the scale | n |
| Panel | The panel lists the tenant's responses. Aggregation rules were not shown and are not fixed | The panel was named | n |
| Auth | Reads and writes use the NPS permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Dimension: validation | N/A for a score bound because the scale was not observed | Nothing to bound | y |
| Dimension: partial failure | N/A for settings save because no settings field is specified | Page did not render | y |
| Dimension: idempotency | N/A because no submit action was observed | Not shown | y |
| Dimension: concurrency | Last write wins if a later spec adds settings | No token was observed | y |
| Dimension: data lifecycle | Responses are kept. No expiry was observed | Not shown | y |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None specified | No survey vendor was field-listed | y |
| Dimension: state transition | N/A because no response status was observed | Not shown | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: NPS screens ⭐ MVP

**User Story**: As a manager, I want NPS settings, responses, and a panel so that the module is present without a guessed survey.

**Why P1**: The three screens were named. Settings did not render.

**Acceptance Criteria**:

1. WHEN a staff member with the NPS permission opens NPS THEN the system SHALL offer settings, responses, and the panel
2. WHEN the staff member opens settings THEN the system SHALL show the settings screen and SHALL NOT require a field this spec does not list
3. WHEN the staff member opens responses THEN the system SHALL list stored responses for the tenant
4. WHEN the staff member opens the panel THEN the system SHALL show those responses
5. The system SHALL NOT require a score scale in this spec
6. WHEN there are no responses THEN the system SHALL show an empty state
7. IF the load fails THEN the system SHALL show an error and a retry
8. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
9. IF the caller lacks the NPS permission THEN the system SHALL return HTTP 403

**Independent Test**: Settings opens and the API does not require a scale. Responses and the panel show an empty state when none exist.

---

## Edge Cases

- IF the caller is in another tenant THEN the system SHALL NOT list this tenant's responses

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| NPS-01 | P1: NPS screens | Specify | Pending |

**Coverage:** 1 total, 0 mapped to tasks, 1 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. NPS settings, responses, and panel. Settings did not render.
- AD-017.

---

## Success Criteria

- [ ] The three screens open
- [ ] No score scale and no settings field list are invented
