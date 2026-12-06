from sqlalchemy import select

from main.models import Group, Permission, Tenant

CATALOG = {
    "permission:read",
    "role:manage",
    "staff:manage",
    "staff:read",
    "tutor:read",
    "tutor:manage",
    "pet:read",
    "pet:manage",
    "appointment:read",
    "appointment:manage",
    "crm:read",
    "crm:manage",
}
RECEPTION = {
    "staff:read",
    "permission:read",
    "tutor:read",
    "tutor:manage",
    "pet:read",
    "pet:manage",
    "appointment:read",
    "appointment:manage",
    "crm:read",
    "crm:manage",
}
CLINICIAN = {
    "tutor:read",
    "pet:read",
    "appointment:read",
    "appointment:manage",
    "crm:read",
}


def test_seed_groups_exist_when_db_fresh(db) -> None:
    tenant = db.scalar(select(Tenant).where(Tenant.slug == "megavet"))
    groups = {
        g.name: {p.name for p in g.permissions}
        for g in db.scalars(select(Group).where(Group.tenant_id == tenant.id))
    }

    assert set(db.scalars(select(Permission.name))) == CATALOG
    assert {"Admin", "Reception", "Clinician"} <= groups.keys()
    assert groups["Admin"] == CATALOG
    assert groups["Reception"] == RECEPTION
    assert groups["Clinician"] == CLINICIAN
