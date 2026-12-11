# Intelligence Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Staff need the home panel, with Principal and Financeiro, the productivity dashboard, the sales dashboard, and the queries for vaccination, birthdays, and the audit log. The panel widgets were named. The account success map is not a product screen. Widget placement on each tab was not labeled, so this spec assigns clinical widgets to Principal and money widgets to Financeiro as an assumption.

## Goals

- [ ] The home panel shows the observed widgets on two tabs
- [ ] Productivity and sales dashboards open
- [ ] Vaccination, birthday, and audit-log queries open without invented columns

## Out of Scope

| Feature | Reason |
| --- | --- |
| Lifecycle math | Feature `crm-basic` supplies the client lifecycle widget |
| Stock minimum math | Feature `inventory` supplies the below-minimum set |
| Entry totals | Feature `finance` supplies balances, overdue entries, expenses, daily balance, and cash flow |
| Visit and animal counts | Features `agenda` and `client-chart` supply the counts |
| Vendor success map, training, customer area, referral | Not product features (AD-017) |
| A separate beta animals or visits product | The clinical chart is the source |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Panel, dashboards, and queries from the 2026-12-07 inventory | AD-017. Not approved | n |
| Tab split | Principal shows animals and visits per period, last visits, last animals registered, client lifecycle, and stock below minimum. Financeiro shows balances, overdue and recent entries, largest expenses, daily balance, and cash flow | The inventory lists the widgets in one series and names the two tabs. The split follows the tab names | n |
| Period | Animals and visits per period defaults to the current calendar month. The period option list was not shown and is not fixed beyond that default | A period was named. Its choices were not | n |
| Dashboards | Productivity and sales dashboards open. Their chart series were not listed and are not invented | The menu names them. The success map only marks the module present | n |
| Vaccination query | Lists vaccine timeline entries. Columns beyond animal, vaccine time, and client were not shown and are not added | The query was named. clinical-record stores the entry | n |
| Birthdays | One query can show client birth dates and animal birth dates | The query was named birthday, and both birth dates exist on the chart | n |
| Audit log | The screen lists tenant events. Event types and columns were not shown and are not fixed | Named only | n |
| Auth | Reads use the intelligence permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Dimension: validation | A custom period end before its start is HTTP 422 | The only bound the period control needs | y |
| Dimension: partial failure | Each widget loads independently. One failed widget shows its error and the other widgets stay | A single finance failure should not blank the clinical tab | n |
| Dimension: idempotency | N/A because these screens are reads | No create was observed | y |
| Dimension: concurrency | Reads see the latest committed rows | No private snapshot was observed | y |
| Dimension: data lifecycle | Audit events are not given a retention period here | Retention was not shown | n |
| Dimension: observability | These screens are the observability surface. No extra telemetry channel is required | The audit log is the named log | y |
| Dimension: external dependency | None | Figures come from other modules | y |
| Dimension: layout | No pixel width. Widget order inside a tab follows the inventory order | No capture set a size | n |

**Open questions:** none

---

## User Stories

### P1: Home panel ⭐ MVP

**User Story**: As a manager, I want Principal and Financeiro on the home panel so that animals, stock, and money are visible after login.

**Why P1**: The panel tabs and widgets were observed.

**Acceptance Criteria**:

1. WHEN a staff member with the intelligence permission opens the home panel THEN the system SHALL offer Principal and Financeiro
2. WHEN Principal is selected THEN the system SHALL show animals and visits per period, last visits, last animals registered, client lifecycle, and stock below minimum
3. WHEN Financeiro is selected THEN the system SHALL show balances, overdue and recent entries, largest expenses, daily balance, and cash flow
4. WHEN animals and visits per period uses the default THEN the system SHALL use the current calendar month
5. IF a period end is before its start THEN the system SHALL reject that widget request with HTTP 422
6. IF one widget fails THEN the system SHALL show an error on that widget and SHALL still show the others
7. WHEN a widget's source is empty THEN the system SHALL show an empty state on that widget
8. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
9. IF the caller lacks the intelligence permission THEN the system SHALL return HTTP 403

**Independent Test**: Principal contains the five clinical widgets and not the cash-flow widget. Financeiro contains the five money widgets. A broken finance read leaves last visits visible.

---

### P1: Dashboards and queries ⭐ MVP

**User Story**: As a manager, I want productivity, sales, vaccination, birthdays, and the audit log so that those menus exist.

**Why P1**: They were named. Their columns were not.

**Acceptance Criteria**:

1. WHEN a staff member opens the productivity dashboard THEN the system SHALL show that dashboard and SHALL NOT require a chart series this spec does not list
2. WHEN a staff member opens the sales dashboard THEN the system SHALL show that dashboard and SHALL NOT require a chart series this spec does not list
3. WHEN a staff member opens the vaccination query THEN the system SHALL list vaccine entries with animal, time, and client
4. WHEN a staff member opens birthdays THEN the system SHALL list client birth dates and animal birth dates
5. WHEN a staff member opens the audit log THEN the system SHALL list events for the tenant and SHALL NOT require columns this spec does not list
6. The system SHALL NOT include a vendor success map, training, customer area, or referral screen

**Independent Test**: Each named screen opens. Vaccination returns a vaccine entry created on the chart. The navigation has no success-map item.

---

## Edge Cases

- IF the caller is in another tenant THEN the system SHALL NOT show this tenant's widgets or audit events
- WHEN there is no visit in the current month THEN animals and visits per period SHALL show an empty state for that period

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| INTEL-01 | P1: Home panel | Specify | Pending |
| INTEL-02 | P1: Dashboards and queries | Specify | Pending |

**Coverage:** 2 total, 0 mapped to tasks, 2 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Panel tabs and widgets, productivity and sales dashboards, vaccination, birthdays, and audit log.
- AD-017. The success map is not a feature. Dashboard series and audit columns were not listed.

---

## Success Criteria

- [ ] Principal and Financeiro split the observed widgets as assumed
- [ ] Dashboards and queries open without invented series
- [ ] Vendor account screens are absent
