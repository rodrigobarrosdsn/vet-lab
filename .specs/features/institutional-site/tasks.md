# Institutional Site Tasks

## Execution Protocol (MANDATORY -- do not skip)

Implement these tasks with the `tlc-spec-driven` skill: **activate it by name and follow its Execute flow and Critical Rules.** Do not search for skill files by filesystem path. The skill is the source of truth for the full flow (per-task cycle, sub-agent delegation, the walk, check_proofs, the Verifier and the screens sub-agent).

**If the skill cannot be activated, STOP and tell the user - do not proceed without it.**

---

**Design**: `.specs/features/institutional-site/design.md`
**Status**: Done

**Approved**: 2026-12-06 - user: "aprovado tasks institutional, conecta no mcp do vercel pra fazer o deploy."

**Build**: `sh scripts/site-build-gate.sh`
**Run unit**: `npm --prefix site test -- --reporter=verbose`

---

## Test Coverage Matrix

> Generated from codebase, project guidelines, and spec - confirm before Execute. Guidelines found: none for `site/` (greenfield); API uses pytest naming in `tests/`; strong defaults applied for config logic. Visual landing held by build + walk proofs.

| Code Layer | Required Test Type | Coverage Expectation | Location Pattern | Run Command |
| --- | --- | --- | --- | --- |
| Site config / CTA rules | unit | All branches for WhatsApp show/hide, required URLs, openingSoon; 1:1 to SITE-02 config ACs | `site/src/**/*.test.ts` | `npm --prefix site test` |
| Astro pages / components | none | Visual ACs proven by build + walk | `site/src/**/*.astro` | build gate + walk |
| Deploy docs / package meta | none | Build gate only | `site/package.json`, `site/README.md` | build gate |

## Gate Check Commands

| Gate Level | When to Use | Command |
| --- | --- | --- |
| Quick | After config/unit tasks | `npm --prefix site test` |
| Full | After section composition | `npm --prefix site test; npm --prefix site run build` |
| Build | After phase completion | `npm --prefix site ci; npm --prefix site run build; npm --prefix site test` |

---

## Checks

**Build**: `sh scripts/site-build-gate.sh`
**Run unit**: `npm --prefix site test -- --reporter=verbose`

**C1** - Root landing presents Mega Vet e Pet brand as dominant first-viewport identity with Em breve and primary CTA (SITE-01, AC 1)
Proof: walk - first viewport shows brand name Mega Vet e Pet, Em breve, and a contact CTA

**C2** - Landing exposes services, about/team, and contact sections without login (SITE-01, AC 2)
Proof: walk - page contains services, team, and contact sections; no login form

**C3** - Pre-open state shows Em breve on the landing (SITE-01, AC 3)
Proof: run unit | ✓ siteConfig > openingSoon is true with Em breve label

**C4** - Visitor-facing copy is Portuguese (SITE-01, AC 4)
Proof: walk - visible section headings and Em breve label are in pt-BR

**C5** - Without JS, brand, Em breve, and a contact link remain in HTML (SITE-01, AC 5)
Proof: walk - view-source/disabled-JS still shows brand, Em breve, and an href to Instagram or WhatsApp

**C6** - Instagram CTA opens https://www.instagram.com/megavetpet/ (SITE-02, AC 1)
Proof: run unit | ✓ siteConfig > instagramUrl is the megavetpet profile

**C7** - When WhatsApp URL is set, Contact exposes wa.me CTA (SITE-02, AC 2)
Proof: run unit | ✓ contactCtas > includes WhatsApp when whatsappUrl set

**C8** - When WhatsApp URL is empty, WhatsApp CTA is omitted and Instagram remains (SITE-02, AC 3)
Proof: run unit | ✓ contactCtas > omits WhatsApp when whatsappUrl null

**C9** - Configured city/address appear in contact when set (SITE-02, AC 4)
Proof: run unit | ✓ siteConfig > city Guapimirim present for contact

**C10** - No username/password fields on the institutional site (SITE-02, AC 5)
Proof: walk - no password or login inputs in the landing DOM

**C11** - `site/` builds static assets without api/db containers (SITE-03, AC 1)
Proof: `npm --prefix site run build`

**C12** - Vercel can host the static output with Root Directory site/ (SITE-03, AC 2)
Proof: walk - site/README documents Vercel Root Directory site/ and custom domain megavetpet.com.br

**C13** - docker-compose does not require site/ for api/db/web (SITE-03, AC 3)
Proof: walk - docker-compose.yml has no required site service

**C14** - Institutional hostname serves only the landing, not SaaS login (SITE-03, AC 4)
Proof: walk - no /login link required on landing; README states DNS points to Vercel only

**C15** - Services section lists at least three items (SITE-04, AC 1)
Proof: run unit | ✓ siteConfig > services has at least 3 entries

**C16** - Team section names Carol, Blenda, Julia (SITE-04, AC 2)
Proof: run unit | ✓ siteConfig > team includes Carol Blenda Julia

**C17** - Placeholder copy is allowed until Carol approves finals (SITE-04, AC 3)
Proof: run unit | ✓ siteConfig > services blurbs are non-empty strings

**C18** - Narrow viewport keeps brand, Em breve, and primary CTA reachable (edge)
Proof: walk - mobile width ~390px shows brand, Em breve, CTA without horizontal scroll of first viewport

**C19** - Invalid CTA URL fails build or omits CTA (edge)
Proof: run unit | ✓ assertAbsoluteHttpUrl > rejects non-http values

**C20** - /login on institutional host is not a SaaS proxy (edge)
Proof: walk - README states static host 404 for unknown paths; no rewrite to SaaS

---

## Execution Plan

### Phase 1: Foundation through landing

```
T1 -> T2 -> T3 -> T4 -> T5 -> T6 -> T7 -> T8 -> T9 -> T10 -> T11 -> T12 -> T13
```

---

## Task Breakdown

### T1: Scaffold Astro package.json

**What**: Create `site/package.json` with Astro, TypeScript, vitest scripts (`dev`, `build`, `preview`, `test`)
**Where**: `site/package.json`
**Depends on**: None
**Reuses**: none
**Requirement**: SITE-03

**Done when**:

- [ ] package.json lists astro, typescript, vitest
- [ ] scripts: dev, build, preview, test

**Tests**: none
**Gate**: build

---

### T2: Astro config static output

**What**: Add Astro config with static output to `dist/`
**Where**: `site/astro.config.mjs`
**Depends on**: T1
**Reuses**: none
**Requirement**: SITE-03

**Done when**:

- [ ] static output configured
- [ ] site builds to `dist/` once deps installed

**Tests**: none
**Gate**: build

---

### T3: TypeScript + Vitest config

**What**: Add `vitest.config.ts` for unit tests under `site/src` (and `tsconfig.json` beside it if required by the tool)
**Where**: `site/vitest.config.ts`
**Depends on**: T2
**Reuses**: none
**Requirement**: SITE-02

**Done when**:

- [ ] vitest resolves `site/src/**/*.test.ts`
- [ ] `npm --prefix site test` can run after install

**Tests**: none
**Gate**: quick

---

### T4: siteConfig content module + unit tests

**What**: Implement `siteConfig`, `contactCtas`, `assertAbsoluteHttpUrl` with Mega Vet data and co-located tests
**Where**: `site/src/content/site.ts`
**Depends on**: T3
**Reuses**: approved spec values (CNPJ, WhatsApp, Instagram, team)
**Requirement**: SITE-01, SITE-02, SITE-04

**Done when**:

- [ ] Config matches brand, openingSoon, Instagram, WhatsApp wa.me/5521985115209, CNPJ, ≥3 services, Carol/Blenda/Julia
- [ ] `contactCtas` omits WhatsApp when null
- [ ] `assertAbsoluteHttpUrl` rejects bad URLs
- [ ] Unit tests cover C3, C6–C9, C15–C17, C19 expectations
- [ ] Gate: quick passes

**Tests**: unit
**Gate**: quick

---

### T5: Install lockfile and verify test+build

**What**: Produce `package-lock.json` via npm install; ensure test+build succeed with a minimal page stub if needed
**Where**: `site/package-lock.json`
**Depends on**: T4
**Reuses**: none
**Requirement**: SITE-03

**Done when**:

- [ ] lockfile present
- [ ] `npm --prefix site test` and `npm --prefix site run build` succeed

**Tests**: none
**Gate**: build

---

### T6: Global styles and design tokens

**What**: CSS variables (clinical green + slate), atmosphere background, motion primitives
**Where**: `site/src/styles/global.css`
**Depends on**: T5
**Reuses**: design visual direction
**Requirement**: SITE-01

**Done when**:

- [ ] CSS variables defined; no purple-gradient default theme
- [ ] Base typography for pt-BR landing

**Tests**: none
**Gate**: build

---

### T7: BaseLayout

**What**: HTML shell with meta, font links, global CSS, slot
**Where**: `site/src/layouts/BaseLayout.astro`
**Depends on**: T6
**Reuses**: siteConfig for title
**Requirement**: SITE-01

**Done when**:

- [ ] Layout renders lang=`pt-BR`
- [ ] Imports global.css

**Tests**: none
**Gate**: build

---

### T8: Hero section

**What**: Brand-first full-bleed hero with Em breve and primary CTA
**Where**: `site/src/components/Hero.astro`
**Depends on**: T7
**Reuses**: siteConfig, contactCtas
**Requirement**: SITE-01

**Done when**:

- [ ] Brand dominates first viewport; Em breve visible; primary CTA link present
- [ ] No card chrome in hero

**Tests**: none
**Gate**: build

---

### T9: Services section

**What**: Services list from siteConfig (≥3)
**Where**: `site/src/components/Services.astro`
**Depends on**: T8
**Reuses**: siteConfig.services
**Requirement**: SITE-04

**Done when**:

- [ ] Renders all services from config

**Tests**: none
**Gate**: build

---

### T10: About/Team section

**What**: Team block for Carol, Blenda, Julia
**Where**: `site/src/components/About.astro`
**Depends on**: T9
**Reuses**: siteConfig.team
**Requirement**: SITE-04

**Done when**:

- [ ] Three sócias named with role lines

**Tests**: none
**Gate**: build

---

### T11: Contact section with footer CNPJ

**What**: Contact CTAs (Instagram/WhatsApp/address) and footer CNPJ in the same component file
**Where**: `site/src/components/Contact.astro`
**Depends on**: T10
**Reuses**: contactCtas, siteConfig
**Requirement**: SITE-02

**Done when**:

- [ ] Instagram + conditional WhatsApp + city/address
- [ ] Footer shows CNPJ 69.810.240/0001-58
- [ ] No login fields

**Tests**: none
**Gate**: build

---

### T12: Landing page composition

**What**: `index.astro` composes Hero, Services, About, Contact under BaseLayout
**Where**: `site/src/pages/index.astro`
**Depends on**: T11
**Reuses**: BaseLayout, section components
**Requirement**: SITE-01, SITE-02

**Done when**:

- [ ] Single landing with all sections
- [ ] Full build passes
- [ ] No password inputs in output HTML

**Tests**: none
**Gate**: full

---

### T13: Deploy README for Vercel + DNS

**What**: Document Vercel Root Directory `site/`, custom domain `megavetpet.com.br`, www→apex, no Compose coupling, static 404 for unknown paths
**Where**: `site/README.md`
**Depends on**: T12
**Reuses**: AD-013
**Requirement**: SITE-03

**Done when**:

- [ ] README covers Vercel project settings and DNS notes
- [ ] States docker-compose does not include site
- [ ] Build gate still green

**Tests**: none
**Gate**: build

---

## Handoff

- **Settled mid-build:** Landing shipped on main in `15b80d3`. Open Graph preview shipped in `dbb615b` (spec.md ## Shipped).
- **Dispatched:** none
- **Walked:** not recorded in this file
