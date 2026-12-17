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
- **Status**: superseded in part by AD-017 (the five-feature list as the product ceiling, and leaving later modules without a full spec). The specify order institutional-site, staff-rbac, tutors-pets, agenda, then crm-basic stays in force.

### AD-008
- **Decision**: Day-1 auth is email+password (no SSO). Multi-tenancy uses `tenant_id` from day-1 with Mega Vet as seed tenant. Tutor required fields: name + phone. CRM statuses: `lead` / `active` / `inactive`; origins: referral, Instagram, Google, referrer (encaminhador), other. Lead = contact without a visit yet; active = has or had a care relationship.
- **Reason**: User approved this package for MVP.
- **Trade-off**: CPF/address optional; SSO later; CRM rules stay coarse until Carol refines.
- **Scope**: `staff-rbac`, `tutors-pets`, `crm-basic`, tenancy
- **Date**: 2026-12-06
- **Status**: superseded in part by AD-017 (tutor fields limited to name and phone, CRM values lead, active, and inactive, and the fixed origin list). Email and password without SSO, and tenant_id with Mega Vet as the seed tenant, stay in force.

### AD-009
- **Decision**: Staff authorization follows the SAQ backoffice shape, slimmed: fixed permission catalog (`resource:action`); admins create/edit named groups and attach catalog permissions; each user has exactly one group; login issues a JWT (HS256) with `user_id`, `tenant_id`, and scopes. No runtime invention of new permission strings; no bitmap/encrypted claims on day-1. Seed groups Admin / Reception / Clinician (editable). Model reference: saq-backoffice Role↔Policy↔UserRole. (MFA day-1 deferral superseded by AD-015.)
- **Reason**: User wants composable groups like apps-v3, not three hard-coded roles; JWT confirmed.
- **Trade-off**: richer than fixed roles; catalog changes still require a deploy/migration, same as SAQ.
- **Scope**: `staff-rbac` and every authenticated SaaS route
- **Date**: 2026-12-06
- **Status**: superseded in part by AD-015 (MFA/reset/activation/ORM) and AD-016 (seed group names)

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
- **Status**: superseded in part by AD-018 (the repo folder `site/`; the site now lives in the private repository `megavetpet`)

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
- **Status**: superseded in part by AD-018 (the repo folder `site/`; the site now lives in the private repository `megavetpet`)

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

### AD-016
- **Decision**: Seed groups speak the clinic's job names and stay editable. Mega Vet seeds Administrador, Recepcionista, Veterinário, Esteticista and Gestor. Administrador keeps the old Admin catalog (every permission, including `document:manage`). Recepcionista keeps the old Reception set. Veterinário keeps the old Clinician set. Esteticista, Gestor, and any group the clinic creates start with no permissions. The catalog gains a permission only when a screen exists. Only `role:manage` administers staff and groups. One group per person, and the tenant always keeps one active `role:manage`, stay as in AD-009.
- **Reason**: User 2026-12-07, access-profile questions: seeds_editable, existing_screens, keep_and_empty, group_admin_only. SimplesVet's five fixed job names are the vocabulary; its ~90-permission catalog and frozen roles are not.
- **Trade-off**: Esteticista and Gestor can sign in and open nothing until an administrator checks permissions. Existing tenants are renamed in place so staff keep their group.
- **Scope**: feature `access-profiles`; supersedes the Admin / Reception / Clinician seed names in AD-009
- **Date**: 2026-12-07
- **Status**: superseded in part by AD-017 (refusing the reference permission catalog, starting a new profile with no permissions, and growing the catalog only when a screen exists). The approved seed names on access-profiles stay in that spec. One group per person, and keeping one staff member who holds role:manage, stay in force.

### AD-017
- **Decision**: Every vet-lab product specification targets behavior parity with the SimplesVet account observed on 2026-12-07, written in vet-lab's own words. Agenda and crm-basic are the next specs to approve. The other parity specs are written and stay backlog until those two are approved. The institutional site stays a separate static deploy. The in-app site CMS is the later feature site-cms and does not replace that landing. A plan may limit how many staff users have access. That limit is plan data. Optional TOTP from AD-015 stays.
- **Reason**: User 2026-12-07: "preciso que todas as nossas especificações se adequem as deles, ou seja, copia tudo deles."
- **Trade-off**: The product target is no longer the thinner slice in the clauses AD-017 supersedes. Already approved paragraphs stay approved only where they were left unchanged. New specs and parity amendments are not approved. A screen that did not render is an assumption, not a guessed field list. Vendor screens (success map, training, customer area, referral) and a separate beta animals list are not product features.
- **Scope**: product behavior under `.specs/features/`. Supersedes in part AD-007, AD-008, and AD-016 as named on those entries. Does not supersede AD-001, AD-002, AD-003, AD-004, AD-005, AD-006, AD-009, AD-010, AD-011, AD-012, AD-013, AD-014, or AD-015.
- **Date**: 2026-12-07
- **Status**: active

### AD-018
- **Decision**: The Mega Vet institutional site lives in the owner's private repository `megavetpet`, with its commit history, the `institutional-site` spec, and the build gate. vet-lab keeps no site code. The Vercel project `megavetpet-site` deploys from that repository with no Root Directory.
- **Reason**: User 2026-12-17: "precisamos isolar o repositório do site institucional do vet-lab, pois ele é um projeto ope source."
- **Trade-off**: The site's past commits stay in vet-lab's public history. Rewriting that history was not asked for.
- **Scope**: `institutional-site`, the Vercel project. Supersedes in part AD-011 and AD-013 (the repo folder `site/` and the Root Directory `site/`). Their other clauses stay in force.
- **Date**: 2026-12-17
- **Status**: active

## Handoff

- **Feature**: agenda and crm-basic are done and waiting for merge. `.specs/features/access-profiles/` has an approved spec (its parity section is not approved) and drafted tasks
- **Phase / Task**: Review — the PR from `feat/agenda-crm` to `main` waits for the user's merge
- **Completed**: staff-rbac (PR 1 `6250e05`); tutors-pets T1–T13, walk C23–C30, proofs 40 pass / 0 fail, wildcard finding closed by `cf0bc9b` and `6f81e70`; clinic visual shell `8d08c3b` via PR 2 `b4b18cb`; WhatsApp/Open Graph `dbb615b` via PR 3 `88d5cb5`; agenda (tasks Done, proofs 44 pass / 0 fail) and crm-basic (tasks Done, proofs 32 pass / 0 fail), independent verification recorded by `c05165d`, on `feat/agenda-crm`
- **In-progress**: none
- **Next step**: User merges the `feat/agenda-crm` PR. Then the user approves or corrects `.specs/features/access-profiles/tasks.md`, and Execute starts. Next differing feature after that is tutors versus the single client chart.
- **Blockers**: SaaS has no production host (k8s images `vet-lab-api:yyyyyy` and `vet-lab-web:yyyyyy`; API secret still placeholders). The OCI launch script ran until 2026-12-08 18:33 without creating the VM (A1 out of host capacity, HTTP 429) and is stopped; it now waits 600s after a 429. tutors-pets `validate_verification.py` has not exited 0. `.cursor/mcp.json` and `uv.lock`, which blocked its clean-tree check, are now ignored; rerun it. Lessons for tutors-pets were not distilled. Site PR #5 (GA4) waits for the measurement ID from the clinic's Google account.
- **Parked**: the document-template editor lives on branch `wip/document-templates`, with no PR. It has no spec, and the `documents` spec does not use it as a source. User 2026-12-09: "guarda o editor no branch wip".
- **Uncommitted files**: none
- **Branch**: `feat/agenda-crm`
- **Open Graph**: https://megavetpet.com.br uses `public/icon.png` of the `megavetpet` repository (1024×1024) as `og:image` (`https://megavetpet.com.br/icon.png` returns 200). Landing title "Mega Vet e Pet", description "Clínica veterinária. Em breve." App metadata in `web/app/layout.tsx` uses relative `/icon.png`; description "Acesso da equipe à clínica." No tutor or pet data in the preview tags. No public app URL yet. The API is not required for this preview. User request 2026-12-07: "usa a foto da thumb di favicon".
