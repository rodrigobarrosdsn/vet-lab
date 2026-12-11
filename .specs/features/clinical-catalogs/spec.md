# Clinical Catalogs Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Species and breed on the animal form are catalogs. The account listed poultry, cattle, canine, rabbit, equine, exotic, feline, other, primate, and rodent. Pathology is both a chart filter and a timeline action, so it needs a named catalog too. The shipped pet species enum is dog, cat, or other. That enum stays in the approved tutors-pets spec until this one is approved.

## Goals

- [ ] Staff can maintain species and the breeds that belong to each species
- [ ] Staff can maintain pathology names used by the chart
- [ ] The product does not freeze the account's species list as a closed enum

## Out of Scope

| Feature | Reason |
| --- | --- |
| Visit types, agenda flow, attendance model | Feature `agenda` |
| Origins | Feature `crm-basic` |
| Coat, tags, and extras as free animal fields | Feature `client-chart`. They were not shown as admin catalogs |
| Vaccine SKUs, exam types, and prescription drugs | No catalog screen for them was rendered |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Species, breed, and pathology catalogs from the 2026-12-07 inventory | AD-017. Not approved | n |
| Species seed | The Mega Vet tenant starts with poultry, cattle, canine, rabbit, equine, exotic, feline, other, primate, and rodent. Staff can add species | That was this account's list, not a product enum | n |
| Breed | A breed belongs to one species. The breed picker is empty until a species is chosen | Breed after species was observed. Breed names were not listed | y |
| Pathology | A pathology has a required name and no other fields | The filter and the timeline action name it. No form was opened | n |
| In use | A species, breed, or pathology that an animal or a record still uses cannot be deleted | Avoids dangling chart values. A delete screen was not detailed | n |
| Auth | Catalog writes require the clinical-catalog permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Dimension: validation | Names are required, unique per tenant for species and pathology, and unique per species for breed | Duplicate labels would make the picker ambiguous | y |
| Dimension: partial failure | One catalog row per save | No wizard was observed | y |
| Dimension: idempotency | A duplicate name returns HTTP 409 | Unique name | y |
| Dimension: concurrency | Last write wins on rename | No version token was observed | y |
| Dimension: data lifecycle | No timer expiry | Not observed | y |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | Local catalogs | y |
| Dimension: state transition | N/A because these rows have no status machine | No status was observed | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Species and breed ⭐ MVP

**User Story**: As an administrator, I want species and breeds as catalogs so that the animal form is not a three-value enum.

**Why P1**: The inventory says species and breed are catalogs.

**Acceptance Criteria**:

1. WHEN the Mega Vet tenant is seeded THEN the system SHALL include species named poultry, cattle, canine, rabbit, equine, exotic, feline, other, primate, and rodent
2. WHEN a staff member with the catalog permission adds a species with a non-blank name THEN the system SHALL store it
3. IF the species name is blank or already exists in the tenant, ignoring case THEN the system SHALL reject the save
4. WHEN a staff member adds a breed THEN the system SHALL require a species and a non-blank breed name
5. WHEN the animal form asks for a breed THEN the system SHALL list only breeds of the selected species
6. The system SHALL NOT limit species to dog, cat, and other
7. IF a species or breed is still referenced THEN the system SHALL reject deletion with HTTP 409
8. WHEN the catalog list is empty THEN the system SHALL show an empty state
9. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
10. IF the caller lacks the catalog permission on a write THEN the system SHALL return HTTP 403

**Independent Test**: Seed includes feline. Add a breed under feline and confirm the canine picker does not show it. Delete a referenced species and get HTTP 409.

---

### P1: Pathology names ⭐ MVP

**User Story**: As a clinician, I want pathology names I can reuse on the chart filter and the timeline so that spelling stays stable.

**Why P1**: Pathology is a filter and a timeline action.

**Acceptance Criteria**:

1. WHEN a staff member with the catalog permission saves a pathology with a non-blank name THEN the system SHALL store that name for the tenant
2. IF the name is blank or already exists in the tenant, ignoring case THEN the system SHALL reject the save
3. The system SHALL NOT add pathology fields beyond the name
4. IF a pathology is still referenced by a chart filter value or a timeline entry THEN the system SHALL reject deletion with HTTP 409

**Independent Test**: Save a pathology, use it on an animal timeline entry, and confirm delete is rejected.

---

## Edge Cases

- IF two staff rename catalogs at once THEN the system SHALL keep the last write
- WHEN a species has no breeds THEN the system SHALL still allow the animal to be saved with an empty breed

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| CAT-01 | P1: Species and breed | Specify | Pending |
| CAT-02 | P1: Pathology names | Specify | Pending |

**Coverage:** 2 total, 0 mapped to tasks, 2 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Species list on the account, breed after species, pathology as a filter and a timeline action.
- AD-017.

---

## Success Criteria

- [ ] Mega Vet starts with the ten observed species and can add another
- [ ] Breeds follow the chosen species
- [ ] Pathology is a name catalog with no invented extra fields
