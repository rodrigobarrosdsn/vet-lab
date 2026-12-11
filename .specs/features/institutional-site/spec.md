# Institutional Site Specification

**Approved**: 2026-12-06 - user: "aprovados" (WhatsApp 5521985115209, CNPJ 69.810.240/0001-58)

## Problem Statement

Mega Vet e Pet needs a public marketing presence on its own domain before and at clinic opening. The site is information-only (no accounts). It must stay a separate deploy from the `vet-lab` SaaS so DNS, hosting, and failures do not couple marketing to the staff app.

## Goals

- [ ] A visitor can understand who Mega Vet e Pet is, what services are offered, and how to contact the clinic
- [ ] The site deploys independently of Compose/`vet-lab` on free hosting, on the institutional domain once purchased
- [ ] No login, no staff data, no tutor data on this surface

## Out of Scope

| Feature | Reason |
| --- | --- |
| Login / password / staff area | AD-006 — public information only |
| Hosting site-per-tenant inside `vet-lab` | Post-MVP differentiator (AD-002) |
| Online appointment booking into SaaS | SaaS agenda is staff-facing; site CTAs are contact only |
| Server-side contact form / lead API | Day-1 uses Instagram + WhatsApp links (user 2026-12-06) |
| Blog, shop, payment, WhatsApp Cloud API automation | Out of MVP site; WhatsApp here is a click-to-chat link only |
| Bundling into Docker Compose with api/db | Independent deploy unit (AD-002, AD-005) |
| Final domain string if not yet purchased | AD-010 — lock when payment clears; site builds against configurable public URL |

---

## Assumptions & Open Questions

| Assumption / decision | Chosen default | Rationale | Confirmed? |
| --- | --- | --- | --- |
| Page shape | Single landing with sections: brand hero, services, about/team, contact | User ok 2026-12-06 | y |
| CTAs | Instagram `@megavetpet`, WhatsApp link (number placeholder until provided), address/city when known | User ok 2026-12-06; no server form | y |
| Pre-open messaging | Explicit “Em breve” / opening-in-preparation state | Clinic not open yet; user ok 2026-12-06 | y |
| Code location | `site/` in this monorepo; deploy independent of SaaS Compose | User ok 2026-12-06 | y |
| Stack | Static site (Astro or Next.js static export), Portuguese (pt-BR), free host (e.g. Cloudflare Pages / Render static) | Fits free deploy + independent unit | y — user delegated stack choice within static+free |
| Brand | “Mega Vet e Pet”; Instagram https://www.instagram.com/megavetpet/ | User-provided handle | y |
| Legal entity line | Footer shows CNPJ `69.810.240/0001-58` (Mega Vet e Pet BCJ LTDA) | User provided 2026-12-06 | y |
| WhatsApp number | CTA uses `https://wa.me/5521985115209` (E.164 without +) | User provided 2026-12-06 | y |
| Exact domain | `megavetpet.com.br` (and optional `www` redirect/alias) | User paid and confirmed 2026-12-06 — AD-010 | y |

**Open questions:** none - all resolved or logged above.

---

## User Stories

### P1: Public landing with brand and sections ⭐ MVP

**User Story**: As a pet owner or referring vet discovering Mega Vet e Pet, I want a clear institutional page so that I understand the clinic and how to reach them.

**Why P1**: Core deliverable of the institutional MVP track.

**Acceptance Criteria** (each line is one EARS pattern):

1. WHEN a visitor opens the site root URL THEN the system SHALL show a single landing whose first viewport presents the Mega Vet e Pet brand as the dominant identity signal, one short supporting line, and primary contact CTA(s)
2. WHEN a visitor scrolls the landing THEN the system SHALL expose sections for services, about/team, and contact without requiring login
3. WHILE the clinic is pre-open THEN the system SHALL show an explicit “Em breve” (or equivalent opening-soon) message on the landing
4. The system SHALL render all visitor-facing copy in Portuguese (pt-BR)
5. IF JavaScript fails to load THEN the system SHALL still expose brand name, “Em breve” status, and at least one contact link as usable HTML content (progressive enhancement / static HTML)

**Independent Test**: Open deployed URL or `site` local preview; first screen shows brand + Em breve; sections present; no login UI.

---

### P1: Contact CTAs without accounts ⭐ MVP

**User Story**: As a visitor, I want one-tap ways to contact the clinic so that I do not need an account on the site.

**Why P1**: Only conversion path on day-1.

**Acceptance Criteria**:

1. WHEN a visitor activates the Instagram CTA THEN the system SHALL open https://www.instagram.com/megavetpet/ (new tab or same tab per platform default for external links)
2. WHEN a WhatsApp URL is configured THEN the system SHALL show a WhatsApp CTA that opens that URL
3. IF the WhatsApp URL is not configured THEN the system SHALL hide the WhatsApp CTA or show it disabled without a broken link — and SHALL still show Instagram
4. WHERE an address or city is configured THEN the system SHALL show it in the contact section
5. The system SHALL NOT present username/password fields or any authenticated area

**Independent Test**: With WhatsApp env set, CTA works; with env unset, no dead link; Instagram always works; no login form in DOM.

---

### P1: Independent static deploy ⭐ MVP

**User Story**: As the operator (Rodrigo), I want the institutional site built from `site/` and deployable on free static hosting so that marketing stays decoupled from the SaaS Compose stack.

**Why P1**: AD-002 / AD-005 / AD-004.

**Acceptance Criteria**:

1. The repository SHALL contain a `site/` project that builds to static assets without requiring the FastAPI or Postgres containers
2. WHEN the static site is deployed to a free static host THEN it SHALL be reachable over HTTPS on the configured institutional hostname (or a temporary host URL before DNS)
3. The SaaS `docker-compose.yml` day-1 unit SHALL NOT include the institutional site as a required service for api/db/web to run
4. WHEN the institutional domain DNS is pointed at the static host THEN the site SHALL serve the same landing (no separate “app login” host confusion on that hostname)

**Independent Test**: `docker compose up` without `site/`; build `site/` alone and preview; document one free-host deploy path in the feature’s design/tasks later.

---

### P2: Team and services content slots

**User Story**: As the clinic, I want services and sócias (Carol, Blenda, Julia) represented so that visitors see credibility before opening.

**Why P2**: Important for trust; copy can start as placeholders and be replaced without changing IA.

**Acceptance Criteria**:

1. WHEN the services section renders THEN the system SHALL list at least three service items (placeholder copy allowed until Carol approves final text)
2. WHEN the about/team section renders THEN the system SHALL name the three sócias (Carol, Blenda, Julia) with short role lines (placeholders allowed)
3. IF final marketing copy is not yet approved THEN the system SHALL still ship with clearly marked placeholder text that can be edited in `site/` without changing section structure

**Independent Test**: Landing shows services list + three names; placeholders visible if final copy missing.

---

## Edge Cases

- IF the visitor uses a narrow mobile viewport THEN the system SHALL keep brand, Em breve, and primary CTA reachable without horizontal scrolling of the first viewport
- IF an external CTA URL is invalid at build/config time THEN the system SHALL fail the build or omit that CTA (no silent `href="#"` that looks working)
- IF someone requests common app paths on the institutional host (e.g. `/login`, `/api`) THEN the system SHALL NOT proxy to the SaaS — static host returns 404 or the landing only

---

## Requirement Traceability

| Requirement ID | Story | Phase | Status |
| --- | --- | --- | --- |
| SITE-01 | P1: Public landing with brand and sections | Execute | Implemented |
| SITE-02 | P1: Contact CTAs without accounts | Execute | Implemented |
| SITE-03 | P1: Independent static deploy | Execute | Implemented |
| SITE-04 | P2: Team and services content slots | Execute | Implemented |

**ID format:** `SITE-NN`

**Coverage:** 4 total, mapped in `tasks.md` and shipped on main (`15b80d3`). No `verification.md`, so these rows are not Verified.

## Shipped

2026-12-07 — user: "usa a foto da thumb di favicon". On main in `dbb615b` (PR 3, `88d5cb5`).

The landing at https://megavetpet.com.br uses `site/public/icon.png` (1024×1024) as `og:image`. `https://megavetpet.com.br/icon.png` returns 200. Open Graph title is "Mega Vet e Pet". Open Graph description is "Clínica veterinária. Em breve."

The staff app in `web/app/layout.tsx` uses the same relative `/icon.png` (1024×1024). Its description is "Acesso da equipe à clínica." There is no public app URL yet, so those tags stay relative.

Preview tags carry no tutor or pet data. The API is not required for the WhatsApp preview.

---

## Sources

- `.specs/STATE.md` — AD-002, AD-004, AD-005, AD-006, AD-010
- `docs/megavet-lab/architecture-cloud-paper.md` — institutional ≠ app, independent deploy
- User 2026-12-06 — “ok nos 4” (landing única, CTAs sem form, Em breve, `site/` static free)
- Instagram — https://www.instagram.com/megavetpet/

---

## Success Criteria

- [ ] Public URL shows brand-first landing in pt-BR with Em breve and contact CTAs
- [ ] No login anywhere on the institutional host
- [ ] `site/` builds and deploys without starting api/db
- [ ] Domain (once purchased) can point at the static deploy without touching SaaS Compose

---

## Parity amendment

**Status**: unapproved. The approval line at the top of this file does not cover this section. Shipped landing criteria above stay as approved on 2026-12-06. This section does not turn the static landing into an in-app CMS.

The reference product has a site builder inside the staff app. That behavior is not part of this shipped site.

| Still missing | Where it is specified |
| --- | --- |
| Slideshow, highlights, pages, and messages inside the staff app | `site-cms` (unapproved, backlog until agenda and crm-basic are approved) |
| Site-builder settings | `site-cms`. The settings page did not render, so its fields are not invented |

The public site at megavetpet.com.br stays the separate static deploy from AD-002, AD-005, AD-006, AD-011, and AD-013. `site-cms` does not replace it.
