# Staff RBAC Context

**Gathered:** 2026-12-06
**Spec:** `.specs/features/staff-rbac/spec.md`
**Status:** Ready for design approval

---

## Feature Boundary

Staff authenticate with email+password+tenant slug, optional TOTP MFA, JWT scopes, admin-managed groups/permissions/staff, plus OWASP-aligned forgot-password, activation, and MFA enroll/clear. API + minimal Next.js UI. No SSO. No institutional-site auth.

---

## Implementation Decisions

### Tenant on login

- Login body includes `tenant_slug` (e.g. `megavet`) plus email and password
- User: "1 a"

### Day-1 web surface

- Full staff-rbac API plus Next.js login, groups, staff, forgot/reset, activation, MFA enroll screens
- User: "2 a"

### Architecture / REST shape

- Versioned REST `/v1`, SAQ resource/scope conventions, market HTTP semantics
- User: "3 a … REST … saq … mercado"

### Persistence

- **SQLAlchemy 2 async ORM** for all app data access; no `text()` in routes
- Appointments + health already migrated off `text()`
- DDL remains in `db/init` aligned to models
- User: ORM as market standard; remove `text()` from the project

### Auth security baseline

- **OWASP** confirmed
- Forgot/reset, activation, MFA TOTP
- User: "3 owasp"

### Email (free)

- **Mailpit** in Docker Compose (free SMTP catcher + UI)
- Same SMTP client settings swap to real provider later
- User: "1 - precisamos de alguma alternativa free"

### MFA policy

- **Optional** per user
- User: "2 - a"

### Agent's Discretion

- PyJWT + Argon2id; pyotp; Fernet for TOTP secrets
- List pagination `{ count, next, previous, results }`
- Bootstrap admin via env
- Mailpit: SMTP `1025`, UI `8025`
