import uuid

import jwt
import pytest
from sqlalchemy import select

from main.config import settings
from main.models import Group, Permission, StaffUser
from tests.conftest import bearer, login
from tests.test_rbac import CATALOG, CLINICIAN, RECEPTION

JOBS = ["Administrador", "Recepcionista", "Veterinário", "Esteticista", "Gestor"]


@pytest.fixture
def seeded(db, megavet):
    """The groups the seed inserted: a fresh tenant's first five rows."""
    groups = db.scalars(
        select(Group).where(Group.tenant_id == megavet.id).order_by(Group.id).limit(5)
    )
    return {group.name: {p.name for p in group.permissions} for group in groups}


def test_megavet_lists_five_job_groups_when_seeded(db, megavet, seeded) -> None:
    names = set(db.scalars(select(Group.name).where(Group.tenant_id == megavet.id)))

    assert sorted(seeded) == sorted(JOBS)
    assert names.isdisjoint({"Admin", "Reception", "Clinician"})


def test_administrador_holds_catalog_when_seeded(seeded) -> None:
    assert seeded["Administrador"] == CATALOG


def test_recepcionista_holds_reception_set_when_seeded(seeded) -> None:
    assert seeded["Recepcionista"] == RECEPTION


def test_veterinario_holds_clinician_set_when_seeded(seeded) -> None:
    assert seeded["Veterinário"] == CLINICIAN


def test_esteticista_and_gestor_hold_no_permissions_when_seeded(seeded) -> None:
    assert seeded["Esteticista"] == set()
    assert seeded["Gestor"] == set()


def test_catalog_names_unchanged_when_profiles_seeded(db) -> None:
    assert set(db.scalars(select(Permission.name))) == CATALOG


def test_bootstrap_login_carries_catalog_when_seeded(client, db, megavet) -> None:
    token = login(
        client, settings.BOOTSTRAP_ADMIN_EMAIL, settings.BOOTSTRAP_ADMIN_PASSWORD
    ).json()["access_token"]
    admin = db.scalar(
        select(StaffUser).where(
            StaffUser.tenant_id == megavet.id,
            StaffUser.email == settings.BOOTSTRAP_ADMIN_EMAIL.lower(),
        )
    )

    scopes = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])["scopes"]
    assert set(scopes) == CATALOG
    assert db.get(Group, admin.group_id).name == "Administrador"


def _unique(prefix):
    return f"{prefix} {uuid.uuid4().hex[:8]}"


def _create(client, headers, name, permission_ids):
    return client.post(
        "/v1/groups/",
        headers=headers,
        json={"name": name, "permission_ids": permission_ids},
    )


def _permission_id(db, name):
    return db.scalar(select(Permission.id).where(Permission.name == name))


def test_create_group_returns_201_when_permission_ids_empty(
    client, db, admin_headers
) -> None:
    name = _unique("Vazio")

    response = _create(client, admin_headers, name, [])

    assert response.status_code == 201
    assert response.json()["name"] == name
    assert response.json()["permissions"] == []
    assert db.get(Group, response.json()["id"]).permissions == []


def test_create_group_returns_422_when_permission_ids_missing(
    client, admin_headers
) -> None:
    response = client.post(
        "/v1/groups/", headers=admin_headers, json={"name": _unique("Sem campo")}
    )

    assert response.status_code == 422


def test_update_group_clears_permissions_when_another_role_manager_remains(
    client, db, admin_headers
) -> None:
    role_manage = _permission_id(db, "role:manage")
    group = _create(client, admin_headers, _unique("Chefia"), [role_manage]).json()

    response = client.patch(
        f"/v1/groups/{group['id']}", headers=admin_headers, json={"permission_ids": []}
    )

    assert response.status_code == 200
    assert response.json()["permissions"] == []
    assert db.get(Group, group["id"]).permissions == []


def test_update_group_keeps_permissions_when_field_omitted(
    client, db, admin_headers
) -> None:
    pet_read = _permission_id(db, "pet:read")
    group = _create(client, admin_headers, _unique("Leitura"), [pet_read]).json()

    response = client.patch(
        f"/v1/groups/{group['id']}",
        headers=admin_headers,
        json={"name": _unique("Leitura nova")},
    )

    assert response.status_code == 200
    assert [p["name"] for p in response.json()["permissions"]] == ["pet:read"]


def test_group_returns_409_when_name_exists(client, db, admin_headers) -> None:
    taken, free = _unique("Banho"), _unique("Tosa")
    _create(client, admin_headers, taken, [])
    other = _create(client, admin_headers, free, []).json()

    create = _create(client, admin_headers, taken, [])
    update = client.patch(
        f"/v1/groups/{other['id']}", headers=admin_headers, json={"name": taken}
    )

    assert create.status_code == 409
    assert update.status_code == 409
    assert db.get(Group, other["id"]).name == free


def test_clear_permissions_returns_409_when_last_role_manager(
    client, db, make_tenant, make_staff
) -> None:
    tenant = make_tenant()
    admin, password = make_staff("Admin", tenant=tenant)
    token = login(client, admin.email, password, tenant_slug=tenant.slug).json()
    headers = bearer(token["access_token"])
    url = f"/v1/groups/{admin.group_id}"

    response = client.patch(
        url, headers=headers, json={"name": "Outro", "permission_ids": []}
    )

    assert response.status_code == 409
    after = client.get(url, headers=headers).json()
    assert after["name"] == "Admin"
    assert {p["name"] for p in after["permissions"]} == CATALOG


def test_empty_group_returns_403_when_missing_scope(
    client, db, megavet, make_staff
) -> None:
    user, password = make_staff("Recepcionista")
    headers = bearer(login(client, user.email, password).json()["access_token"])
    name = _unique("Negado")

    create = _create(client, headers, name, [])
    update = client.patch(
        f"/v1/groups/{user.group_id}", headers=headers, json={"permission_ids": []}
    )

    assert create.status_code == 403
    assert update.status_code == 403
    assert db.scalar(select(Group).where(Group.name == name)) is None
    group = db.get(Group, user.group_id)
    assert {p.name for p in group.permissions} == RECEPTION
