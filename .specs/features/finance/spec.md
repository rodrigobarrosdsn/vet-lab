# Finance Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Staff need financial entries and the observed finance screens: card reconciliation, payables, income statement, cash flow, accounts and cards, categories, suppliers, and payment methods. The entry form fields were listed. The other screens were named. No field was marked required in the inventory, so this spec requires an amount, a due date, and a nature because an entry without them is not a dated money row, and it stores every other listed field.

## Goals

- [ ] Staff can save an entry with the observed fields
- [ ] Categories, suppliers, payment methods, and accounts are catalogs the entry can use
- [ ] Payables, card reconciliation, income statement, and cash flow open without invented columns

## Out of Scope

| Feature | Reason |
| --- | --- |
| Cash-session sangria and suprimento | Feature `sales-pos` |
| Commission statements | Feature `commissions` |
| Home Financeiro tab chrome | Feature `intelligence` reads these figures |
| Fiscal invoices | Feature `fiscal` |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Finance screens from the 2026-12-07 inventory | AD-017. Not approved | n |
| Required entry fields | Amount, due date, and nature are required. Category, description, supplier, payment method, discount, penalty, interest, installments, and competence rule are stored | No required mark was quoted. A money entry needs an amount, a date, and a nature | n |
| Nature options | Nature is stored as text. The option list was not shown and is not invented | Do not guess income versus expense labels | n |
| Installments | The entry stores the installment count and the competence rule. This spec does not generate child rows | The split algorithm was not observed | n |
| Catalogs | Category, supplier, payment method, and account or card each require a name | The screens exist so the entry can point at them | n |
| Card reconciliation | The screen exists. Its match rules were not listed and are not invented | Named only | n |
| Payables | The screen lists entries whose due date is on or before today and whose amount is still open | Payables was named. Open is amount not fully settled | n |
| Income statement | The screen totals entries in a selected date range by category. The reference layout is not copied | Named only | n |
| Cash flow | The screen lists entry amounts by due date in a selected range | Named on the finance menu and on the panel | n |
| Auth | Reads and writes use the finance permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Lists | Page and limit, limit at most 100 | Existing list bound | y |
| Dimension: partial failure | Entry save is one transaction | No partial entry was described | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: concurrency | Last write wins | No version token was observed | y |
| Dimension: data lifecycle | Entries are not auto-deleted. Penalty and interest are stored values, not a daily job | No accrual job was observed | n |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | No bank feed was field-listed | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Financial entry ⭐ MVP

**User Story**: As a manager, I want to record an entry with the observed fields so that due dates and amounts exist.

**Why P1**: The entry form was listed.

**Acceptance Criteria**:

1. WHEN a staff member with the finance permission saves an entry with an amount, a due date, and a nature THEN the system SHALL store category, description, supplier, payment method, nature, due date, amount, discount, penalty, interest, installments, and competence rule
2. IF amount, due date, or nature is missing THEN the system SHALL reject the save with HTTP 422
3. IF amount is negative THEN the system SHALL reject the save with HTTP 422
4. The system SHALL NOT invent a closed list of nature values
5. WHEN installments or a competence rule is provided THEN the system SHALL store them on the entry and SHALL NOT generate child entries in this spec
6. WHEN the entry list is empty THEN the system SHALL show an empty state
7. IF the load fails THEN the system SHALL show an error and a retry
8. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
9. IF the caller lacks the finance permission on a write THEN the system SHALL return HTTP 403

**Independent Test**: Save an entry with amount 10, a due date, and a nature. Omit nature and get HTTP 422. Installments 3 stores the count and does not insert three extra rows.

---

### P1: Catalogs and reports ⭐ MVP

**User Story**: As a manager, I want categories, suppliers, payment methods, accounts, and the named reports so that entries can be classified and read.

**Why P1**: Those screens were on the finance menu.

**Acceptance Criteria**:

1. WHEN a staff member saves a category, a supplier, a payment method, or an account or card with a non-blank name THEN the system SHALL store it for the tenant
2. IF that name is blank THEN the system SHALL reject the save with HTTP 422
3. WHEN a staff member opens payables THEN the system SHALL list entries with a due date on or before today that are still open
4. WHEN a staff member opens the income statement for a date range THEN the system SHALL total entry amounts in that range by category
5. WHEN a staff member opens cash flow for a date range THEN the system SHALL list entry amounts by due date in that range
6. WHEN a staff member opens card reconciliation THEN the system SHALL show that screen and SHALL NOT require a match rule this spec does not list

**Independent Test**: An entry due yesterday appears on payables. An entry due tomorrow does not. Cash flow for a range returns only due dates inside it. Card reconciliation opens without a required acquirer field.

---

## Edge Cases

- IF the category id is in another tenant THEN the system SHALL return HTTP 404
- IF the date range ends before it starts THEN the system SHALL reject the report request with HTTP 422
- WHEN discount is greater than amount THEN the system SHALL reject the entry with HTTP 422

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| FIN-01 | P1: Financial entry | Specify | Pending |
| FIN-02 | P1: Catalogs and reports | Specify | Pending |

**Coverage:** 2 total, 0 mapped to tasks, 2 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Entry fields and the finance menu screens.
- AD-017. Nature options, installment generation, and card-match rules were not shown.

---

## Success Criteria

- [ ] An entry stores every observed field and requires amount, due date, and nature
- [ ] Payables, income statement, and cash flow use those entries
- [ ] Card reconciliation does not gain an invented match rule
