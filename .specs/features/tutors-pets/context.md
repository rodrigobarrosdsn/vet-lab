# Tutors & Pets Context

**Gathered:** 2026-12-06
**Spec:** `.specs/features/tutors-pets/spec.md`
**Status:** Spec approved 2026-12-06 — design in progress

---

## Feature Boundary

Tenant-scoped tutor + pet cadastro (CRUD, search, soft-deactivate, staff UI). No CRM status/origin, no agenda, no WhatsApp to tutors.

---

## Implementation Decisions

Locked by continuing the Specify after Q1–Q8 recommendations were presented; user: "entao vamos continuar na spec" (2026-12-06) → accept all recommendations.

### Q1 Tutor↔pet

- One primary tutor per pet (`pets.tutor_id`); tutor 1—N pets
- Co-tutors deferred

### Q2 Optional tutor fields

- Optional: `email`, `notes`
- No CPF/address day-1

### Q3 Pet fields

- Required: `name`, `species`
- Optional: `breed`, `sex`, `birthdate`, `notes`

### Q4 Species

- Enum `dog` | `cat` | `other` (UI: Cão / Gato / Outro)

### Q5 Delete

- Soft `is_active` only; no hard DELETE
- Default lists = active only
- Remains **P2** story (soft-deactivate) unless Execute promotes — recommended stay P2 but decisions confirmed for when implemented

### Q6 Phone uniqueness

- Not unique per tenant

### Q7 Search

- Tutors: `q` on name|phone
- Pets: by `tutor_id` + optional name `q`

### Q8 UI

- Full vertical slice: Tutores list/search/CRUD + tutor detail with pets
- Density like `/staff`

### Agent's Discretion

- Nested vs flat pet routes (`/v1/tutors/{id}/pets` vs `/v1/pets?tutor_id=`) — prefer flat `/v1/pets` with required `tutor_id` on create/list filter for consistency with staff-rbac resources
- Sex enum: `male` | `female` | `unknown` | null
