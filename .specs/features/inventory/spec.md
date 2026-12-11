# Inventory Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Staff need products and services with the observed columns, plus purchases, other stock exits, stock analysis, inventory count, purchase orders, product groups, brands, and recommended products. The grid columns and the search were listed. The other screens were named. A home widget shows stock below minimum, so a product can store a minimum even though that column was not on the grid.

## Goals

- [ ] Staff can find a product or service by name, code, or barcode and see the observed columns
- [ ] Stock quantity changes through purchases, other exits, and inventory count
- [ ] Groups, brands, and recommended products exist without invented columns

## Out of Scope

| Feature | Reason |
| --- | --- |
| Sale net and cash | Feature `sales-pos` |
| Finance payables for the purchase invoice | Feature `finance` |
| The home widget chrome | Feature `intelligence` reads the below-minimum set |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Stock screens from the 2026-12-07 inventory | AD-017. Not approved | n |
| Minimum | A product stores a minimum quantity because the panel shows stock below minimum. The grid does not have to show that column | The widget was observed. The column was not | n |
| Markup | Sale price may be entered. When markup is set and cost is set, sale price equals cost plus cost times markup percent | Markup and sale price were both columns. The formula is the plain reading | n |
| Services | A service uses the same columns. Stock may be empty | The grid was products and services | n |
| Barcode | Search includes barcode. The barcode is optional on the item | Search named it. It was not a grid column | n |
| Purchases | A purchase increases stock by the purchased quantity for that product | The screen was named. Line fields beyond product and quantity were not listed | n |
| Other exits | An exit decreases stock and cannot drive quantity below 0 | Negative stock was not described | n |
| Inventory count | A count sets the stock quantity to the counted number | That is what a count does. Extra count fields were not listed | n |
| Purchase orders | The screen exists. Its fields beyond a product and a quantity are not added | Named only | n |
| Groups and brands | Each has a required name | Named catalogs. Other fields were not listed | n |
| Recommended products | A product may point at other products in the tenant | The screen was named | n |
| Analysis | Stock analysis opens and shows on-hand quantity. Extra analysis columns were not listed and are not added | Named only | n |
| Auth | Reads and writes use the inventory permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Lists | Page and limit, limit at most 100 | Existing list bound | y |
| Dimension: partial failure | A purchase save updates stock in the same transaction as the purchase row | Avoids a purchase without stock | y |
| Dimension: idempotency | Create is not idempotent | No idempotency key was observed | y |
| Dimension: concurrency | Two stock writes serialize so the quantity is not lost | Counts and sales both touch quantity | y |
| Dimension: data lifecycle | Expiry is a date on the item. No auto-scrap was observed | Expiry is a column | y |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | No supplier portal was field-listed | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Products and services ⭐ MVP

**User Story**: As stock staff, I want a grid of products and services with the observed columns so that I can see cost, price, and what is on hand.

**Why P1**: The grid was observed.

**Acceptance Criteria**:

1. WHEN a staff member opens products and services THEN the system SHALL show name, code, expiry, stock, cost, markup, sale price, and stock status for the tenant
2. WHEN the staff member searches by name, code, or barcode THEN the system SHALL return matches in the API
3. WHEN a staff member saves an item with a non-blank name THEN the system SHALL store those columns plus optional barcode and minimum quantity
4. IF the name is blank THEN the system SHALL reject the save with HTTP 422
5. WHEN cost and markup percent are both set and sale price is left empty THEN the system SHALL set sale price to cost plus cost times markup percent
6. WHEN the list is empty THEN the system SHALL show an empty state
7. IF the load fails THEN the system SHALL show an error and a retry
8. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
9. IF the caller lacks the inventory permission on a write THEN the system SHALL return HTTP 403

**Independent Test**: Save a product with cost 10 and markup 50 and see sale price 15. Search by barcode finds it. The grid shows the observed columns.

---

### P1: Stock movements ⭐ MVP

**User Story**: As stock staff, I want purchases, other exits, and a count so that on-hand quantity changes for a reason.

**Why P1**: Those screens were named.

**Acceptance Criteria**:

1. WHEN a staff member records a purchase of a quantity greater than 0 THEN the system SHALL increase that product's stock by that quantity
2. WHEN a staff member records another stock exit of a quantity greater than 0 THEN the system SHALL decrease stock by that quantity
3. IF an exit would make stock negative THEN the system SHALL reject it with HTTP 422 and SHALL leave stock unchanged
4. WHEN a staff member saves an inventory count THEN the system SHALL set stock to the counted number
5. IF the counted number is negative THEN the system SHALL reject it with HTTP 422
6. WHEN a staff member opens stock analysis THEN the system SHALL show on-hand quantity and SHALL NOT require further columns
7. WHEN a staff member saves a purchase order with a product and a quantity greater than 0 THEN the system SHALL store it and SHALL NOT change on-hand stock until a purchase is recorded

**Independent Test**: Purchase 5, exit 2, count 10. Stock is 5, then 3, then 10. An exit of 100 from 3 returns HTTP 422 and stock stays 3.

---

### P1: Groups, brands, and recommendations ⭐ MVP

**User Story**: As an administrator, I want product groups, brands, and recommended products so that the catalog can be organized.

**Why P1**: Those screens were named.

**Acceptance Criteria**:

1. WHEN a staff member saves a product group or a brand with a non-blank name THEN the system SHALL store it
2. IF the name is blank THEN the system SHALL reject the save with HTTP 422
3. WHEN a staff member marks recommended products THEN the system SHALL store links only to products in the same tenant
4. The system SHALL NOT add group, brand, or recommendation fields beyond the name and the product link

**Independent Test**: Save a brand, reject a blank group name, and link two products as recommended.

---

## Edge Cases

- IF expiry is in the past THEN the system SHALL still save the item and SHALL show that expiry
- IF two counts commit together THEN the system SHALL keep a single final quantity, not a sum of the counts
- WHEN stock is below the product minimum THEN the system SHALL include that product in the below-minimum set

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| STOCK-01 | P1: Products and services | Specify | Pending |
| STOCK-02 | P1: Stock movements | Specify | Pending |
| STOCK-03 | P1: Groups, brands, and recommendations | Specify | Pending |

**Coverage:** 3 total, 0 mapped to tasks, 3 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Product grid, search, and the named stock screens. Panel widget for stock below minimum.
- AD-017.

---

## Success Criteria

- [ ] The grid shows the observed columns and search hits name, code, or barcode
- [ ] Purchases, exits, and counts change stock without going negative
- [ ] Minimum exists for the below-minimum set even though it was not a grid column
