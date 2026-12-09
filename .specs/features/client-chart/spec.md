# Client Chart Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

Successor to `tutors-pets`. The approved tutors-pets criteria stay in that spec. This spec is not a re-approval of the shipped name-and-phone slice.

## Problem Statement

Reception needs one client chart: a person or a company, contacts, address, consents, and animals, plus the clinical search and the animal panes observed on 2026-12-07. The shipped tutors-pets feature stores a name, a phone, and a pet with species dog, cat, or other. That shipped behavior stays approved only in `tutors-pets`.

## Goals

- [ ] Staff can complete the five-step client wizard for a natural person or a legal entity
- [ ] Staff can search and filter clients and animals with the observed fields
- [ ] Staff can open an animal chart with timeline, vaccines, history, agenda, and sales, and export the client list

## Out of Scope

| Feature | Reason |
| --- | --- |
| Lifecycle math and origin catalog rules | Feature `crm-basic`. This chart filters by their results |
| Visit-type scheduling | Feature `agenda`. The agenda pane opens that feature |
| Clinical entry bodies other than navigation | Feature `clinical-record` |
| Species and breed catalog administration | Feature `clinical-catalogs` |
| Sale documents | Feature `sales-pos`. The sales pane opens that feature |
| Hospitalization admission | Feature `hospitalization` |
| Document file body | Feature `documents` |
| Tutor portal | Feature `portal` |
| Byte-for-byte copy of the reference export file | AD-017. Staff can export. The layout is ours |
| Co-ownership of one animal by several clients | Not observed. One primary client per animal stays |
| Vendor screens and a separate beta animal list | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Client and animal chart from the 2026-12-07 inventory | AD-017. Not approved | n |
| Wizard order | Five steps: identity, contacts, address, consents, animals. Only step 5 was numbered in the inventory | The narrative listed the blocks in that order | n |
| Step save | One submit at the end. The client and attached animals commit together or not at all | A partial client with a failed animal was not described | n |
| Natural person required | Full name and nationality. Nationality defaults to Brazilian. Sex, CPF, RG, birth date, origin, and profession are present and optional | Empty submit named full name. Nationality was marked required | y |
| Person sex options | The field exists. Its options were not listed and are not invented | Only the animal sex list was observed | n |
| Legal entity required | Name and state-registration type. Nationality, CNPJ, tax regime, and municipal registration are present. Tax regime options are Normal and Simples Nacional. State-registration type options are ICMS taxpayer, not an ICMS taxpayer, and exempt | The inventory marks state-registration type required and lists those options | y |
| Contacts | A client may have zero contacts. Each contact that is added requires type, value, and the WhatsApp flag. Notes and preferred are optional | Empty submit did not name a contact. The contact row marks type, value, and WhatsApp required | n |
| Contact types | Mobile, email, home phone, work phone, other | Those types were listed | y |
| Preferred contact | More than one contact may be preferred | A single-preferred rule was not stated | n |
| Address | CEP lookup fills street, neighborhood, city, and state on success. Number, complement, and reference stay manual. A failed lookup does not block save | Lookup was observed. It must fail open | y |
| CPF and CNPJ | When present, CPF is 11 digits and CNPJ is 14 digits after stripping separators. Check digits are not validated | Length was not on screen. Check-digit rules were not observed | n |
| CEP | When present, CEP is 8 digits | Brazilian CEP length | n |
| Client code | The system assigns a code unique in the tenant and shows it. Staff do not type it | The list has a code. Who types it was not stated | n |
| Animal required on attach | Name and species are required to attach an animal. Species comes from the catalog | A nameless animal cannot be charted. Species is not dog, cat, or other | n |
| Animal sex | Male, female, or undetermined | Those three were listed | y |
| Sterilization | The form offers a castrated value. The rest of the enum was not on the empty form and is not invented | Inventory warning | n |
| Alive and dead | The status filter includes alive and dead. Other status values were not listed and are not invented | The filter offered alive and dead | n |
| Age bands | The age-band filter exists. Cut points were not shown and are not fixed here | Do not guess the bands | n |
| Chart number | Editable on the animal. Created-at is system-set and read-only | Both were on the form. Created-at is a system fact | n |
| Pedigree | Yes or no, plus a number. The number is optional when yes | The pair was observed. The number was not marked required | n |
| Archive | Active and archived are flags on the client and on the animal. Archive and restore do not hard-delete | The filter and the permission names archive and restore were observed | y |
| Search | Client search matches name, code, mobile, email, or CPF. Clinical search applies the listed filters together | Those fields were named | y |
| Export | PDF and CSV of the current filtered client list. Column layout is not required to match the reference file | AD-017 | y |
| Panes | Timeline, vaccines, history, agenda, and sales are navigation. Entry rules live in the owning feature | The panes were observed | y |
| Auth | Chart reads and writes use catalog permissions for this module. No JWT is HTTP 401. Missing permission is HTTP 403. Other tenant is HTTP 404 | AD-014. The string list is `access-parity` | y |
| Lists | Page and limit, limit at most 100 | Existing list bound | y |
| Dimension: concurrency | Last write wins | No version token was observed | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: observability | Reuse application logs | No new metric was observed | y |
| Dimension: external dependency | CEP lookup failure leaves the address editable | The only outside call named | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Five-step client wizard ⭐ MVP

**User Story**: As reception, I want to register a person or a company, then attach animals, so that the chart matches the observed wizard.

**Why P1**: The client form is the cadastro the shipped slice does not cover.

**Acceptance Criteria**:

1. WHEN a staff member opens a new client THEN the system SHALL offer a natural person path and a legal entity path across five steps, and the last step SHALL attach animals
2. WHEN a natural person is saved with a full name and a nationality THEN the system SHALL persist the client in the JWT tenant and default nationality to Brazilian when the staff member does not change it
3. IF a natural person is submitted with a blank full name THEN the system SHALL reject the save with HTTP 422 and SHALL identify full name as required
4. IF a natural person is submitted with a blank nationality THEN the system SHALL reject the save with HTTP 422
5. WHEN a natural person is saved THEN the system SHALL store sex, CPF, RG, birth date, origin, and profession when they are provided
6. The system SHALL NOT invent a fixed option list for the person's sex
7. WHEN a legal entity is saved with a name and a state-registration type of ICMS taxpayer, not an ICMS taxpayer, or exempt THEN the system SHALL persist it
8. IF the legal entity name or state-registration type is missing THEN the system SHALL reject the save with HTTP 422
9. WHEN a legal entity tax regime is set THEN the system SHALL accept only Normal or Simples Nacional
10. WHEN a contact is included THEN the system SHALL require a type in mobile, email, home phone, work phone, or other, a value, and a WhatsApp flag
11. IF a contact is missing type, value, or the WhatsApp flag THEN the system SHALL reject the save with HTTP 422
12. WHEN an address CEP lookup succeeds THEN the system SHALL fill street, neighborhood, city, and state
13. IF the CEP lookup fails THEN the system SHALL leave street, number, complement, neighborhood, city, state, and reference editable and SHALL NOT reject the save for the lookup failure alone
14. WHEN consents are saved THEN the system SHALL store email, SMS, SMS campaign, and WhatsApp as separate flags
15. WHEN step 5 attaches an animal with a name and a species from the species catalog THEN the system SHALL store that animal under this client
16. IF the wizard submit fails any required field THEN the system SHALL persist neither the client nor the animals
17. The system SHALL assign a client code unique in the tenant
18. IF the caller lacks the chart write permission THEN the system SHALL return HTTP 403

**Independent Test**: Submit an empty natural person and get a full-name failure with no row. Submit a person plus one canine and see both. Submit a legal entity without the state-registration type and get HTTP 422.

---

### P1: Client list and clinical search ⭐ MVP

**User Story**: As reception, I want to find a client or an animal by the observed columns and filters so that the front desk does not depend on a short name-and-phone search.

**Why P1**: Two search surfaces were observed.

**Acceptance Criteria**:

1. WHEN a staff member opens the client list THEN the system SHALL show name, code, and animals for clients in the tenant
2. WHEN the staff member searches by name, code, mobile, email, or CPF THEN the system SHALL return matches in the API, case-insensitive
3. WHEN the staff member filters clients or animals by active or archived THEN the system SHALL return only that flag
4. WHEN the staff member filters by lifecycle, origin, species, or breed THEN the system SHALL return only rows that match
5. WHEN a staff member searches the clinical chart THEN the system SHALL filter by origin, species, alive or dead, sex, sterilization, age band, microchip, tags, pathology, breed, lifecycle, CPF, phone, email, CEP, neighborhood, and address
6. The system SHALL offer an age-band filter and SHALL NOT hard-code the cut points
7. WHEN the filtered client list is exported THEN the system SHALL produce a PDF and a CSV of that result set
8. The system SHALL NOT require the export bytes to match a reference file
9. WHEN the list is empty THEN the system SHALL show an empty state
10. IF the load fails THEN the system SHALL show an error and a retry
11. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401

**Independent Test**: Create two clients. Search by CPF returns one. Export respects the active filter. Age band has a control and no hard-coded cut points in the spec test.

---

### P1: Animal form and chart panes ⭐ MVP

**User Story**: As a clinician, I want an animal chart with identity fields and the observed panes so that the ficha is one place.

**Why P1**: The animal form and panes are the chart the three-value species enum does not cover.

**Acceptance Criteria**:

1. WHEN a staff member saves an animal THEN the system SHALL store name, sex, sterilization, birth date, species, breed, coat, status, pedigree, pedigree number, microchip, tags, photo, extras, and chart number
2. IF the animal name is blank or the species is not in the species catalog THEN the system SHALL reject the save with HTTP 422
3. WHEN sex is set THEN the system SHALL accept only male, female, or undetermined
4. WHEN sterilization is offered on an empty form THEN the system SHALL include a castrated value and SHALL NOT add further sterilization values
5. WHEN breed is chosen THEN the system SHALL offer breeds for the selected species only
6. WHEN pedigree is no THEN the system SHALL allow an empty pedigree number
7. The system SHALL set created-at and SHALL NOT accept a client-supplied created-at
8. WHEN a staff member opens the animal THEN the system SHALL offer panes for timeline, vaccines, history, agenda, and sales
9. WHEN a staff member starts a timeline action THEN the system SHALL offer visit, weight, pathology, document, exam, photos, vaccine, prescription, notes, video, and hospitalization
10. The system SHALL keep exactly one primary client on each animal
11. WHEN a staff member archives a client or an animal THEN the system SHALL hide it from the active list and SHALL allow restore
12. The system SHALL NOT offer a hard delete of a client or an animal

**Independent Test**: Save a feline with an undetermined sex and a castrated value. Breed choices follow species. Archive hides the row. Restore shows it. The panes are present.

---

## Edge Cases

- IF CPF is present and is not 11 digits THEN the system SHALL reject the save with HTTP 422
- IF CNPJ is present and is not 14 digits THEN the system SHALL reject the save with HTTP 422
- IF two staff save the same client THEN the system SHALL keep the last write
- IF limit is above 100 THEN the system SHALL reject or clamp it to 100
- IF the animal id is in another tenant THEN the system SHALL return HTTP 404

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| CHART-01 | P1: Five-step client wizard | Specify | Pending |
| CHART-02 | P1: Client list and clinical search | Specify | Pending |
| CHART-03 | P1: Animal form and chart panes | Specify | Pending |

**Coverage:** 3 total, 0 mapped to tasks, 3 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Client wizard, animal form, clinical filters, panes, timeline action names, and client-list export.
- AD-017. Person sex options, sterilization beyond castrated, and age-band cut points were not visible.

---

## Success Criteria

- [ ] A natural person requires full name and nationality, and a legal entity requires name and state-registration type
- [ ] Species is a catalog value, not dog, cat, or other
- [ ] Staff can export the filtered client list to PDF and to CSV
- [ ] Shipped tutors-pets criteria remain the approved baseline until this spec is approved
