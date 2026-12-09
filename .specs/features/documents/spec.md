# Documents Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

The animal timeline has a document action. The document form was not opened, so this spec stores an uploaded file on that animal and does not invent a template designer. Quote and statement templates belong to sales. The uncommitted document-template editor is not production and is not the source of this spec.

## Goals

- [ ] Staff can attach a file as a document on an animal timeline
- [ ] The document shows on that timeline
- [ ] No template engine is required by this spec

## Out of Scope

| Feature | Reason |
| --- | --- |
| Quote template and statement template | Feature `sales-pos` |
| Client-list PDF and CSV export | Feature `client-chart` |
| The uncommitted document-template editor | Not production. Ignored as a source |
| Excel and PDF report permissions | Feature `access-parity` names the permission group. This spec does not invent those reports |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | The timeline document action from the 2026-12-07 inventory | AD-017. Not approved | n |
| Payload | A document is an uploaded file plus an optional caption. No other fields were observed | The form was not opened | n |
| File required | A document without a file is rejected | An empty document action is not a document | n |
| Auth | Writes use `document:manage`, which already exists. Reads of the timeline use the clinical-record read permission. No JWT is HTTP 401. Missing permission is HTTP 403 | Do not invent a second document permission while access-parity is unapproved | y |
| Dimension: partial failure | A failed upload stores no timeline row | No partial document | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: concurrency | Two uploads create two documents | No single-slot rule was observed | y |
| Dimension: data lifecycle | Documents stay on an archived animal | Purge was not observed | n |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | File storage is the app's own | y |
| Dimension: state transition | N/A because no document status was observed | Not shown | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Timeline document ⭐ MVP

**User Story**: As a clinician, I want to attach a document to an animal so that the timeline action exists.

**Why P1**: The action was observed. Its form was not.

**Acceptance Criteria**:

1. WHEN a staff member with `document:manage` attaches a file on an animal in the tenant THEN the system SHALL store the file and an optional caption on that animal's timeline
2. IF no file is attached THEN the system SHALL reject the save with HTTP 422 and SHALL NOT append a timeline entry
3. WHEN the timeline is opened THEN the system SHALL show the document entry
4. The system SHALL NOT require a template body for this action
5. IF the animal is in another tenant or missing THEN the system SHALL return HTTP 404
6. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
7. IF the caller lacks `document:manage` THEN the system SHALL return HTTP 403
8. WHEN the animal has no documents THEN the document list SHALL show an empty state

**Independent Test**: Upload a file and see it on the timeline. Submit the action with no file and get HTTP 422. A caller without `document:manage` receives HTTP 403.

---

## Edge Cases

- IF the upload is interrupted THEN the system SHALL leave the timeline without a new document row
- WHEN the caption is blank and a file is present THEN the system SHALL still store the document

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| DOC-01 | P1: Timeline document | Specify | Pending |

**Coverage:** 1 total, 0 mapped to tasks, 1 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Timeline action document. The form was not opened.
- AD-017. Uncommitted template-editor files are not production.

---

## Success Criteria

- [ ] A file on the document action appears on the animal timeline
- [ ] No template designer is required
