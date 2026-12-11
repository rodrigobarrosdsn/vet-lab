# Access profiles Context

**Gathered:** 2026-12-07
**Spec:** `.specs/features/access-profiles/spec.md`
**Status:** Spec approved 2026-12-07. Tasks are drafted and waiting for approval.

---

## Feature Boundary

Rename the three seeded groups to clinic job names, add Esteticista and Gestor with no permissions, and let a new group be saved with no permission checked. The permission catalog stays the one already enforced by existing screens. Only `role:manage` administers staff and groups.

---

## Implementation Decisions

### Profile shape

- User: "Grupos continuam editáveis. Administrador, Esteticista, Gestor, Recepcionista e Veterinário entram como sementes, e a clínica pode criar outros."
- Groups stay editable. The clinic can create and rename others.
- One person, one group. A group that still has staff is not deleted. The tenant is not left without an active `role:manage`. Those rules stay.

### Catalog growth

- User: "Só ganha permissão de tela que já existe. Cada módulo novo traz as suas."
- This feature adds no permission name. `document:manage` is already in the catalog and stays on Administrador only, because Admin already has every catalog permission.

### What the seeds can do

- User: "Admin, Recepção e Clínico mantêm o que já podem. Um perfil novo nasce sem permissão até você dizer."
- Administrador keeps Admin's set: every catalog permission.
- Recepcionista keeps Reception's set: `staff:read`, `permission:read`, `tutor:read`, `tutor:manage`, `pet:read`, `pet:manage`, `appointment:read`, `appointment:manage`, `crm:read`, `crm:manage`.
- Veterinário keeps Clinician's set: `tutor:read`, `pet:read`, `appointment:read`, `appointment:manage`, `crm:read`.
- Esteticista and Gestor start with no permissions. A group the clinic creates also starts with none until an administrator checks some.

### Who administers staff and profiles

- User: "Só quem tem a permissão de administrar grupos, como o Admin hoje."
- Gestor does not receive `role:manage` or `staff:manage`.

### Agent's Discretion

- Rename in place so existing staff keep the same group row. Insert Esteticista and Gestor only when that tenant does not already have them.
- If the target name already exists in the tenant, leave the old English name in place and do not insert a duplicate.

### Declined / Undiscussed Gray Areas → Assumptions

None. The four questions were answered.

---

## Specific References

SimplesVet job names: Administrador, Esteticista, Gestor, Recepcionista, Veterinário. Their catalog of about 90 permissions and their fixed, non-editable profiles are not copied.

---

## Deferred Ideas

- External access (liberado or controlado, IP/URL list), plan user counters, and company settings.
- Permission names for agenda, chart, sales, stock, and the other modules that do not exist yet.
- A written matrix for Esteticista and Gestor. They stay empty until the user assigns permissions.
- Tutors and pets as one client chart. That is the next differing feature, not this one.
