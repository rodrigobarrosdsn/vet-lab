import uuid

from sqlalchemy import func, select

from main.auth.deps import Scopes
from main.auth.security import create_access_token
from main.models import Pet, Tutor
from tests.conftest import bearer, login

PET_FIELDS = {
    "id",
    "tutor_id",
    "name",
    "species",
    "breed",
    "sex",
    "birthdate",
    "notes",
    "is_active",
    "created_at",
}


def _headers(client, make_staff, group_name="Recepcionista", tenant=None):
    user, password = make_staff(group_name, tenant=tenant)
    slug = tenant.slug if tenant is not None else "megavet"
    token = login(client, user.email, password, tenant_slug=slug).json()["access_token"]
    return user, bearer(token)


def _tutor_payload(**overrides):
    payload = {
        "name": f"Tutor {uuid.uuid4().hex[:8]}",
        "phone": f"119{uuid.uuid4().hex[:8]}",
    }
    payload.update(overrides)
    return payload


def _pet_payload(tutor_id, **overrides):
    payload = {
        "tutor_id": tutor_id,
        "name": f"Pet {uuid.uuid4().hex[:8]}",
        "species": "dog",
    }
    payload.update(overrides)
    return payload


def _pet_count(db):
    return db.scalar(select(func.count()).select_from(Pet))


def _create_tutor(client, headers):
    response = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    assert response.status_code == 201
    return response.json()["id"]


def test_create_pet_returns_201_when_manage_scope(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Recepcionista")
    tutor_id = _create_tutor(client, headers)
    raw_name = f"Pet {uuid.uuid4().hex[:8]}"

    response = client.post(
        "/v1/pets/",
        headers=headers,
        json={
            "tutor_id": tutor_id,
            "name": f"  {raw_name}  ",
            "species": "cat",
            "breed": "SRD",
            "sex": "female",
            "birthdate": "2020-05-01",
            "notes": "indoor",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert set(body) == PET_FIELDS
    assert body["tutor_id"] == tutor_id
    assert body["name"] == raw_name
    assert body["species"] == "cat"
    assert body["breed"] == "SRD"
    assert body["sex"] == "female"
    assert body["birthdate"] == "2020-05-01"
    assert body["notes"] == "indoor"
    assert body["is_active"] is True
    assert body["created_at"]
    assert "tenant_id" not in body
    assert "status" not in body
    assert "origin" not in body
    db.expire_all()
    stored = db.get(Pet, body["id"])
    assert stored is not None
    assert stored.tenant_id == user.tenant_id
    assert stored.tutor_id == tutor_id
    assert stored.name == raw_name
    assert stored.species == "cat"
    assert stored.is_active is True


def test_create_pet_returns_404_when_tutor_other_tenant(
    client, db, make_staff, make_tenant
) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    foreign_tutor_id = _create_tutor(client, other_headers)
    before = _pet_count(db)

    foreign = client.post(
        "/v1/pets/",
        headers=headers,
        json=_pet_payload(foreign_tutor_id, name="Should Not Persist"),
    )
    missing = client.post(
        "/v1/pets/",
        headers=headers,
        json=_pet_payload(999999999, name="Also Missing"),
    )

    assert foreign.status_code == 404
    assert missing.status_code == 404
    db.expire_all()
    assert _pet_count(db) == before
    assert db.scalar(select(Pet).where(Pet.name == "Should Not Persist")) is None
    assert db.scalar(select(Pet).where(Pet.name == "Also Missing")) is None


def test_create_pet_returns_422_when_species_invalid(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    tutor_id = _create_tutor(client, headers)
    before = _pet_count(db)

    invalid_species = client.post(
        "/v1/pets/",
        headers=headers,
        json=_pet_payload(tutor_id, species="bird", name="Invalid Species"),
    )
    blank_name = client.post(
        "/v1/pets/",
        headers=headers,
        json=_pet_payload(tutor_id, name="   ", species="dog"),
    )

    assert invalid_species.status_code == 422
    assert blank_name.status_code in (400, 422)
    db.expire_all()
    assert _pet_count(db) == before
    assert db.scalar(select(Pet).where(Pet.tutor_id == tutor_id)) is None


def test_list_pets_returns_only_tutor_pets_in_tenant(
    client, db, make_staff, make_tenant
) -> None:
    user, headers = _headers(client, make_staff, "Recepcionista")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    tutor_id = _create_tutor(client, headers)
    other_tutor_id = _create_tutor(client, headers)
    foreign_tutor_id = _create_tutor(client, other_headers)
    first = client.post(
        "/v1/pets/", headers=headers, json=_pet_payload(tutor_id, name="Alpha")
    )
    second = client.post(
        "/v1/pets/", headers=headers, json=_pet_payload(tutor_id, species="cat")
    )
    sibling = client.post(
        "/v1/pets/", headers=headers, json=_pet_payload(other_tutor_id, name="Sibling")
    )
    foreign = client.post(
        "/v1/pets/",
        headers=other_headers,
        json=_pet_payload(foreign_tutor_id, name="Foreign Pet"),
    )
    assert first.status_code == 201
    assert second.status_code == 201
    assert sibling.status_code == 201
    assert foreign.status_code == 201

    listed = client.get(f"/v1/pets/?tutor_id={tutor_id}&limit=100", headers=headers)
    leaked = client.get(
        f"/v1/pets/?tutor_id={foreign_tutor_id}&limit=100", headers=headers
    )

    assert listed.status_code == 200
    body = listed.json()
    assert set(body) == {"count", "next", "previous", "results"}
    ids = {row["id"] for row in body["results"]}
    assert body["count"] == 2
    assert ids == {first.json()["id"], second.json()["id"]}
    assert all(row["tutor_id"] == tutor_id for row in body["results"])
    assert sibling.json()["id"] not in ids
    assert foreign.json()["id"] not in ids
    assert leaked.status_code == 200
    assert leaked.json()["count"] == 0
    assert leaked.json()["results"] == []
    db.expire_all()
    assert all(db.get(Pet, pet_id).tenant_id == user.tenant_id for pet_id in ids)


def test_get_pet_returns_200_when_in_tenant(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    tutor_id = _create_tutor(client, headers)
    created = client.post(
        "/v1/pets/", headers=headers, json=_pet_payload(tutor_id, species="other")
    )
    pet_id = created.json()["id"]

    found = client.get(f"/v1/pets/{pet_id}", headers=headers)

    assert found.status_code == 200
    assert set(found.json()) == PET_FIELDS
    assert found.json()["id"] == pet_id
    assert found.json()["tutor_id"] == tutor_id
    assert found.json()["name"] == created.json()["name"]
    assert found.json()["species"] == "other"


def test_get_pet_returns_404_when_other_tenant(
    client, db, make_staff, make_tenant
) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    foreign_tutor_id = _create_tutor(client, other_headers)
    theirs = client.post(
        "/v1/pets/", headers=other_headers, json=_pet_payload(foreign_tutor_id)
    )
    assert theirs.status_code == 201

    foreign = client.get(f"/v1/pets/{theirs.json()['id']}", headers=headers)
    missing = client.get("/v1/pets/999999999", headers=headers)

    assert foreign.status_code == 404
    assert missing.status_code == 404


def test_update_pet_persists_when_manage_scope(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Recepcionista")
    tutor_id = _create_tutor(client, headers)
    created = client.post(
        "/v1/pets/",
        headers=headers,
        json=_pet_payload(tutor_id, breed="old", notes="old"),
    )
    pet_id = created.json()["id"]

    updated = client.patch(
        f"/v1/pets/{pet_id}",
        headers=headers,
        json={
            "name": "Updated Pet",
            "species": "cat",
            "breed": "new breed",
            "sex": "male",
            "birthdate": "2019-01-02",
            "notes": "updated note",
        },
    )

    assert updated.status_code == 200
    body = updated.json()
    assert body["id"] == pet_id
    assert body["tutor_id"] == tutor_id
    assert body["name"] == "Updated Pet"
    assert body["species"] == "cat"
    assert body["breed"] == "new breed"
    assert body["sex"] == "male"
    assert body["birthdate"] == "2019-01-02"
    assert body["notes"] == "updated note"
    assert body["is_active"] is True
    db.expire_all()
    stored = db.get(Pet, pet_id)
    assert stored.name == "Updated Pet"
    assert stored.species == "cat"
    assert stored.breed == "new breed"
    assert stored.sex == "male"
    assert stored.notes == "updated note"
    assert stored.tenant_id == user.tenant_id
    assert stored.tutor_id == tutor_id


def test_create_pet_returns_403_when_missing_manage_scope(
    client, db, make_staff
) -> None:
    _, headers = _headers(client, make_staff, "Veterinário")
    _, manager = _headers(client, make_staff, "Recepcionista")
    tutor_id = _create_tutor(client, manager)
    created = client.post("/v1/pets/", headers=manager, json=_pet_payload(tutor_id))
    assert created.status_code == 201
    pet_id = created.json()["id"]
    original_name = created.json()["name"]
    before = _pet_count(db)

    denied_create = client.post(
        "/v1/pets/", headers=headers, json=_pet_payload(tutor_id, name="Denied Pet")
    )
    denied_update = client.patch(
        f"/v1/pets/{pet_id}", headers=headers, json={"name": "Should Not Stick"}
    )

    assert denied_create.status_code == 403
    assert denied_update.status_code == 403
    db.expire_all()
    assert _pet_count(db) == before
    assert db.get(Pet, pet_id).name == original_name
    assert db.scalar(select(Pet).where(Pet.name == "Denied Pet")) is None


def test_list_pets_returns_403_when_missing_read_scope(client, make_staff) -> None:
    user, _ = make_staff("Veterinário")
    token, _ = create_access_token(user.id, user.tenant_id, [Scopes.STAFF_READ])
    headers = bearer(token)
    created_by = create_access_token(
        user.id,
        user.tenant_id,
        [Scopes.TUTOR_MANAGE, Scopes.PET_READ, Scopes.PET_MANAGE],
    )[0]
    tutor = client.post(
        "/v1/tutors/",
        headers=bearer(created_by),
        json=_tutor_payload(),
    )
    assert tutor.status_code == 201
    created = client.post(
        "/v1/pets/",
        headers=bearer(created_by),
        json=_pet_payload(tutor.json()["id"]),
    )
    assert created.status_code == 201

    listing = client.get(f"/v1/pets/?tutor_id={tutor.json()['id']}", headers=headers)
    fetched = client.get(f"/v1/pets/{created.json()['id']}", headers=headers)

    assert listing.status_code == 403
    assert fetched.status_code == 403


def test_create_pet_returns_400_when_tutor_id_missing(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    before = _pet_count(db)

    response = client.post(
        "/v1/pets/",
        headers=headers,
        json={"name": "Orphan", "species": "dog"},
    )

    assert response.status_code == 400
    db.expire_all()
    assert _pet_count(db) == before
    assert db.scalar(select(Pet).where(Pet.name == "Orphan")) is None


def test_create_pet_returns_409_when_tutor_inactive(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    tutor_id = _create_tutor(client, headers)
    db.expire_all()
    tutor = db.get(Tutor, tutor_id)
    tutor.is_active = False
    db.commit()
    before = _pet_count(db)

    response = client.post(
        "/v1/pets/",
        headers=headers,
        json=_pet_payload(tutor_id, name="Inactive Tutor Pet"),
    )

    assert response.status_code == 409
    db.expire_all()
    assert _pet_count(db) == before
    assert db.scalar(select(Pet).where(Pet.name == "Inactive Tutor Pet")) is None


def test_deactivate_pet_sets_inactive_when_manage_scope(
    client, db, make_staff, make_tenant
) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    _, reader = _headers(client, make_staff, "Veterinário")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    tutor_id = _create_tutor(client, headers)
    foreign_tutor_id = _create_tutor(client, other_headers)
    created = client.post("/v1/pets/", headers=headers, json=_pet_payload(tutor_id))
    assert created.status_code == 201
    pet_id = created.json()["id"]
    foreign = client.post(
        "/v1/pets/", headers=other_headers, json=_pet_payload(foreign_tutor_id)
    )
    assert foreign.status_code == 201
    foreign_id = foreign.json()["id"]
    before = _pet_count(db)

    denied = client.delete(f"/v1/pets/{pet_id}", headers=reader)
    assert denied.status_code == 403
    db.expire_all()
    assert db.get(Pet, pet_id).is_active is True
    still_listed = client.get(f"/v1/pets/?tutor_id={tutor_id}", headers=headers)
    assert still_listed.json()["count"] == 1

    response = client.delete(f"/v1/pets/{pet_id}", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == PET_FIELDS
    assert body["id"] == pet_id
    assert body["tutor_id"] == tutor_id
    assert body["is_active"] is False
    db.expire_all()
    stored = db.get(Pet, pet_id)
    assert stored is not None
    assert stored.is_active is False
    assert _pet_count(db) == before

    hidden = client.get(f"/v1/pets/?tutor_id={tutor_id}", headers=headers)
    shown = client.get(
        f"/v1/pets/?tutor_id={tutor_id}&include_inactive=true", headers=headers
    )
    assert hidden.status_code == 200
    assert hidden.json()["count"] == 0
    assert hidden.json()["results"] == []
    assert shown.status_code == 200
    assert shown.json()["count"] == 1
    assert shown.json()["results"][0]["id"] == pet_id
    assert shown.json()["results"][0]["is_active"] is False

    fetched = client.get(f"/v1/pets/{pet_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["is_active"] is False

    cross = client.delete(f"/v1/pets/{foreign_id}", headers=headers)
    assert cross.status_code == 404
    db.expire_all()
    assert db.get(Pet, foreign_id).is_active is True


def test_reactivate_pet_sets_active_when_manage_scope(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    _, reader = _headers(client, make_staff, "Veterinário")
    tutor_id = _create_tutor(client, headers)
    created = client.post(
        "/v1/pets/", headers=headers, json=_pet_payload(tutor_id, name="Returns")
    )
    pet_id = created.json()["id"]
    assert client.delete(f"/v1/pets/{pet_id}", headers=headers).status_code == 200

    denied = client.patch(f"/v1/pets/{pet_id}/activate", headers=reader)
    assert denied.status_code == 403
    db.expire_all()
    assert db.get(Pet, pet_id).is_active is False
    still_hidden = client.get(f"/v1/pets/?tutor_id={tutor_id}", headers=headers)
    assert still_hidden.json()["count"] == 0

    response = client.patch(f"/v1/pets/{pet_id}/activate", headers=headers)
    assert response.status_code == 200
    assert set(response.json()) == PET_FIELDS
    assert response.json()["id"] == pet_id
    assert response.json()["tutor_id"] == tutor_id
    assert response.json()["is_active"] is True
    db.expire_all()
    stored = db.get(Pet, pet_id)
    assert stored is not None
    assert stored.is_active is True
    listed = client.get(f"/v1/pets/?tutor_id={tutor_id}", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["count"] == 1
    assert listed.json()["results"][0]["id"] == pet_id
    assert listed.json()["results"][0]["is_active"] is True
