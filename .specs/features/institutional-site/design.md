# Institutional Site Design

**Spec**: `.specs/features/institutional-site/spec.md`
**Status**: Approved
**Approved**: 2026-12-06 - user: "sim" (host Vercel)

---

## Architecture Overview

Static marketing site in `site/`, built with **Astro** (content-first, zero JS by default), deployed to **Vercel** (account already in use — free HTTPS + custom domain). DNS for `megavetpet.com.br` points at Vercel; SaaS Compose stays untouched.

```mermaid
flowchart LR
  visitor[Visitor] --> dns[megavetpet.com.br DNS]
  dns --> vercel[Vercel]
  vercel --> html[Static HTML CSS]
  html --> ig[Instagram external]
  html --> wa[wa.me WhatsApp]
  subgraph monorepo [vet-lab repo]
    siteFolder[site/]
  end
  siteFolder -->|git deploy Root Directory site| vercel
  saas[docker-compose api db web] -.->|no dependency| siteFolder
```

---

## Code Reuse Analysis

### Existing Components to Leverage

| Component | Location | How to Use |
| --- | --- | --- |
| Brand / clinic facts | `.specs/STATE.md`, approved spec | Copy constants (CNPJ, WhatsApp, Instagram) into `site/src/content/site.ts` |
| Frontend design constraints | user rules (brand-first hero, no hero cards) | Guide Astro section markup/CSS — do **not** copy `web/` Next app shell |

### Integration Points

| System | Integration Method |
| --- | --- |
| Instagram | External `<a href="https://www.instagram.com/megavetpet/">` |
| WhatsApp | External `<a href="https://wa.me/5521985115209">` from config |
| SaaS app | None on day-1 (no links to login required); optional later “área da clínica” URL via env |
| DNS | Registro.br records → Vercel (A/CNAME as Vercel dashboard shows for the project) |

---

## Components

### Site config module

- **Purpose**: Single source for brand strings, CTAs, Em breve flag, CNPJ
- **Location**: `site/src/content/site.ts`
- **Interfaces**:
  - `siteConfig` — `brand`, `tagline`, `openingSoon`, `instagramUrl`, `whatsappUrl | null`, `address`, `cnpj`, `services[]`, `team[]`
- **Dependencies**: none (pure data)
- **Reuses**: values from approved spec / AD-011

### Layout + global styles

- **Purpose**: HTML shell, fonts, CSS variables, atmosphere background
- **Location**: `site/src/layouts/BaseLayout.astro`, `site/src/styles/global.css`
- **Interfaces**: slot for page body; meta title/description
- **Dependencies**: Astro
- **Reuses**: none from `web/`

### Landing page sections

- **Purpose**: One-page composition — Hero, Services, About/Team, Contact, Footer
- **Location**: `site/src/pages/index.astro` + `site/src/components/{Hero,Services,About,Contact,Footer}.astro`
- **Interfaces**: each section reads `siteConfig`; Contact omits WhatsApp CTA when URL empty
- **Dependencies**: BaseLayout, siteConfig
- **Reuses**: design rules (brand-dominant hero, full-bleed visual plane, 2–3 motions)

### Deploy config

- **Purpose**: Build output and Pages project docs
- **Location**: `site/astro.config.mjs`, `site/package.json`, `site/README.md` (run/deploy only — no process essay)
- **Interfaces**: `npm run build` → `dist/`; Vercel project with Root Directory `site/`
- **Dependencies**: Node for build; existing Vercel account (Rodrigo)

---

## Data Models (if applicable)

```typescript
interface SiteConfig {
  brand: string
  tagline: string
  openingSoon: boolean
  openingSoonLabel: string // "Em breve"
  instagramUrl: string
  whatsappUrl: string | null
  address: string | null
  city: string
  cnpj: string
  services: { title: string; blurb: string }[]
  team: { name: string; role: string }[]
}
```

**Relationships**: content-only; no database.

---

## Error Handling Strategy

| Error Scenario | Handling | User Impact |
| --- | --- | --- |
| `whatsappUrl` null/empty | Component skips WhatsApp CTA | Instagram (+ address) remain |
| Invalid absolute CTA URL at build | Config assert / build fails | Broken link never ships |
| JS disabled | Astro ships HTML+CSS; CTAs are real links | Full content usable |
| `/login` on institutional host | Static host 404 | No SaaS proxy |

---

## Risks & Concerns

| Concern | Location | Impact | Mitigation |
| --- | --- | --- | --- |
| No `site/` tests in repo yet | greenfield | Regressions on CTA/config | Unit-test `siteConfig` helpers (WhatsApp visibility); build as gate |
| Accidental Compose coupling | `docker-compose.yml` | Couples marketing to API | Do not add `site` as required Compose service |
| DNS cutover downtime | Registro.br → Vercel | Brief resolution lag | Document dual www/apex; set canonical host |
| Placeholder copy until Carol | services/team blurbs | Soft marketing | Ship placeholders; structure fixed (SITE-04) |

---

## Tech Decisions (only non-obvious ones)

| Decision | Choice | Rationale |
| --- | --- | --- |
| Framework | Astro (static) | Spec allows Astro or Next export; Astro is lighter for a no-login landing and avoids coupling to `web/` Next 16 app |
| Host | Vercel (existing account) | User already has Vercel; custom domain + HTTPS + git deploy; Root Directory `site/`; independent of SaaS |
| Canonical host | `megavetpet.com.br` apex; `www` → apex redirect | One brand URL; set at DNS/Pages |
| Visual direction | Clinical green + deep slate, photographic/atmosphere hero (not purple-gradient / cream-terracotta AI defaults) | Brand-first clinic presence; match frontend design rules |
| Motion | Subtle hero fade/slide + section reveal on scroll (2–3 total) | Presence without noise |
| Repo layout | `site/` at monorepo root | Spec AD-011; separate `package.json` from `web/` |

---

## Project-level decision to append on approval

When this design is approved, append **AD-013**: Astro + Vercel for Mega Vet institutional site; `site/` folder; apex `megavetpet.com.br` canonical.
