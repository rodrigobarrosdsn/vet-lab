import uuid
from datetime import timedelta

import jwt
from sqlalchemy import select

from main.auth.security import hash_password
from main.config import settings
from main.models import Group, Permission, StaffToken, StaffUser, Tenant
from tests.conftest import STAFF_PASSWORD, bearer, login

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
    "document:manage",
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


def _group_id(db, tenant, name):
    return db.scalar(
        select(Group.id).where(Group.tenant_id == tenant.id, Group.name == name)
    )


def _new_email():
    return f"invite-{uuid.uuid4().hex[:10]}@example.com"


def test_create_staff_issues_activation_when_admin(
    client, db, admin_headers, megavet
) -> None:
    email = _new_email()

    response = client.post(
        "/v1/staff/",
        headers=admin_headers,
        json={
            "email": email.upper(),
            "name": "New Hire",
            "group_id": _group_id(db, megavet, "Reception"),
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == email
    assert body["group"]["name"] == "Reception"
    assert body["is_active"] is False
    assert "password" not in str(body)
    user = db.get(StaffUser, body["id"])
    assert user.tenant_id == megavet.id
    assert user.password_hash is None
    tokens = list(db.scalars(select(StaffToken).where(StaffToken.staff_id == user.id)))
    assert [t.purpose for t in tokens] == ["activation"]
    assert tokens[0].used_at is None
    lifetime = tokens[0].expires_at - tokens[0].created_at
    assert abs(lifetime - timedelta(hours=72)) < timedelta(minutes=1)


def test_create_staff_returns_422_when_admin_sends_password(
    client, db, admin_headers, megavet
) -> None:
    email = _new_email()

    response = client.post(
        "/v1/staff/",
        headers=admin_headers,
        json={
            "email": email,
            "name": "New Hire",
            "group_id": _group_id(db, megavet, "Reception"),
            "password": "admin-chosen-1",
        },
    )

    assert response.status_code == 422
    assert db.scalar(select(StaffUser).where(StaffUser.email == email)) is None


def test_create_staff_returns_404_when_group_other_tenant(
    client, db, admin_headers, make_tenant
) -> None:
    other = make_tenant()
    email = _new_email()

    response = client.post(
        "/v1/staff/",
        headers=admin_headers,
        json={
            "email": email,
            "name": "X",
            "group_id": _group_id(db, other, "Admin"),
        },
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Group not found"}
    assert db.scalar(select(StaffUser).where(StaffUser.email == email)) is None


def test_create_staff_returns_403_when_missing_scope(
    client, db, make_staff, megavet
) -> None:
    headers = _token_headers(client, make_staff, "Reception")
    email = _new_email()

    response = client.post(
        "/v1/staff/",
        headers=headers,
        json={
            "email": email,
            "name": "X",
            "group_id": _group_id(db, megavet, "Reception"),
        },
    )
    target, _ = make_staff("Reception")
    reassign = client.patch(
        f"/v1/staff/{target.id}",
        headers=headers,
        json={"group_id": _group_id(db, megavet, "Admin")},
    )

    assert response.status_code == 403
    assert reassign.status_code == 403
    db.refresh(target)
    assert target.group_id == _group_id(db, megavet, "Reception")


def test_strip_last_admin_returns_409(client, db, make_tenant, make_staff) -> None:
    tenant = make_tenant()
    admin, password = make_staff("Admin", tenant=tenant)
    headers = bearer(
        login(client, admin.email, password, tenant_slug=tenant.slug).json()[
            "access_token"
        ]
    )
    admin_group = _group_id(db, tenant, "Admin")
    staff_read = _perm_ids(db, "staff:read")

    reassign = client.patch(
        f"/v1/staff/{admin.id}",
        headers=headers,
        json={"group_id": _group_id(db, tenant, "Reception")},
    )
    strip_group = client.patch(
        f"/v1/groups/{admin_group}",
        headers=headers,
        json={"permission_ids": staff_read},
    )
    deactivate = client.delete(f"/v1/staff/{admin.id}", headers=headers)

    assert reassign.status_code == 409
    assert strip_group.status_code == 409
    assert deactivate.status_code == 409
    db.refresh(admin)
    assert admin.group_id == admin_group
    assert admin.is_active is True
    assert "role:manage" in {p.name for p in db.get(Group, admin_group).permissions}


def test_update_staff_replaces_group_when_admin(
    client, db, admin_headers, make_staff, megavet
) -> None:
    user, _ = make_staff("Reception")

    response = client.patch(
        f"/v1/staff/{user.id}",
        headers=admin_headers,
        json={"group_id": _group_id(db, megavet, "Clinician"), "name": "Renamed"},
    )

    assert response.status_code == 200
    assert response.json()["group"]["name"] == "Clinician"
    assert response.json()["name"] == "Renamed"
    db.refresh(user)
    assert user.group_id == _group_id(db, megavet, "Clinician")


def test_deactivate_then_activate_staff_when_admin(
    client, db, admin_headers, make_staff
) -> None:
    user, password = make_staff("Reception")
    hash_before = user.password_hash

    deactivated = client.delete(f"/v1/staff/{user.id}", headers=admin_headers)
    login_inactive = login(client, user.email, password)
    activated = client.patch(f"/v1/staff/{user.id}/activate", headers=admin_headers)

    assert deactivated.status_code == 204
    assert login_inactive.status_code == 401
    assert activated.status_code == 200
    assert activated.json()["is_active"] is True
    db.refresh(user)
    assert user.password_hash == hash_before
    assert login(client, user.email, password).status_code == 200


def test_resend_activation_replaces_token_when_called(
    client, db, admin_headers, megavet
) -> None:
    created = client.post(
        "/v1/staff/",
        headers=admin_headers,
        json={
            "email": _new_email(),
            "name": "Invitee",
            "group_id": _group_id(db, megavet, "Reception"),
        },
    ).json()

    response = client.post(
        f"/v1/staff/{created['id']}/resend-activation", headers=admin_headers
    )

    assert response.status_code == 204
    tokens = list(
        db.scalars(
            select(StaffToken)
            .where(StaffToken.staff_id == created["id"])
            .order_by(StaffToken.id)
        )
    )
    assert len(tokens) == 2
    assert tokens[0].used_at is not None
    assert tokens[1].used_at is None


def test_staff_login_scopes_match_group_when_assigned(
    client, db, admin_headers, megavet
) -> None:
    created = client.post(
        "/v1/staff/",
        headers=admin_headers,
        json={
            "email": _new_email(),
            "name": "Shift Worker",
            "group_id": _group_id(db, megavet, "Reception"),
        },
    ).json()
    user = db.get(StaffUser, created["id"])
    user.password_hash = hash_password(STAFF_PASSWORD)
    user.is_active = True
    db.commit()

    first = login(client, user.email, STAFF_PASSWORD).json()["access_token"]
    client.patch(
        f"/v1/staff/{user.id}",
        headers=admin_headers,
        json={"group_id": _group_id(db, megavet, "Clinician")},
    )
    second = login(client, user.email, STAFF_PASSWORD).json()["access_token"]

    assert set(_scopes(first)) == RECEPTION
    assert set(_scopes(second)) == CLINICIAN


def test_groups_list_returns_401_when_no_token(client) -> None:
    assert client.get("/v1/groups/").status_code == 401
    assert client.get("/v1/staff/").status_code == 401
    assert client.get("/v1/permissions/").status_code == 401


def test_groups_list_excludes_other_tenant(
    client, db, admin_headers, make_tenant, make_staff
) -> None:
    other = make_tenant()
    other_admin, password = make_staff("Admin", tenant=other)
    other_headers = bearer(
        login(client, other_admin.email, password, tenant_slug=other.slug).json()[
            "access_token"
        ]
    )
    other_group_ids = set(
        db.scalars(select(Group.id).where(Group.tenant_id == other.id))
    )

    mine = client.get("/v1/groups/?limit=100", headers=admin_headers).json()
    theirs = client.get("/v1/groups/?limit=100", headers=other_headers).json()
    their_staff = client.get("/v1/staff/?limit=100", headers=other_headers).json()
    cross_get = client.get(f"/v1/groups/{min(other_group_ids)}", headers=admin_headers)
    cross_staff = client.get(f"/v1/staff/{other_admin.id}", headers=admin_headers)

    assert other_group_ids.isdisjoint({g["id"] for g in mine["results"]})
    assert {g["id"] for g in theirs["results"]} == other_group_ids
    assert theirs["count"] == 2
    assert [s["id"] for s in their_staff["results"]] == [other_admin.id]
    assert cross_get.status_code == 404
    assert cross_staff.status_code == 404


def _scopes(token):
    return jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])["scopes"]
