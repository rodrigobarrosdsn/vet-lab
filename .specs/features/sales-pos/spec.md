# Sales and POS Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Staff need the observed sale form and the surrounding sales screens: my sales, cash movements, sales query, packages sold, receipts, price list, client ranking, client balance, receipt methods, quote template, statement template, and sales settings. The sale form fields were listed. Several surrounding screens were named without a field list. This spec stores the listed sale fields and the named operations, and it does not invent columns that were not shown.

## Goals

- [ ] Staff can save a sale or quote line with quantity, price, discount, and net
- [ ] Cash movements support the observed operations
- [ ] The named sales screens open, and unlisted fields stay unlisted

## Out of Scope

| Feature | Reason |
| --- | --- |
| Product stock quantities | Feature `inventory`. This feature reads sale price and writes the sale |
| Finance entries, payables, income statement | Feature `finance` |
| Commission math | Feature `commissions`. No rate was observed |
| Portal debts toggle | Feature `portal` |
| Per-message price | Not a sales rule |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Sales screens from the 2026-12-07 inventory | AD-017. Not approved | n |
| Discount | One discount type applies, percent or amount. Net equals quantity times price, then minus the percent or the amount. Percent uses the percent field. Amount uses the amount field | Both fields were listed with a type | n |
| Sale type | The form stores a sale type. The option list was not shown and is not invented. Quote validity is a date stored when provided | Type and quote validity were on the form | n |
| Delivery | The form stores delivery or home visit. Other modes were not listed | The label was delivery/home visit | n |
| Cash session | Sangria, suprimento, transfer, expense, and refund require an open session. Close ends it. Reopen opens it again. Review records that a movement was reviewed | Those operation names were listed | n |
| Money amounts | Movement amount is required and greater than 0 | A zero sangria was not a movement | n |
| Packages | A sold package can be marked active. The appointment form reads that flag. The expiry rule was not observed and is not invented | Agenda shows active packages | n |
| Price list | One tenant price list shows the current sale price of products and services | A separate column set was not shown | n |
| Ranking | The ranking screen lists clients. The measure used to rank them was not shown and is not fixed | Do not guess revenue versus visits | n |
| Client balance | The screen shows the client's open amount from sales minus receipts | Balance was named. The formula is the plain reading of balance | n |
| Receipt methods | A method has a required name | The catalog was named. Other fields were not | n |
| Templates | Quote template and statement template each store a body the staff can replace. The reference layout is not copied | Templates were named. Their fields were not | n |
| My sales | Lists sales whose professional is the signed-in staff member | The screen is my sales | n |
| Sales query filters | Date is a filter because the sale has a date. Other filters were not enumerated and are not added | Date and time were on the form | n |
| Settings | Sales settings is a screen. Its fields were not listed and are not added | Named only | n |
| Auth | Reads and writes use the sales permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014. Finer sale-item actions are `access-parity` | y |
| Dimension: partial failure | A sale save is one transaction across its lines | A line without a header was not described | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: concurrency | Last write wins | No version token was observed | y |
| Dimension: data lifecycle | A refund is a cash movement. It does not silently delete the sale | Refund was a cash operation | n |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | No card acquirer was field-listed here | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Sale form ⭐ MVP

**User Story**: As reception, I want to record a sale or a quote with products or services, discounts, and a net so that the counter matches the observed form.

**Why P1**: The sale fields were listed.

**Acceptance Criteria**:

1. WHEN a staff member with the sales permission saves a sale THEN the system SHALL store date, time, type, quote validity, sale type, and delivery or home visit, plus each line's product or service, quantity, price, discount type, discount percent, discount amount, net, and tags
2. WHEN the discount type is percent THEN the system SHALL set net to quantity times price minus that percent of quantity times price
3. WHEN the discount type is amount THEN the system SHALL set net to quantity times price minus the discount amount
4. IF quantity is missing or less than or equal to 0, or price is missing or less than 0 THEN the system SHALL reject the save with HTTP 422
5. IF both a percent and an amount would be applied together THEN the system SHALL reject the save with HTTP 422
6. IF net would be negative THEN the system SHALL reject the save with HTTP 422
7. The system SHALL NOT invent a closed list of sale types
8. WHEN quote validity is provided THEN the system SHALL store that date
9. WHEN the sale list is empty THEN the system SHALL show an empty state
10. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
11. IF the caller lacks the sales permission THEN the system SHALL return HTTP 403

**Independent Test**: Quantity 2, price 10, percent 10 stores net 18. Quantity 2, price 10, amount 3 stores net 17. Sending both percent and amount returns HTTP 422.

---

### P1: Cash movements ⭐ MVP

**User Story**: As reception, I want to open, move, close, review, and reopen the cash session so that sangria and suprimento are recorded.

**Why P1**: Those operations were named.

**Acceptance Criteria**:

1. WHEN a staff member opens the cash session THEN the system SHALL record an open movement
2. WHILE the session is open THEN the system SHALL accept sangria, suprimento, transfer, expense, and refund, each with an amount greater than 0
3. IF one of those movements is saved with no open session THEN the system SHALL reject it with HTTP 422
4. WHEN a staff member closes the session THEN the system SHALL mark it closed
5. WHEN a staff member reopens a closed session THEN the system SHALL mark it open
6. WHEN a staff member reviews a movement THEN the system SHALL record the review on that movement
7. The system SHALL keep the operation names sangria and suprimento

**Independent Test**: Open, record a suprimento of 20, close, and reject a sangria until reopen. Review marks the suprimento.

---

### P1: Named sales screens ⭐ MVP

**User Story**: As a manager, I want the observed sales screens so that quotes, receipts, and rankings have a place.

**Why P1**: The menu entries were observed. Most field lists were not.

**Acceptance Criteria**:

1. WHEN the signed-in staff member opens my sales THEN the system SHALL list sales attributed to that staff member
2. WHEN a staff member opens the sales query THEN the system SHALL list tenant sales and SHALL filter by date
3. WHEN a package is sold THEN the system SHALL be able to mark it active for the client
4. WHEN a staff member opens packages sold THEN the system SHALL list sold packages
5. WHEN a staff member records a receipt THEN the system SHALL store it against the client using a receipt method
6. WHEN a staff member saves a receipt method with a non-blank name THEN the system SHALL store it
7. IF the receipt method name is blank THEN the system SHALL reject the save with HTTP 422
8. WHEN a staff member opens the price list THEN the system SHALL show the current sale price of products and services
9. WHEN a staff member opens client ranking THEN the system SHALL list clients, and this spec SHALL NOT fix the ranking measure
10. WHEN a staff member opens a client balance THEN the system SHALL show sales minus receipts for that client
11. WHEN a staff member saves the quote template or the statement template THEN the system SHALL store the body and use it the next time that document is produced
12. WHEN a staff member opens sales settings THEN the system SHALL show that screen and SHALL NOT require fields this spec does not list

**Independent Test**: My sales hides another professional's sale. A receipt reduces the client balance. Ranking returns rows without asserting a revenue formula. Settings opens without a required mystery field.

---

## Edge Cases

- IF the product or service does not exist in the tenant THEN the system SHALL reject the sale line with HTTP 422
- IF the cash session is already open THEN a second open SHALL be rejected with HTTP 409
- IF two staff close the same session THEN the system SHALL keep one closed session

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| POS-01 | P1: Sale form | Specify | Pending |
| POS-02 | P1: Cash movements | Specify | Pending |
| POS-03 | P1: Named sales screens | Specify | Pending |

**Coverage:** 3 total, 0 mapped to tasks, 3 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Sale fields and the named sales screens and cash operations.
- AD-017. Sale-type options, ranking measure, template fields, and sales-settings fields were not listed.

---

## Success Criteria

- [ ] Net follows one discount type
- [ ] Cash operations match the observed names and require an open session when they move money
- [ ] Ranking and settings do not gain invented columns
