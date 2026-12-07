# STATE

## Decisions

### AD-001
- **Decision**: `vet-lab` is the SaaS product; Mega Vet e Pet is the lead client/tenant, not the product name.
- **Reason**: Production path is evolving this codebase; clinic is first paying/lead tenant.
- **Trade-off**: README "study lab" posture remains for Impossible System drills, not as a fork of the product.
- **Scope**: naming, tenancy, docs, all features
- **Date**: 2026-12-04
- **Status**: active

### AD-002
- **Decision**: Mega Vet institutional site and the `vet-lab` app are independent deploy units; hosting institutional sites per tenant inside the product is post-MVP.
- **Reason**: Keep day-1 deploy simple and free; marketing site must not block the SaaS.
- **Trade-off**: two surfaces to operate until a later differentiator.
- **Scope**: deploy, DNS, product boundaries
- **Date**: 2026-12-04
- **Status**: active

### AD-005
- **Decision**: MVP day-1 includes the Mega Vet institutional (marketing) site as its own deliverable and deploy, alongside the SaaS app — still not “site-por-tenant” inside `vet-lab`.
- **Reason**: Domain purchase is in progress; clinic needs a public presence at opening, separate from staff login to the system.
- **Trade-off**: two MVP tracks (site + app) to ship; site stays a thin marketing surface, not the product.
- **Scope**: MVP scope, backlog, feature `institutional-site` (Mega Vet), DNS
- **Date**: 2026-12-06
- **Status**: active

### AD-006
- **Decision**: The institutional site is public information only — no login, no password, no authenticated area. Auth belongs exclusively to the `vet-lab` staff app.
- **Reason**: Marketing/presence surface; clinic operations and patient data stay behind the SaaS.
- **Trade-off**: contact/booking CTAs on the site go to WhatsApp, phone, or later deep-link into the app — not an account on the site itself.
- **Scope**: feature `institutional-site`, security boundary vs SaaS
- **Date**: 2026-12-06
- **Status**: active

### AD-003
- **Decision**: Impossible System practice (concurrency, load, fabricated failures, huge datasets) never runs against live clinic tutor data — fictitious or anonymized copy only.
- **Reason**: LGPD and clinic trust; same codebase, strict data/environment separation.
- **Trade-off**: two environments/profiles to maintain.
- **Scope**: ops, scripts/, lab topics, production
- **Date**: 2026-12-04
- **Status**: active

### AD-004
- **Decision**: Initial system hosting starts on free tier; Rodrigo covers server cost when it appears; institutional domain is Rodrigo's responsibility.
- **Reason**: Clinic CAPEX of TI stays off the critical path to opening.
- **Trade-off**: free-tier limits and possible later migration.
- **Scope**: DevOps, staging/MVP hosting
- **Date**: 2026-12-04
- **Status**: active

### AD-007
- **Decision**: MVP day-1 is specified as five features: `institutional-site`, then SaaS `staff-rbac` → `tutors-pets` → `agenda` → `crm-basic`. Post-MVP themes stay backlog-only (no full spec yet).
- **Reason**: User approved the feature slice; institutional site is public and independent; SaaS still depends on staff auth first.
- **Trade-off**: two tracks (site vs app) in parallel capacity.
- **Scope**: Specify/Execute order, `.specs/features/`
- **Date**: 2026-12-06
- **Status**: active

### AD-008
- **Decision**: Day-1 auth is email+password (no SSO). Multi-tenancy uses `tenant_id` from day-1 with Mega Vet as seed tenant. Tutor required fields: name + phone. CRM statuses: `lead` / `active` / `inactive`; origins: referral, Instagram, Google, referrer (encaminhador), other. Lead = contact without a visit yet; active = has or had a care relationship.
- **Reason**: User approved this package for MVP.
- **Trade-off**: CPF/address optional; SSO later; CRM rules stay coarse until Carol refines.
- **Scope**: `staff-rbac`, `tutors-pets`, `crm-basic`, tenancy
- **Date**: 2026-12-06
- **Status**: active

### AD-009
- **Decision**: Staff authorization follows the SAQ backoffice shape, slimmed: fixed permission catalog (`resource:action`); admins create/edit named groups and attach catalog permissions; each user has exactly one group; login issues a JWT (HS256) with `user_id`, `tenant_id`, and scopes. No runtime invention of new permission strings; no bitmap/encrypted claims on day-1. Seed groups Admin / Reception / Clinician (editable). Model reference: saq-backoffice Role↔Policy↔UserRole. (MFA day-1 deferral superseded by AD-015.)
- **Reason**: User wants composable groups like apps-v3, not three hard-coded roles; JWT confirmed.
- **Trade-off**: richer than fixed roles; catalog changes still require a deploy/migration, same as SAQ.
- **Scope**: `staff-rbac` and every authenticated SaaS route
- **Date**: 2026-12-06
- **Status**: superseded in part by AD-015 (MFA/reset/activation/ORM)

### AD-010
- **Decision**: Institutional domain is `megavetpet.com.br` (paid). Titular CNPJ Mega Vet; Carol as responsável; Rodrigo as account admin (AD-012). DNS will point at the independent static host for `institutional-site`, not the SaaS Compose unit.
- **Reason**: User paid and confirmed hostname `MEGAVETPET.COM.BR` on 2026-12-06.
- **Trade-off**: www vs apex redirect to decide at DNS time (default: both serve the landing, prefer apex or www consistently).
- **Scope**: `institutional-site`, DNS, AD-004 domain ownership
- **Date**: 2026-12-06
- **Status**: active

### AD-011
- **Decision**: Institutional site MVP is a single pt-BR landing in repo folder `site/`, static build on free hosting, independent of SaaS Compose. Sections: brand hero, services, about/team, contact. CTAs: Instagram `@megavetpet`, WhatsApp `https://wa.me/5521985115209`, footer CNPJ `69.810.240/0001-58`, address when known — no server-side form, no login. Pre-open copy shows “Em breve”.
- **Reason**: User: "ok nos 4"; then "aprovados" with WhatsApp and CNPJ on 2026-12-06.
- **Trade-off**: no lead capture API on day-1; final domain string still pending purchase.
- **Scope**: `institutional-site`
- **Date**: 2026-12-06
- **Status**: active

### AD-012
- **Decision**: Institutional domain **titular** must be the company (CNPJ Mega Vet e Pet BCJ LTDA). Rodrigo is technical contact / DNS operator with access; Carol (or another sócia) must retain owner/admin access on the registrar account so the clinic owns the asset. Rodrigo must not be the sole personal owner of the company domain.
- **Reason**: Domain is a clinic asset; personal-only admin risks lockout if roles change.
- **Trade-off**: shared access needs a short ops note (who can reset password / 2FA).
- **Scope**: DNS, registrar account, AD-004/010
- **Date**: 2026-12-06
- **Status**: active

### AD-013
- **Decision**: Mega Vet institutional site is Astro static in repo `site/`, deployed on Vercel (Root Directory `site/`); canonical host `megavetpet.com.br` with `www` → apex redirect.
- **Reason**: Design approved 2026-12-06; user already has Vercel.
- **Trade-off**: Astro stack distinct from `web/` Next.js — intentional decoupling.
- **Scope**: `institutional-site`, DNS
- **Date**: 2026-12-06
- **Status**: active

### AD-014
- **Decision**: SaaS HTTP API uses versioned REST under `/v1/...`, modeled on SAQ backoffice conventions (plural resources, Bearer JWT, per-route scopes, Role/Policy/User shape as groups/permissions/staff) without importing SAQ packages. Institutional site stays a separate deploy with no shared login.
- **Reason**: User chose approach 3A with explicit REST + SAQ pattern + market norms (2026-12-06).
- **Trade-off**: Parallel vocabulary (groups vs SAQ roles) documented in design; `/v1` not `/v3`.
- **Scope**: `staff-rbac` and all authenticated SaaS routes
- **Date**: 2026-12-06
- **Status**: active

### AD-015
- **Decision**: Day-1 staff auth includes OWASP-aligned forgot-password/reset, staff activation (admin does not set long-term password), and **optional** TOTP MFA (challenge token before access JWT). App data access uses SQLAlchemy 2 async ORM (no `text()` in routes). Day-1 mail is **Mailpit** in Compose (free); SMTP settings swap to a real provider later. Supersedes the “no MFA on day-1” part of AD-009.
- **Reason**: User 2026-12-06: free mail alternative, MFA optional (2A), OWASP confirmed, ORM as market standard and remove `text()`.
- **Trade-off**: Larger staff-rbac surface; Mailpit is local/staging catcher, not production inbox delivery.
- **Scope**: `staff-rbac`, auth stack, persistence style, AD-009 MFA clause
- **Date**: 2026-12-06
- **Status**: active

## Handoff

- **Feature**: `.specs/features/tutors-pets/` and the institutional-site Open Graph preview are on main. SimplesVet feature inventory is not started.
- **Phase / Task**: not started — SimplesVet feature inventory, new chat
- **Completed**: staff-rbac (PR 1 `6250e05`); tutors-pets T1–T13, walk C23–C30, proofs 40 pass / 0 fail, wildcard finding closed by `cf0bc9b` and `6f81e70`; clinic visual shell `8d08c3b` via PR 2 `b4b18cb`; WhatsApp/Open Graph `dbb615b` via PR 3 `88d5cb5`
- **In-progress**: none
- **Next step**: New chat for the SimplesVet feature inventory. That inventory is not started.
- **Blockers**: SaaS has no production host (k8s images `vet-lab-api:yyyyyy` and `vet-lab-web:yyyyyy`; API secret still placeholders; OCI launch script was not run). tutors-pets `validate_verification.py` has not exited 0 — proofs were green, and the clean-tree check stays blocked by local untracked `.cursor/mcp.json` and an empty `uv.lock`. Lessons for tutors-pets were not distilled.
- **Uncommitted files**: `.cursor/mcp.json`, empty `uv.lock`
- **Branch**: `main`
- **Open Graph**: https://megavetpet.com.br uses `site/public/icon.png` (1024×1024) as `og:image` (`https://megavetpet.com.br/icon.png` returns 200). Landing title "Mega Vet e Pet", description "Clínica veterinária. Em breve." App metadata in `web/app/layout.tsx` uses relative `/icon.png`; description "Acesso da equipe à clínica." No tutor or pet data in the preview tags. No public app URL yet. The API is not required for this preview. User request 2026-12-07: "usa a foto da thumb di favicon".
