# Site CMS Specification

**Status**: unapproved

**Backlog**: This spec stays backlog until agenda and crm-basic are approved.

This feature does not replace `institutional-site`. The shipped landing at megavetpet.com.br stays a separate static deploy (AD-002, AD-005, AD-006, AD-011, AD-013).

## Problem Statement

The reference product has an in-app site builder with settings, a slideshow, highlights, pages, and messages. The settings page did not render. Mega Vet's public site is already the static landing. This spec is the later in-app builder. It does not rewrite that landing into the builder.

## Goals

- [ ] Staff can manage slideshow, highlights, pages, and messages inside the staff app
- [ ] Settings exists without invented fields
- [ ] The static institutional site keeps serving megavetpet.com.br

## Out of Scope

| Feature | Reason |
| --- | --- |
| Replacing the Astro landing (private repository `megavetpet`, AD-018) | AD-017. `institutional-site` stays the public deploy |
| Login on the institutional host | AD-006 |
| Settings fields | The settings page did not render |
| Vendor screens | Not product features (AD-017) |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Product target | In-app site builder from the 2026-12-07 inventory | AD-017. Not approved. Backlog | n |
| Settings | The settings screen exists. Its fields were not rendered and are not added | The page did not render | n |
| Slideshow | A slide has an image and an optional caption. Order is the saved order | A slideshow without an image is not a slide. Other fields were not listed | n |
| Highlights | A highlight has a required title and an optional text | The screen was named. Fields were not listed | n |
| Pages | A page has a required title and a body | The screen was named. Fields were not listed | n |
| Messages | A message has a required body | The screen was named. Fields were not listed | n |
| Publish target | Content is stored for a later in-app site. It is not deployed over megavetpet.com.br by this spec | The static site stays | y |
| Auth | Writes use the site-cms permission inside the staff app. No JWT is HTTP 401. Missing permission is HTTP 403 | AD-014. Not the public site | y |
| Dimension: partial failure | One item per save | No multi-slide transaction was observed | y |
| Dimension: idempotency | Create is not idempotent | No key was observed | y |
| Dimension: concurrency | Last write wins | No version token was observed | y |
| Dimension: data lifecycle | Items stay until a staff member deletes them | No expiry was observed | y |
| Dimension: observability | Reuse application logs | No metric was observed | y |
| Dimension: external dependency | None | No host publish call in this spec | y |
| Dimension: state transition | N/A because no publish workflow was observed | Settings did not render | y |
| Dimension: layout | No pixel width | No capture set a size | y |

**Open questions:** none

---

## User Stories

### P1: Builder screens ⭐ MVP

**User Story**: As an administrator, I want slideshow, highlights, pages, and messages inside the staff app so that an in-app site can be edited later.

**Why P1**: Those screens were named. They are backlog, not the shipped landing.

**Acceptance Criteria**:

1. WHEN a staff member with the site-cms permission adds a slide with an image THEN the system SHALL store the image, an optional caption, and the order
2. IF a slide has no image THEN the system SHALL reject the save with HTTP 422
3. WHEN a staff member saves a highlight with a non-blank title THEN the system SHALL store the title and optional text
4. WHEN a staff member saves a page with a non-blank title THEN the system SHALL store the title and a body
5. WHEN a staff member saves a message with a non-blank body THEN the system SHALL store it
6. IF a highlight title, a page title, or a message body is blank THEN the system SHALL reject that save with HTTP 422
7. WHEN a staff member opens settings THEN the system SHALL show the settings screen and SHALL NOT require a field this spec does not list
8. The system SHALL NOT replace the static files served for megavetpet.com.br
9. WHEN a list is empty THEN the system SHALL show an empty state
10. IF the caller has no valid access JWT THEN the system SHALL return HTTP 401
11. IF the caller lacks the site-cms permission THEN the system SHALL return HTTP 403

**Independent Test**: Save a slide, a highlight, a page, and a message in the staff app. The public landing still builds from its own repository (AD-018) and still has no login. Settings opens with no required mystery field.

---

## Edge Cases

- IF a staff member deletes a slide THEN the system SHALL remove it from the saved order and SHALL leave the static landing unchanged
- WHEN settings is opened before any field is known THEN the system SHALL show an empty state

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| CMS-01 | P1: Builder screens | Specify | Pending |

**Coverage:** 1 total, 0 mapped to tasks, 1 unmapped. This spec is not approved.

---

## Sources

- Observation inventory 2026-12-07. In-app site builder: settings, slideshow, highlights, pages, messages. Settings did not render.
- AD-002, AD-005, AD-006, AD-017. The static institutional site stays.

---

## Success Criteria

- [ ] Slideshow, highlights, pages, and messages can be saved in the staff app
- [ ] Settings has no invented fields
- [ ] megavetpet.com.br remains the shipped static landing
