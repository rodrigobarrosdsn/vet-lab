# Fiscal Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

The fiscal menu has service invoices, product invoices, and tax profiles. The service-invoice URL landed on the vendor success map. The product-invoice URL returned an empty shell. Tax-profile fields were not shown. The module is present. This spec does not invent NF-e fields.

## Goals

- [ ] The three menu entries open for an authorized staff member
- [ ] No NF-e field is required by this spec
- [ ] The vendor success map is not treated as the invoice form

## Out of Scope

| Feature | Reason |
| --- | --- |
| NF-e, NFS-e, or tax field lists | Not observed. Do not invent them |
| Vendor success map as the invoice screen | Not a product feature (AD-017) |
| Company CNPJ storage | Parity amendment on `staff-rbac` |
| Sales net | Feature `sales-pos` |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | The three fiscal menu entries from the 2026-12-07 inventory | AD-017. Not approved | n |
| Fields | Service invoices, product invoices, and tax profiles have no specified fields. The product-invoice screen may be an empty shell. The service-invoice URL did not show an invoice form | Those are the observations | n |
| Auth | Opening the menu requires the fiscal permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Dimension: validation | N/A for invoice fields because none are specified | Nothing to validate | y |
| Dimension: partial failure | N/A because this spec does not save an invoice | No form was observed | y |
| Dimension: idempotency | N/A because this spec does not issue an invoice | Not observed | y |
| Dimension: concurrency | N/A because this spec does not write a fiscal document | Not observed | y |
| Dimension: data lifecycle | N/A because no fiscal document is stored by this spec | Fields unknown | y |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | No tax-authority call is specified | The screens did not show one | y |
| Dimension: state transition | N/A because no invoice status was observed | Not shown | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Fiscal menu ⭐ MVP

**User Story**: As an administrator, I want service invoices, product invoices, and tax profiles in the menu so that the module is present without a guessed invoice form.

**Why P1**: The menu was observed. The fields were not.

**Acceptance Criteria**:

1. WHEN a staff member with the fiscal permission opens the fiscal menu THEN the system SHALL offer service invoices, product invoices, and tax profiles
2. WHEN the staff member opens product invoices THEN the system SHALL show that screen for the tenant
3. WHEN the staff member opens service invoices THEN the system SHALL show that screen for the tenant and SHALL NOT show the vendor success map as the invoice form
4. WHEN the staff member opens tax profiles THEN the system SHALL show that screen for the tenant
5. The system SHALL NOT require an NF-e field, an NFS-e field, or any other invoice field in this spec
6. WHEN a screen has no fields THEN the system SHALL show an empty state
7. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
8. IF the caller lacks the fiscal permission THEN the system SHALL return HTTP 403

**Independent Test**: The menu has the three entries. Product invoices can render with no fields. No request schema requires an NF-e key. The success map is not the service-invoice form.

---

## Edge Cases

- IF the caller is in another tenant THEN the system SHALL NOT show this tenant's fiscal screen data

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| FISCAL-01 | P1: Fiscal menu | Specify | Pending |

**Coverage:** 1 total, 0 mapped to tasks, 1 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Menu entries for service invoices, product invoices, and tax profiles. Service-invoice URL showed the success map. Product-invoice URL was an empty shell.
- AD-017. Field list not observed.

---

## Success Criteria

- [ ] The three entries are in the menu
- [ ] No NF-e field is specified
- [ ] The vendor success map is not the invoice form
