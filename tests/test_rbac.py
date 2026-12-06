import uuid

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


def _perm_ids(db, *names):
    return [
        p.id for p in db.scalars(select(Permission).where(Permission.name.in_(names)))
    ]


def _unique(prefix):
    return f"{prefix} {uuid.uuid4().hex[:8]}"


def test_create_group_when_admin(client, db, admin_headers, megavet) -> None:
    name = _unique("Plantão")

    response = client.post(
        "/v1/groups/",
        headers=admin_headers,
        json={"name": name, "permission_ids": _perm_ids(db, "appointment:read")},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == name
    assert [p["name"] for p in body["permissions"]] == ["appointment:read"]
    stored = db.get(Group, body["id"])
    assert stored.tenant_id == megavet.id
    assert [p.name for p in stored.permissions] == ["appointment:read"]
    listed = client.get("/v1/groups/?limit=100", headers=admin_headers).json()
    assert name in {g["name"] for g in listed["results"]}


def test_create_group_returns_400_when_permission_unknown(
    client, db, admin_headers
) -> None:
    name = _unique("Bad")

    response = client.post(
        "/v1/groups/",
        headers=admin_headers,
        json={"name": name, "permission_ids": [*_perm_ids(db, "pet:read"), 999999]},
    )

    assert response.status_code == 400
    assert db.scalar(select(Group).where(Group.name == name)) is None


def test_create_group_returns_403_when_missing_scope(client, db, make_staff) -> None:
    headers = _token_headers(client, make_staff, "Reception")
    name = _unique("Nope")

    create = client.post(
        "/v1/groups/",
        headers=headers,
        json={"name": name, "permission_ids": _perm_ids(db, "pet:read")},
    )
    reception = db.scalar(select(Group).where(Group.name == "Reception"))
    update = client.patch(
        f"/v1/groups/{reception.id}", headers=headers, json={"name": "Hacked"}
    )

    assert create.status_code == 403
    assert update.status_code == 403
    assert db.scalar(select(Group).where(Group.name == name)) is None


def test_update_group_replaces_permissions_when_admin(
    client, db, admin_headers
) -> None:
    created = client.post(
        "/v1/groups/",
        headers=admin_headers,
        json={"name": _unique("Temp"), "permission_ids": _perm_ids(db, "pet:read")},
    ).json()
    new_name = _unique("Renamed")

    response = client.patch(
        f"/v1/groups/{created['id']}",
        headers=admin_headers,
        json={
            "name": new_name,
            "permission_ids": _perm_ids(db, "crm:read", "crm:manage"),
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == new_name
    assert {p["name"] for p in response.json()["permissions"]} == {
        "crm:read",
        "crm:manage",
    }
    fetched = client.get(f"/v1/groups/{created['id']}", headers=admin_headers).json()
    assert fetched == response.json()


def test_update_group_returns_400_when_permission_unknown(
    client, db, admin_headers
) -> None:
    created = client.post(
        "/v1/groups/",
        headers=admin_headers,
        json={"name": _unique("Temp"), "permission_ids": _perm_ids(db, "pet:read")},
    ).json()

    response = client.patch(
        f"/v1/groups/{created['id']}",
        headers=admin_headers,
        json={"permission_ids": [999999]},
    )

    assert response.status_code == 400


def test_delete_group_returns_409_when_members_exist(
    client, db, admin_headers, make_staff
) -> None:
    created = client.post(
        "/v1/groups/",
        headers=admin_headers,
        json={"name": _unique("Busy"), "permission_ids": _perm_ids(db, "pet:read")},
    ).json()
    empty = client.post(
        "/v1/groups/",
        headers=admin_headers,
        json={"name": _unique("Empty"), "permission_ids": _perm_ids(db, "pet:read")},
    ).json()
    user, _ = make_staff("Reception")
    user.group_id = created["id"]
    db.commit()

    busy = client.delete(f"/v1/groups/{created['id']}", headers=admin_headers)
    removed = client.delete(f"/v1/groups/{empty['id']}", headers=admin_headers)

    assert busy.status_code == 409
    assert (
        client.get(f"/v1/groups/{created['id']}", headers=admin_headers).status_code
        == 200
    )
    assert removed.status_code == 204
    assert (
        client.get(f"/v1/groups/{empty['id']}", headers=admin_headers).status_code
        == 404
    )
