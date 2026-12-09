# Hospitalization Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Hospitalization is present on the observed account. Staff can admit a patient, see inpatients, an execution map, history, clinical parameters, prescription templates, and boxes. A marketing modal about adding the module was also in the page. The admission form rendered, so the module is in the product. Clinical-parameter fields, prescription-template fields, and box fields beyond the list were not opened.

## Goals

- [ ] Staff can admit an animal with the observed admission fields
- [ ] Staff can record an execution line with procedure, scheduled, performed, time, and summary
- [ ] Inpatients, history, clinical parameters, prescription templates, and boxes are reachable screens without invented fields

## Out of Scope

| Feature | Reason |
| --- | --- |
| The visit type named hospitalization | Feature `agenda` |
| General timeline entries | Feature `clinical-record` |
| Vendor success map and the marketing modal as a feature | The modal does not define fields. AD-017 |
| Guessed box, parameter, or template columns | Those details were not opened |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Hospitalization screens from the 2026-12-07 inventory | AD-017. Not approved | n |
| Module present | The module is on, including when a marketing modal is in the page | The admission form rendered | y |
| Required admission | Admission date is required. Situation, risk, expected discharge, complaint, diagnosis, prognosis, allergies and tags, accessories, and notes are stored and not marked required here | A dateless admission cannot be placed. No required marks were quoted | n |
| Risk and prognosis | Free text. Option lists were not shown and are not invented | Not listed | n |
| Execution | Procedure and time are required. Scheduled, performed, and summary are stored | A line without a procedure or a time is not an execution | n |
| Boxes | Staff can list and name a box. Other box fields were not opened and are not added | Boxes were named. The detail was not | n |
| Clinical parameters | The screen exists. Its fields were not listed and are not added | Not opened | n |
| Prescription templates | The screen exists. Its fields were not listed and are not added | Not opened | n |
| Auth | Reads and writes use the hospitalization permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Dimension: partial failure | Admission save is one transaction | No partial admission was described | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: concurrency | Last write wins | No version token was observed | y |
| Dimension: data lifecycle | Discharge is not a separate invented status. History keeps the admission | A discharge workflow was not field-listed. Expected discharge is a date | n |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | No outside call was named | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Admission ⭐ MVP

**User Story**: As a clinician, I want to admit an animal with the observed admission fields so that the hospital list is real.

**Why P1**: The admission form rendered.

**Acceptance Criteria**:

1. WHEN a staff member with the hospitalization permission admits an animal with an admission date THEN the system SHALL store situation, admission date, risk, expected discharge, complaint, diagnosis, prognosis, allergies and tags, accessories, and notes for that animal in the tenant
2. IF the admission date is missing THEN the system SHALL reject the save with HTTP 422
3. The system SHALL NOT invent option lists for risk or prognosis
4. WHEN the inpatient list is opened THEN the system SHALL show admissions that have not been removed from the current list
5. WHEN history is opened THEN the system SHALL show past admissions for the tenant
6. WHEN the list is empty THEN the system SHALL show an empty state
7. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
8. IF the caller lacks the permission THEN the system SHALL return HTTP 403
9. The system SHALL keep the module available when a marketing modal is also present

**Independent Test**: Admit with a date and see the row on inpatients. Omit the date and get HTTP 422. Risk has no hard-coded enum in the API schema beyond text.

---

### P1: Execution map ⭐ MVP

**User Story**: As a clinician, I want an execution line for a procedure so that scheduled and performed work is visible.

**Why P1**: The execution columns were observed.

**Acceptance Criteria**:

1. WHEN a staff member saves an execution with a procedure and a time THEN the system SHALL store procedure, scheduled, performed, time, and summary on that admission
2. IF procedure or time is missing THEN the system SHALL reject the save with HTTP 422
3. WHEN the execution map is opened THEN the system SHALL list those lines for the tenant's current admissions

**Independent Test**: Save a line with a procedure and a time. Omit the procedure and get HTTP 422.

---

### P1: Parameters, templates, and boxes ⭐ MVP

**User Story**: As a clinician, I want to open clinical parameters, prescription templates, and boxes without fields that were never shown.

**Why P1**: The screens were named. Their interiors were not listed.

**Acceptance Criteria**:

1. WHEN a staff member opens clinical parameters THEN the system SHALL show that screen and SHALL NOT require fields this spec does not list
2. WHEN a staff member opens prescription templates THEN the system SHALL show that screen and SHALL NOT require fields this spec does not list
3. WHEN a staff member saves a box with a non-blank name THEN the system SHALL store the name
4. IF the box name is blank THEN the system SHALL reject the save with HTTP 422
5. The system SHALL NOT add box fields beyond the name

**Independent Test**: Open parameters and templates on an authorized session. Save a named box. The API rejects an empty name and accepts a name alone.

---

## Edge Cases

- IF the animal is in another tenant THEN the system SHALL return HTTP 404
- IF expected discharge is before the admission date THEN the system SHALL reject the save with HTTP 422

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| HOSP-01 | P1: Admission | Specify | Pending |
| HOSP-02 | P1: Execution map | Specify | Pending |
| HOSP-03 | P1: Parameters, templates, and boxes | Specify | Pending |

**Coverage:** 3 total, 0 mapped to tasks, 3 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Inpatients, execution map, history, clinical parameters, prescription templates, boxes, and the admission and execution fields.
- AD-017. Parameter fields, template fields, and box detail were not opened.

---

## Success Criteria

- [ ] Admission stores every observed field and requires a date
- [ ] Execution requires procedure and time
- [ ] Boxes are names only
