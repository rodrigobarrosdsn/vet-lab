from sqlalchemy import select

from main.models import Group, Permission, Tenant
from tests.conftest import bearer, login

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


def _token_headers(client, make_staff, group_name):
    user, password = make_staff(group_name)
    return bearer(login(client, user.email, password).json()["access_token"])


def test_permissions_catalog_is_read_only(client, admin_headers) -> None:
    listing = client.get("/v1/permissions/", headers=admin_headers)
    create = client.post(
        "/v1/permissions/",
        headers=admin_headers,
        json={"name": "invented:thing", "description": "x"},
    )

    assert listing.status_code == 200
    body = listing.json()
    assert body["count"] == len(CATALOG)
    assert body["next"] is None
    assert body["previous"] is None
    assert {p["name"] for p in body["results"]} == CATALOG
    assert all(p["id"] and p["description"] for p in body["results"])
    assert create.status_code == 405
    after = client.get("/v1/permissions/", headers=admin_headers).json()
    assert after["count"] == len(CATALOG)


def test_get_permission_returns_entry_when_id_known(client, admin_headers) -> None:
    first = client.get("/v1/permissions/", headers=admin_headers).json()["results"][0]

    found = client.get(f"/v1/permissions/{first['id']}", headers=admin_headers)
    missing = client.get("/v1/permissions/999999", headers=admin_headers)

    assert found.status_code == 200
    assert found.json() == first
    assert missing.status_code == 404


def test_permissions_list_returns_403_when_scope_missing(client, make_staff) -> None:
    headers = _token_headers(client, make_staff, "Clinician")

    assert client.get("/v1/permissions/", headers=headers).status_code == 403


def test_permissions_list_paginates_when_limit_small(client, admin_headers) -> None:
    page1 = client.get("/v1/permissions/?limit=5", headers=admin_headers).json()
    page3 = client.get("/v1/permissions/?limit=5&page=3", headers=admin_headers).json()

    assert page1["count"] == len(CATALOG)
    assert len(page1["results"]) == 5
    assert page1["previous"] is None
    assert "page=2" in page1["next"]
    assert len(page3["results"]) == len(CATALOG) - 10
    assert page3["next"] is None
    assert "page=2" in page3["previous"]
