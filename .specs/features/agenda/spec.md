# Agenda Specification

**Approved**: 2026-12-07 - user: "aprovado"

## Problem Statement

Staff need a clinic agenda that matches the scheduling behavior observed on 2026-12-07. The shipped app has permission names for appointments and no agenda screens.

## Goals

- [ ] Staff can read the agenda by day, week, and month, and switch upcoming, done, summary, and full
- [ ] Staff can save an appointment only when the observed required fields are present
- [ ] Visit types, agenda settings, and the month shift scale are configurable without inventing screens that were not opened

## Out of Scope

| Feature | Reason |
| --- | --- |
| Hospitalization admission, execution map, boxes | Feature `hospitalization`. A visit type may be named hospitalization |
| Sale lines, cash movements, packages for sale | Feature `sales-pos`. The appointment only displays active packages |
| Clinical timeline entries | Feature `clinical-record` |
| Client wizard and animal identity | Feature `client-chart` |
| Finer agenda edit, delete, and message permissions | Feature `access-parity`, backlog. Until that spec is approved, `appointment:manage` covers writes |
| Vendor success map, training, customer area, referral | Not product features (AD-017) |
| Copying the reference product's schedule layout | No capture file. Outcomes only |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Behavior from the 2026-12-07 agenda inventory, in our words | AD-017 | n |
| Appointment status options | Status is required. Allowed values are the statuses configured on the selected visit type. The option list did not load and is not invented | User: copy them, and do not invent the hidden list | n |
| Duration step | Allowed durations are multiples of 5 minutes from 5 minutes through 12 hours inclusive | The bounds were observed. The step was not. 5 minutes is the stated lower bound | n |
| Recurrence detail | The appointment has a recurrence toggle. Off stores one occurrence. On stores it as recurring. Extra repeat fields were not listed | Only the toggle was observed | n |
| Visit-type option lists | Name is required. Agenda flow, areas, status, and attendance model are stored. Their option lists were not visible and are not invented | Inventory names the fields and marks only name as required | n |
| Observed visit-type names | The catalog can store surgical evaluation, bath and groom, surgery, dermatology, endocrinology, generic, dentistry, ophthalmology, hospitalization, return, and vaccination. They are rows, not a closed enum | Those names were on this account | n |
| Scale detail | Month view and confirm-whole-month are in scope. Fields inside a scale detail were not opened and are not added | The detail screen was not opened | n |
| Overlap | Two appointments may share a professional and a time. No conflict rule was observed | Do not invent a double-book ban | n |
| Active packages | The form shows packages already marked active for the client. Selling packages is `sales-pos` | The form shows them. It does not create them | n |
| Phone and breed | Shown from the selected client and animal. The user does not retype them to save | They appear on the form after selection | n |
| Areas | Visit-type areas use Bath and groom, Clinic, and Pet shop | Same area names as the user form | y |
| Auth | Reads require `appointment:read`. Writes require `appointment:manage`. No JWT is HTTP 401. Wrong tenant is HTTP 404 | Existing catalog (AD-009, AD-014) | y |
| Lists | Agenda lists use the existing page and limit, with limit at most 100 | Same list bound as tutors-pets | y |
| Dimension: partial failure | The appointment save is one transaction | A half-saved visit would strand the calendar | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: concurrency | Last write wins | No version token was observed | y |
| Dimension: data lifecycle | Delete removes the appointment from day, week, and month. The row may remain for a later audit log | Delete was named as an agenda action. Retention detail was not | n |
| Dimension: observability | Reuse application logs. No new metric | No agenda metric was observed | y |
| Dimension: external dependency | None | No outside call was observed | y |
| Dimension: layout | No pixel width. The builder places controls | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Agenda views ⭐ MVP

**User Story**: As a staff member, I want day, week, and month agendas, split into upcoming and done, in summary or full, so that I can see the clinic day.

**Why P1**: These are the observed ways to read the agenda.

**Acceptance Criteria**:

1. WHEN a staff member with `appointment:read` opens the agenda THEN the system SHALL offer day, week, and month views for that tenant
2. WHEN the staff member selects upcoming or done THEN the system SHALL list only appointments in that set
3. WHEN the staff member selects summary or full THEN the system SHALL show that view of the same appointments
4. WHEN the result set is empty THEN the system SHALL show an empty state
5. WHILE the agenda is loading THEN the system SHALL show a loading state
6. IF the agenda request fails THEN the system SHALL show an error and a retry
7. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
8. IF the caller lacks `appointment:read` THEN the system SHALL return HTTP 403

**Independent Test**: Seed one upcoming and one done appointment. Each view switch returns only the matching set. A caller without `appointment:read` receives 403.

---

### P1: Save an appointment ⭐ MVP

**User Story**: As reception, I want to book a client and an animal with a visit type, a professional, and a time so that the day has a real slot.

**Why P1**: The new-appointment form is the write path.

**Acceptance Criteria**:

1. WHEN a staff member with `appointment:manage` saves an appointment with visit type, duration, date, professional, start, status, client, and animal THEN the system SHALL persist it for the JWT tenant and return HTTP 201
2. IF visit type, date, professional, start, status, client, or animal is missing THEN the system SHALL reject the save with HTTP 422 and SHALL NOT persist an appointment
3. IF the duration is under 5 minutes, over 12 hours, or not a multiple of 5 minutes THEN the system SHALL reject the save with HTTP 422
4. WHEN a status is saved THEN the system SHALL accept it only when that status is configured on the selected visit type
5. IF the selected visit type has no status configured THEN the system SHALL reject the save and SHALL NOT substitute a built-in status list
6. WHEN recurrence is off THEN the system SHALL store one occurrence
7. WHEN recurrence is on THEN the system SHALL store the appointment as recurring
8. WHEN the client is chosen by name or by chart number THEN the system SHALL resolve one client in the tenant
9. IF the name or chart number matches no client, or more than one client THEN the system SHALL reject the save with HTTP 422
10. WHEN the client is resolved THEN the system SHALL show that client's phone, the selected animal's breed, and the client's active packages
11. IF the animal is not linked to the resolved client in the tenant THEN the system SHALL reject the save with HTTP 422
12. IF the professional is not a staff user in the tenant THEN the system SHALL reject the save with HTTP 422
13. IF the caller lacks `appointment:manage` THEN the system SHALL return HTTP 403
14. The system SHALL apply these rules in the API, not only in the browser

**Independent Test**: Save with a 30-minute slot and a visit-type status returns 201. Omit the professional, or send 10 minutes, and the API returns 422 with no row.

---

### P1: Visit-type catalog ⭐ MVP

**User Story**: As an administrator, I want visit types with a name, agenda flow, areas, statuses, and an attendance model so that the appointment form follows the clinic's configured types.

**Why P1**: Appointment type and status come from this catalog.

**Acceptance Criteria**:

1. WHEN a staff member with `appointment:manage` saves a visit type with a non-blank name THEN the system SHALL store the name, agenda flow, areas, statuses, and attendance model
2. IF the name is blank THEN the system SHALL reject the save with HTTP 422
3. WHEN the catalog is saved THEN the system SHALL allow the observed names surgical evaluation, bath and groom, surgery, dermatology, endocrinology, generic, dentistry, ophthalmology, hospitalization, return, and vaccination as ordinary rows
4. The system SHALL NOT treat those names as a closed enum
5. WHEN a visit type's areas are set THEN the system SHALL accept only Bath and groom, Clinic, and Pet shop
6. The system SHALL NOT ship a fixed list of agenda-flow values or attendance-model values

**Independent Test**: Create a visit type named return with one status. An appointment of that type can use that status and cannot use a status that was never configured.

---

### P1: Agenda settings and shift scale ⭐ MVP

**User Story**: As an administrator, I want agenda settings and a month shift scale so that working hours and the month confirmation exist.

**Why P1**: Both screens were observed.

**Acceptance Criteria**:

1. WHEN a staff member with `appointment:manage` saves agenda settings THEN the system SHALL require a description and SHALL store the recurring block, the interval, the days with start and end, and the users
2. IF the description is blank THEN the system SHALL reject the save with HTTP 422
3. IF a day has an end before its start THEN the system SHALL reject the save with HTTP 422
4. WHEN a staff member with `appointment:read` opens the shift scale THEN the system SHALL show a month view
5. WHEN a staff member with `appointment:manage` confirms the whole month THEN the system SHALL record that confirmation for the shown month
6. The system SHALL NOT add fields for a scale detail screen

**Independent Test**: Save settings without a description and get 422. Confirm a month and reload the month view. The confirmation is stored.

---

### P1: Change and delete ⭐ MVP

**User Story**: As reception, I want to change or remove an appointment so that the day stays accurate.

**Why P1**: Agenda edit and delete were named as actions.

**Acceptance Criteria**:

1. WHEN a staff member with `appointment:manage` updates an appointment in the tenant THEN the system SHALL persist the same required-field rules as create
2. WHEN a staff member with `appointment:manage` deletes an appointment THEN the system SHALL remove it from day, week, and month views
3. IF the appointment is in another tenant or missing THEN the system SHALL return HTTP 404

**Independent Test**: Update the start time, see it in the day view, delete it, and see it gone from that view.

---

## Edge Cases

- IF two staff save the same appointment THEN the system SHALL keep the last write
- IF limit is above 100 THEN the system SHALL reject or clamp it to 100
- WHEN the client has no active package THEN the system SHALL still save the appointment and SHALL show an empty package list

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| AGENDA-01 | P1: Agenda views | T7, T12 | Mapped |
| AGENDA-02 | P1: Save an appointment | T6, T13 | Mapped |
| AGENDA-03 | P1: Visit-type catalog | T5, T15 | Mapped |
| AGENDA-04 | P1: Agenda settings and shift scale | T9, T10, T16, T17 | Mapped |
| AGENDA-05 | P1: Change and delete | T8, T14 | Mapped |

**Coverage:** 5 total, 5 mapped to tasks, 0 unmapped.

---

## Sources

- Observation inventory 2026-12-07, logged-in reference account, no client values. Agenda day, week, month, upcoming, done, summary, full, the new-appointment fields, the visit-type fields, agenda settings, and the month scale with confirm-whole-month.
- AD-017. Status options and the scale detail were not visible.

---

## Success Criteria

- [ ] A receptionist can book a 30-minute return for a client and an animal and see it on the day view
- [ ] A missing professional or a duration outside 5 minutes through 12 hours does not save
- [ ] Status values come only from the visit type
- [ ] The month scale can be confirmed without a detail form that was never opened
