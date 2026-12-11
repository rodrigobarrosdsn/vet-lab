# Clinical Record Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

The animal timeline can record a visit, a weight, a pathology, an exam, photos, a vaccine, a prescription, notes, and a video. Those entries are the clinical record. The form behind each action was not field-listed, so this spec stores the entry type and the values that the action name itself requires, and it does not invent the rest. Document, hospitalization, agenda, and sales stay in their own features. The timeline only starts them.

## Goals

- [ ] Each observed clinical action appends an entry on that animal
- [ ] Weight stores a number. Photos and video store a file. The other actions store an entry of that type
- [ ] Vaccines show on the vaccines pane and history shows the same entries

## Out of Scope

| Feature | Reason |
| --- | --- |
| Document upload | Feature `documents` |
| Hospitalization admission and execution | Feature `hospitalization`. The timeline action opens it |
| Agenda pane booking | Feature `agenda` |
| Sales pane | Feature `sales-pos` |
| Species catalog | Feature `clinical-catalogs` |
| Deworming form | Not observed. The messaging reminder may mention deworming |
| Vendor screens and a separate beta chart | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Timeline action names from the 2026-12-07 inventory | AD-017. Not approved | n |
| Unlisted fields | Visit, pathology, exam, vaccine, prescription, and notes store the type, the animal, the author, the time, and an optional text. No further fields are required | Those forms were not opened | n |
| Weight | A weight entry requires a number greater than 0, in kilograms | A weight action without a measure is not a weight. The unit was not labeled | n |
| Files | A photo entry requires an image file. A video entry requires a video file. Allowed MIME types are image/* and video/* | The actions are photos and video | n |
| Pathology link | When a pathology entry names a pathology, it uses the pathology catalog. The name may be empty | The catalog exists. The form did not mark it required | n |
| History pane | History lists the clinical entries for that animal, newest first | The pane was named. Sort was not | n |
| Vaccines pane | The vaccines pane lists vaccine entries for that animal | The pane was named | y |
| Auth | Reads and writes use the clinical-record permission. No JWT is HTTP 401. Missing permission is HTTP 403. Other tenant is HTTP 404 | AD-014 | y |
| Dimension: partial failure | One entry per save. A failed file upload stores nothing | No partial chart row | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: concurrency | Last write wins on edit | No version token was observed | y |
| Dimension: data lifecycle | Entries stay on a dead or archived animal | Clinical history was not described as purged | n |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | Files stay in the app's own storage | y |
| Dimension: state transition | N/A because an entry has no observed status machine | Not shown | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Timeline entries ⭐ MVP

**User Story**: As a clinician, I want to add the observed clinical actions on an animal so that the chart accumulates care.

**Why P1**: The timeline actions are the record.

**Acceptance Criteria**:

1. WHEN a staff member with the record permission adds a visit, a pathology, an exam, a vaccine, a prescription, or a note on an animal in the tenant THEN the system SHALL append that entry to the animal timeline with author and time
2. WHEN a staff member adds a weight THEN the system SHALL require a number greater than 0 and SHALL store it in kilograms
3. IF the weight is missing, zero, or negative THEN the system SHALL reject the save with HTTP 422 and SHALL NOT append an entry
4. WHEN a staff member adds a photo THEN the system SHALL require an image file and SHALL show it on the timeline
5. WHEN a staff member adds a video THEN the system SHALL require a video file and SHALL show it on the timeline
6. IF a photo or video is submitted without a file THEN the system SHALL reject the save with HTTP 422
7. WHEN a pathology entry names a pathology THEN the system SHALL require that name to exist in the pathology catalog
8. The system SHALL NOT add fields that were not observed to visit, exam, vaccine, prescription, or notes
9. IF the animal is in another tenant or missing THEN the system SHALL return HTTP 404
10. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
11. IF the caller lacks the record permission THEN the system SHALL return HTTP 403
12. WHEN the timeline is empty THEN the system SHALL show an empty state
13. IF the timeline load fails THEN the system SHALL show an error and a retry

**Independent Test**: Add a weight of 4.2 and see it on the timeline. Reject a weight of 0. Add a vaccine and see it on the vaccines pane. Submit a photo with no file and get HTTP 422.

---

### P1: History and handoff actions ⭐ MVP

**User Story**: As a clinician, I want history in one pane and a way to start a document, a hospitalization, the agenda, or a sale from the chart.

**Why P1**: Those panes and actions were on the chart.

**Acceptance Criteria**:

1. WHEN a staff member opens history THEN the system SHALL list that animal's clinical entries, newest first
2. WHEN a staff member opens vaccines THEN the system SHALL list that animal's vaccine entries
3. WHEN a staff member chooses document, hospitalization, agenda, or sales from the chart THEN the system SHALL open that feature for this animal
4. The system SHALL NOT store a clinical-record body for document, hospitalization, agenda, or sales inside this feature

**Independent Test**: Two entries list newest first on history. Choosing hospitalization leaves this feature's tables unchanged and opens hospitalization.

---

## Edge Cases

- IF the file is not an image on the photo action THEN the system SHALL reject it with HTTP 422
- IF two staff append entries THEN the system SHALL keep both entries
- WHEN the animal is archived THEN the system SHALL still return its history to a caller with read permission

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| RECORD-01 | P1: Timeline entries | Specify | Pending |
| RECORD-02 | P1: History and handoff actions | Specify | Pending |

**Coverage:** 2 total, 0 mapped to tasks, 2 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Timeline actions and the vaccines and history panes.
- AD-017. Per-action forms were not opened.

---

## Success Criteria

- [ ] Weight, photo, and video reject an empty payload
- [ ] Vaccine entries show on the vaccines pane
- [ ] No unobserved clinical field is required
