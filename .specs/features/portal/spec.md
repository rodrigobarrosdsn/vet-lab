# Portal Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Tutors need a portal the clinic can turn on per area: weight, vaccines, exams, prescriptions, agenda, sales, and debts. Staff invite by email or SMS. Appearance stores a text color and a background. The portal is not the institutional landing and it is not the staff app. The account success map is not a product screen.

## Goals

- [ ] Each observed toggle hides or shows that area to the invited tutor
- [ ] Staff can invite by email or by SMS
- [ ] Text color and background are stored and applied

## Out of Scope

| Feature | Reason |
| --- | --- |
| Replacing the static landing at megavetpet.com.br | AD-002, AD-005, AD-006, AD-017. Feature `institutional-site` stays |
| Staff login and TOTP | Feature `staff-rbac` and AD-015 |
| A per-message price | Excluded |
| Vendor success map | Not a product feature |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Portal toggles, invite, and appearance from the 2026-12-07 inventory | AD-017. Not approved | n |
| Toggle default | All seven toggles start off | Clinical data stays hidden until the clinic opts in. The observed defaults were not listed | n |
| Invite credential | The invite is a single-use link, not a staff password. The link expires 7 days after it is sent | A tutor password was not observed. Seven days is a stand-in until a duration is observed | n |
| Channel | Email uses the client's email. SMS uses the client's mobile. The send honors that the destination exists. It does not require the marketing consent flags, because the staff member is sending an invite the tutor was asked to receive | Consent flags govern campaigns and automations. An explicit invite is a staff action | n |
| Appearance | Text color and background are stored per tenant and applied on the portal. No other appearance fields were listed | Those two were named | y |
| Debts and sales | The portal reads client balance and sales from `sales-pos` only when those toggles are on | The toggles were named | y |
| Auth | Staff settings use the portal permission. The tutor uses the invite link. No staff JWT on the tutor link is HTTP 401 for staff routes. A missing portal permission is HTTP 403 | AD-014. The tutor is not a staff user | y |
| Dimension: partial failure | A failed invite send does not mark the link as used | The tutor must still be able to receive a new link | y |
| Dimension: idempotency | Sending again issues a new link and invalidates the previous unused link | One live invite per client | n |
| Dimension: concurrency | Two invites for the same client leave one unused link | Same rule | n |
| Dimension: data lifecycle | An expired or used link does not open the portal | 7-day assumption | n |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | IF email or SMS delivery fails THEN the system SHALL NOT mark the invite as delivered | Provider failure | y |
| Dimension: layout | No pixel width. Colors are the observed appearance | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Toggles and appearance ⭐ MVP

**User Story**: As a manager, I want to choose what a tutor sees and set text color and background so that the portal shows only what the clinic allows.

**Why P1**: The toggles and the two appearance fields were observed.

**Acceptance Criteria**:

1. The system SHALL provide toggles for weight, vaccines, exams, prescriptions, agenda, sales, and debts
2. WHEN a toggle is off THEN the portal SHALL NOT show that area to the tutor
3. WHEN a new tenant is created THEN the system SHALL start all seven toggles off
4. WHEN a staff member with the portal permission saves a text color and a background THEN the system SHALL apply them on the portal
5. The system SHALL NOT add appearance fields beyond text color and background
6. The portal host SHALL NOT be the institutional static site
7. IF the caller has no valid staff JWT on a settings route THEN the system SHALL return HTTP 401
8. IF the caller lacks the portal permission THEN the system SHALL return HTTP 403

**Independent Test**: With weight off, an invited tutor does not see weights. Turn weight on and the same tutor sees weights. The landing at megavetpet.com.br still has no portal login.

---

### P1: Invite ⭐ MVP

**User Story**: As reception, I want to invite a client by email or SMS so that the tutor can open the portal.

**Why P1**: Invite by email or SMS was observed.

**Acceptance Criteria**:

1. WHEN a staff member sends an email invite and the client has an email THEN the system SHALL send a single-use link to that email
2. WHEN a staff member sends an SMS invite and the client has a mobile THEN the system SHALL send a single-use link to that mobile
3. IF the chosen channel has no destination on the client THEN the system SHALL reject the invite with HTTP 422
4. WHEN the tutor opens an unused link before 7 days THEN the system SHALL show the portal areas whose toggles are on
5. IF the link is expired, already used, or unknown THEN the system SHALL NOT show chart data
6. WHEN a new invite is sent for the same client THEN the system SHALL invalidate the previous unused link
7. The system SHALL NOT require a per-message price
8. IF delivery fails THEN the system SHALL NOT mark the invite as delivered

**Independent Test**: Invite by email, open the link, see only enabled areas, and confirm the same link does not open twice. Invite by SMS with no mobile returns HTTP 422.

---

## Edge Cases

- IF the tutor link is presented to a staff API route THEN the system SHALL return HTTP 401
- WHEN every toggle is off THEN the opened portal SHALL show an empty state and no clinical values

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| PORTAL-01 | P1: Toggles and appearance | Specify | Pending |
| PORTAL-02 | P1: Invite | Specify | Pending |

**Coverage:** 2 total, 0 mapped to tasks, 2 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. Toggles, invite by email or SMS, text color, and background.
- AD-017. The success map is not a feature. Link lifetime was not shown.

---

## Success Criteria

- [ ] Each toggle hides its area
- [ ] Invite works by email or SMS and does not use the staff password
- [ ] The institutional landing stays a separate static site
