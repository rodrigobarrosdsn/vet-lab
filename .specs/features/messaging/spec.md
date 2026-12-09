# Messaging Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

## Problem Statement

Staff need message history, credits and consumption, automatic messages, an SMS campaign, and invalid emails. Nine automations were listed, and all were inactive on the account. The client chart stores consent for email, SMS, SMS campaign, and WhatsApp. This spec does not set a per-message price.

## Goals

- [ ] Each of the nine automations can stay inactive and, when active, sends only with consent
- [ ] Staff can see history, credits, consumption, and invalid emails
- [ ] An SMS campaign skips clients who did not consent to SMS campaign

## Out of Scope

| Feature | Reason |
| --- | --- |
| Consent storage | Feature `client-chart` stores the four flags |
| A per-message price | Explicitly excluded |
| Portal invite copy | Feature `portal` sends the invite. This feature provides the channel |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | Messaging screens and the nine automations from the 2026-12-07 inventory | AD-017. Not approved | n |
| Default state | A new tenant starts with all nine automations inactive | The account had all nine inactive | y |
| Recipients | Welcome new animal, welcome new client, appointment reminder, vaccine and deworming reminder, pet birthday, client birthday, exam results, and payables reminder go to the client. Daily agenda goes to staff users on the agenda | Daily agenda reads as a staff digest. The others name the client or the animal. The split was not labeled on screen | n |
| Channels | A client automation sends only on email, SMS, or WhatsApp when that consent flag is on. SMS campaign consent gates the campaign only | Four consent flags exist. Per-automation channel was not listed | n |
| Deworming | The vaccine and deworming reminder uses vaccine timeline entries. A separate deworming form was not observed and is not added | The automation name includes deworming. The form was not | n |
| Credits | The screen shows remaining credits and consumption. It does not show a price | Price was excluded | y |
| History columns | Recipient, channel, source automation or campaign, and time | A history needs those to be testable. The grid was not column-listed | n |
| Invalid emails | An email address is listed after a send to it fails | The screen was named | n |
| Schedule | Birthday automations consider the birth date month and day. Reminder lead time was not shown and is not fixed | Lead time was not observed | n |
| Auth | Reads and writes use the messaging permission. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014 | y |
| Dimension: partial failure | One failed recipient does not roll back other recipients in the same run. The failure is recorded | A campaign should not vanish because one email bounced | n |
| Dimension: idempotency | A given automation does not send the same source event twice to the same client on the same channel on the same day | Avoids a retry storm. A key was not shown | n |
| Dimension: concurrency | Two workers SHALL NOT double-send that same key | Same rule | n |
| Dimension: data lifecycle | History is kept. No retention window was observed | Not shown | n |
| Dimension: observability | Reuse application logs plus the history screen | History is the user-facing log | y |
| Dimension: external dependency | IF the provider rejects a send THEN the system SHALL record the failure and SHALL NOT mark the message sent | Provider failure was implied by invalid emails | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Nine automations ⭐ MVP

**User Story**: As a manager, I want the nine observed automations, each able to stay off, so that the clinic matches the account and does not message people by surprise.

**Why P1**: The nine names and the inactive state were observed.

**Acceptance Criteria**:

1. The system SHALL provide these automations: welcome new animal, welcome new client, appointment reminder, vaccine and deworming reminder, pet birthday, client birthday, exam results, daily agenda, and payables reminder
2. WHEN an automation is inactive THEN the system SHALL NOT send it
3. WHEN a new tenant is created THEN the system SHALL start all nine inactive
4. WHILE a client automation is active THEN the system SHALL send it only on a channel whose consent flag is on for that client
5. IF the client has no consent for email, SMS, and WhatsApp THEN the system SHALL NOT send that client automation
6. WHILE daily agenda is active THEN the system SHALL send it to staff users on the agenda and SHALL NOT require a client consent flag
7. The system SHALL NOT store a per-message price
8. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
9. IF the caller lacks the messaging permission on a settings write THEN the system SHALL return HTTP 403

**Independent Test**: With all nine inactive, creating a client sends nothing. Turn on welcome new client with only WhatsApp consent and confirm no email is sent.

---

### P1: History, credits, campaign, invalid emails ⭐ MVP

**User Story**: As a manager, I want history, credits, an SMS campaign, and invalid emails so that sending can be seen and limited by consent.

**Why P1**: Those screens were observed.

**Acceptance Criteria**:

1. WHEN a staff member opens history THEN the system SHALL list recipient, channel, source, and time for the tenant
2. WHEN a staff member opens credits and consumption THEN the system SHALL show remaining credits and consumption and SHALL NOT show a per-message price
3. WHEN a staff member sends an SMS campaign THEN the system SHALL include only clients whose SMS campaign consent is on
4. IF a send to an email fails THEN the system SHALL list that address on invalid emails
5. WHEN a list is empty THEN the system SHALL show an empty state
6. IF a provider rejects one recipient THEN the system SHALL record that failure and SHALL keep the other recipients' results
7. The system SHALL NOT send the same automation event twice to the same client on the same channel on the same day

**Independent Test**: A campaign skips a client without SMS campaign consent. A failed email appears on invalid emails. Credits shows a balance and no price.

---

## Edge Cases

- IF the client has no mobile and the only consented channel is SMS THEN the system SHALL skip that send and SHALL NOT count it as sent
- WHEN the vaccine and deworming reminder runs THEN the system SHALL use vaccine timeline entries and SHALL NOT require a deworming form

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| MSG-01 | P1: Nine automations | Specify | Pending |
| MSG-02 | P1: History, credits, campaign, invalid emails | Specify | Pending |

**Coverage:** 2 total, 0 mapped to tasks, 2 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. History, credits and consumption, automatic messages, SMS campaign, invalid emails, and the nine inactive automations.
- AD-017. No per-message price.

---

## Success Criteria

- [ ] All nine automations exist and can be inactive
- [ ] Client sends honor the consent flags
- [ ] Credits and consumption do not show a price
