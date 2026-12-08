import uuid

from sqlalchemy import select

from main.models import Origin, Tutor
from tests.conftest import bearer, login

SEED_NAMES = {
    "Facebook",
    "storefront",
    "Google",
    "friend referral",
    "vet referral",
    "Instagram",
    "flyer",
    "radio",
    "magazine",
}


def _headers(client, make_staff, group_name="Reception", tenant=None):
    user, password = make_staff(group_name, tenant=tenant)
    slug = tenant.slug if tenant is not None else "megavet"
    token = login(client, user.email, password, tenant_slug=slug).json()["access_token"]
    return user, bearer(token)


def _tutor(client, headers, name=None):
    response = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": name or f"Tutor {uuid.uuid4().hex[:8]}", "phone": "11988887777"},
    )
    assert response.status_code == 201
    return response.json()


def test_list_origins_returns_seed_names_when_megavet(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    response = client.get("/v1/crm/origins/", headers=headers, params={"limit": 100})

    assert response.status_code == 200
    names = {row["name"] for row in response.json()["results"]}
    assert SEED_NAMES <= names


def test_create_origin_is_offered_when_name_is_new(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    name = f"waiting room {uuid.uuid4().hex[:6]}"
    created = client.post(
        "/v1/crm/origins/", headers=headers, json={"name": f"  {name}  "}
    )
    listed = client.get("/v1/crm/origins/", headers=headers, params={"limit": 100})

    assert created.status_code == 201
    assert created.json()["name"] == name
    assert name in {row["name"] for row in listed.json()["results"]}


def test_create_origin_returns_422_when_name_blank(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff)
    before = db.scalar(
        select(Origin.id).where(
            Origin.tenant_id == user.tenant_id, Origin.name == "   "
        )
    )
    response = client.post("/v1/crm/origins/", headers=headers, json={"name": "   "})
    assert response.status_code == 422
    assert before is None


def test_create_origin_returns_409_when_name_case_differs(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    response = client.post(
        "/v1/crm/origins/", headers=headers, json={"name": "MAGAZINE"}
    )
    assert response.status_code == 409


def test_rename_origin_shows_new_name_when_client_uses_it(
    client, db, make_staff
) -> None:
    _user, headers = _headers(client, make_staff)
    origin = client.post(
        "/v1/crm/origins/",
        headers=headers,
        json={"name": f"window {uuid.uuid4().hex[:6]}"},
    ).json()
    tutor = _tutor(client, headers)
    assigned = client.put(
        f"/v1/crm/clients/{tutor['id']}/origin",
        headers=headers,
        json={"origin_id": origin["id"]},
    )
    renamed = client.patch(
        f"/v1/crm/origins/{origin['id']}",
        headers=headers,
        json={"name": f"front {uuid.uuid4().hex[:6]}"},
    )

    assert assigned.status_code == 200
    assert renamed.status_code == 200
    db.expire_all()
    stored_tutor = db.get(Tutor, tutor["id"])
    stored_origin = db.get(Origin, origin["id"])
    assert stored_tutor.origin_id == stored_origin.id
    assert stored_origin.name == renamed.json()["name"]
    listed = client.get("/v1/crm/origins/", headers=headers, params={"limit": 100})
    assert renamed.json()["name"] in {row["name"] for row in listed.json()["results"]}


def test_delete_origin_returns_409_when_client_uses_it(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    origin = client.post(
        "/v1/crm/origins/",
        headers=headers,
        json={"name": f"radio spot {uuid.uuid4().hex[:6]}"},
    ).json()
    tutor = _tutor(client, headers)
    client.put(
        f"/v1/crm/clients/{tutor['id']}/origin",
        headers=headers,
        json={"origin_id": origin["id"]},
    )
    deleted = client.delete(f"/v1/crm/origins/{origin['id']}", headers=headers)
    listed = client.get("/v1/crm/origins/", headers=headers, params={"limit": 100})

    assert deleted.status_code == 409
    assert origin["name"] in {row["name"] for row in listed.json()["results"]}


def test_create_origin_returns_201_when_name_is_outside_ad008_list(
    client, make_staff
) -> None:
    _user, headers = _headers(client, make_staff)
    response = client.post(
        "/v1/crm/origins/",
        headers=headers,
        json={"name": f"neighborhood fair {uuid.uuid4().hex[:6]}"},
    )
    assert response.status_code == 201


def test_create_origin_returns_403_when_missing_manage_scope(
    client, make_staff
) -> None:
    _user, headers = _headers(client, make_staff, "Clinician")
    response = client.post(
        "/v1/crm/origins/", headers=headers, json={"name": "side door"}
    )
    assert response.status_code == 403


def test_assign_origin_returns_422_when_crm_status_is_lead(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    tutor = _tutor(client, headers)
    response = client.put(
        f"/v1/crm/clients/{tutor['id']}/origin",
        headers=headers,
        json={"origin_id": 1, "crm_status": "lead"},
    )
    assert response.status_code == 422


def test_assign_origin_returns_422_when_lifecycle_is_active(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    tutor = _tutor(client, headers)
    response = client.put(
        f"/v1/crm/clients/{tutor['id']}/origin",
        headers=headers,
        json={"origin_id": 1, "lifecycle": "active"},
    )
    assert response.status_code == 422
