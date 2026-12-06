import uuid

from sqlalchemy import func, select

from main.auth.deps import Scopes
from main.auth.security import create_access_token
from main.models import Tutor
from tests.conftest import bearer, login

TUTOR_FIELDS = {"id", "name", "phone", "email", "notes", "is_active", "created_at"}


def _headers(client, make_staff, group_name="Reception", tenant=None):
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


def _tenant_count(db, tenant_id):
    return db.scalar(
        select(func.count()).select_from(Tutor).where(Tutor.tenant_id == tenant_id)
    )


def test_create_tutor_returns_201_when_manage_scope(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Reception")
    raw_name = f"Tutor {uuid.uuid4().hex[:8]}"
    raw_phone = f"119{uuid.uuid4().hex[:8]}"

    response = client.post(
        "/v1/tutors/",
        headers=headers,
        json={
            "name": f"  {raw_name}  ",
            "phone": f"  {raw_phone}  ",
            "email": "tutor@example.com",
            "notes": "walk-in",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert set(body) == TUTOR_FIELDS
    assert body["name"] == raw_name
    assert body["phone"] == raw_phone
    assert body["email"] == "tutor@example.com"
    assert body["notes"] == "walk-in"
    assert body["is_active"] is True
    assert body["created_at"]
    db.expire_all()
    stored = db.get(Tutor, body["id"])
    assert stored is not None
    assert stored.tenant_id == user.tenant_id
    assert stored.name == raw_name
    assert stored.phone == raw_phone
    assert stored.is_active is True


def test_create_tutor_returns_422_when_name_or_phone_blank(
    client, db, make_staff
) -> None:
    user, headers = _headers(client, make_staff, "Reception")
    before = _tenant_count(db, user.tenant_id)
    created = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    assert created.status_code == 201
    tutor_id = created.json()["id"]
    original_name = created.json()["name"]
    original_phone = created.json()["phone"]

    rejected = [
        {"name": "   ", "phone": "11900001111"},
        {"name": "Kept Name", "phone": "   "},
        {"name": "Kept Name"},
        {"phone": "11900001111"},
        {"name": "", "phone": ""},
    ]
    for payload in rejected:
        response = client.post("/v1/tutors/", headers=headers, json=payload)
        assert response.status_code in (400, 422)

    blank_name = client.patch(
        f"/v1/tutors/{tutor_id}", headers=headers, json={"name": "   "}
    )
    blank_phone = client.patch(
        f"/v1/tutors/{tutor_id}", headers=headers, json={"phone": " \t "}
    )
    assert blank_name.status_code in (400, 422)
    assert blank_phone.status_code in (400, 422)

    db.expire_all()
    stored = db.get(Tutor, tutor_id)
    assert stored.name == original_name
    assert stored.phone == original_phone
    assert _tenant_count(db, user.tenant_id) == before + 1


def test_list_tutors_returns_only_caller_tenant(
    client, db, make_staff, make_tenant
) -> None:
    user, headers = _headers(client, make_staff, "Reception")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    mine = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    theirs = client.post("/v1/tutors/", headers=other_headers, json=_tutor_payload())
    assert mine.status_code == 201
    assert theirs.status_code == 201

    listed = client.get("/v1/tutors/?limit=100", headers=headers)

    assert listed.status_code == 200
    body = listed.json()
    assert set(body) == {"count", "next", "previous", "results"}
    db.expire_all()
    tenant_count = _tenant_count(db, user.tenant_id)
    assert body["count"] == tenant_count
    assert tenant_count >= 2
    ids = {row["id"] for row in body["results"]}
    assert mine.json()["id"] in ids
    assert theirs.json()["id"] not in ids
    assert all(db.get(Tutor, tutor_id).tenant_id == user.tenant_id for tutor_id in ids)
    assert "Test Owner" in {row["name"] for row in body["results"]} or body[
        "count"
    ] > len(body["results"])


def test_get_tutor_returns_200_when_in_tenant(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Reception")
    created = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    tutor_id = created.json()["id"]

    found = client.get(f"/v1/tutors/{tutor_id}", headers=headers)

    assert found.status_code == 200
    assert found.json()["id"] == tutor_id
    assert found.json()["name"] == created.json()["name"]
    assert found.json()["phone"] == created.json()["phone"]
    assert set(found.json()) == TUTOR_FIELDS


def test_get_tutor_returns_404_when_other_tenant(
    client, db, make_staff, make_tenant
) -> None:
    _, headers = _headers(client, make_staff, "Reception")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    theirs = client.post("/v1/tutors/", headers=other_headers, json=_tutor_payload())
    assert theirs.status_code == 201

    foreign = client.get(f"/v1/tutors/{theirs.json()['id']}", headers=headers)
    missing = client.get("/v1/tutors/999999999", headers=headers)

    assert foreign.status_code == 404
    assert missing.status_code == 404


def test_update_tutor_persists_when_manage_scope(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Reception")
    created = client.post(
        "/v1/tutors/",
        headers=headers,
        json=_tutor_payload(email="old@example.com", notes="old"),
    )
    tutor_id = created.json()["id"]

    updated = client.patch(
        f"/v1/tutors/{tutor_id}",
        headers=headers,
        json={
            "name": "Updated Tutor",
            "phone": "11888777666",
            "email": "new@example.com",
            "notes": "updated note",
        },
    )

    assert updated.status_code == 200
    body = updated.json()
    assert body["id"] == tutor_id
    assert body["name"] == "Updated Tutor"
    assert body["phone"] == "11888777666"
    assert body["email"] == "new@example.com"
    assert body["notes"] == "updated note"
    assert body["is_active"] is True
    db.expire_all()
    stored = db.get(Tutor, tutor_id)
    assert stored.name == "Updated Tutor"
    assert stored.phone == "11888777666"
    assert stored.email == "new@example.com"
    assert stored.notes == "updated note"
    assert stored.tenant_id == user.tenant_id


def test_list_tutors_returns_403_when_missing_read_scope(client, make_staff) -> None:
    user, _ = make_staff("Clinician")
    token, _ = create_access_token(user.id, user.tenant_id, [Scopes.STAFF_READ])
    headers = bearer(token)
    created_by = create_access_token(
        user.id, user.tenant_id, [Scopes.TUTOR_READ, Scopes.TUTOR_MANAGE]
    )[0]
    created = client.post(
        "/v1/tutors/",
        headers=bearer(created_by),
        json=_tutor_payload(),
    )
    assert created.status_code == 201

    listing = client.get("/v1/tutors/", headers=headers)
    fetched = client.get(f"/v1/tutors/{created.json()['id']}", headers=headers)

    assert listing.status_code == 403
    assert fetched.status_code == 403


def test_create_tutor_returns_403_when_missing_manage_scope(
    client, db, make_staff
) -> None:
    _, headers = _headers(client, make_staff, "Clinician")
    _, manager = _headers(client, make_staff, "Reception")
    created = client.post("/v1/tutors/", headers=manager, json=_tutor_payload())
    assert created.status_code == 201
    tutor_id = created.json()["id"]
    original_name = created.json()["name"]

    denied_create = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    denied_update = client.patch(
        f"/v1/tutors/{tutor_id}", headers=headers, json={"name": "Should Not Stick"}
    )

    assert denied_create.status_code == 403
    assert denied_update.status_code == 403
    db.expire_all()
    assert db.get(Tutor, tutor_id).name == original_name


def test_list_tutors_returns_401_when_no_token(client) -> None:
    assert client.get("/v1/tutors/").status_code == 401
    assert client.post("/v1/tutors/", json=_tutor_payload()).status_code == 401
    assert client.get("/v1/tutors/1").status_code == 401
    assert client.patch("/v1/tutors/1", json={"name": "Nope"}).status_code == 401


def test_list_tutors_filters_by_q_on_name_or_phone(client, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Reception")
    suffix = uuid.uuid4().hex[:8]
    by_name = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": f"Zxq{suffix} Silva", "phone": f"1100{suffix}"},
    )
    by_phone = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": f"Other {suffix}", "phone": f"5577{suffix}"},
    )
    assert by_name.status_code == 201
    assert by_phone.status_code == 201

    named = client.get(f"/v1/tutors/?q=zxq{suffix}", headers=headers)
    phoned = client.get(f"/v1/tutors/?q=5577{suffix}", headers=headers)

    assert named.status_code == 200
    assert phoned.status_code == 200
    named_body = named.json()
    phoned_body = phoned.json()
    assert set(named_body) == {"count", "next", "previous", "results"}
    assert named_body["count"] == 1
    assert {row["id"] for row in named_body["results"]} == {by_name.json()["id"]}
    assert phoned_body["count"] == 1
    assert {row["id"] for row in phoned_body["results"]} == {by_phone.json()["id"]}


def test_list_tutors_ignores_empty_q(client, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Reception")
    omitted = client.get("/v1/tutors/?limit=100", headers=headers)
    empty = client.get("/v1/tutors/?limit=100&q=", headers=headers)

    assert omitted.status_code == 200
    assert empty.status_code == 200
    assert omitted.json()["count"] == empty.json()["count"]
    assert omitted.json()["count"] >= 1
    assert {row["id"] for row in omitted.json()["results"]} == {
        row["id"] for row in empty.json()["results"]
    }


def test_tutor_response_excludes_crm_fields(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Reception")
    phone = f"119{uuid.uuid4().hex[:8]}"
    rejected = client.post(
        "/v1/tutors/",
        headers=headers,
        json={
            "name": "CRM Tutor",
            "phone": phone,
            "status": "lead",
            "origin": "whatsapp",
        },
    )
    assert rejected.status_code in (400, 422)
    db.expire_all()
    assert db.scalar(select(Tutor).where(Tutor.phone == phone)) is None

    created = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    assert created.status_code == 201
    body = created.json()
    assert "status" not in body
    assert "origin" not in body
    assert "tenant_id" not in body
    assert set(body) == TUTOR_FIELDS
    fetched = client.get(f"/v1/tutors/{body['id']}", headers=headers)
    assert set(fetched.json()) == TUTOR_FIELDS
