import uuid

from sqlalchemy import func, select

from main.auth.deps import Scopes
from main.auth.security import create_access_token
from main.models import Tutor
from tests.conftest import bearer, login

TUTOR_FIELDS = {"id", "name", "phone", "email", "notes", "is_active", "created_at"}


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


def _tenant_count(db, tenant_id):
    return db.scalar(
        select(func.count())
        .select_from(Tutor)
        .where(Tutor.tenant_id == tenant_id, Tutor.is_active.is_(True))
    )


def test_create_tutor_returns_201_when_manage_scope(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Recepcionista")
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
    user, headers = _headers(client, make_staff, "Recepcionista")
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
    user, headers = _headers(client, make_staff, "Recepcionista")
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
    _, headers = _headers(client, make_staff, "Recepcionista")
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
    _, headers = _headers(client, make_staff, "Recepcionista")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    theirs = client.post("/v1/tutors/", headers=other_headers, json=_tutor_payload())
    assert theirs.status_code == 201

    foreign = client.get(f"/v1/tutors/{theirs.json()['id']}", headers=headers)
    missing = client.get("/v1/tutors/999999999", headers=headers)

    assert foreign.status_code == 404
    assert missing.status_code == 404


def test_update_tutor_persists_when_manage_scope(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Recepcionista")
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
    user, _ = make_staff("Veterinário")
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
    _, headers = _headers(client, make_staff, "Veterinário")
    _, manager = _headers(client, make_staff, "Recepcionista")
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
    _, headers = _headers(client, make_staff, "Recepcionista")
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
    by_percent = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": f"Pct{suffix}%Mark", "phone": f"9900{suffix}"},
    )
    assert by_name.status_code == 201
    assert by_phone.status_code == 201
    assert by_percent.status_code == 201

    named = client.get(f"/v1/tutors/?q=zxq{suffix}", headers=headers)
    phoned = client.get(f"/v1/tutors/?q=5577{suffix}", headers=headers)
    middle = client.get("/v1/tutors/", headers=headers, params={"q": f"q{suffix} sil"})
    literal_percent = client.get("/v1/tutors/", headers=headers, params={"q": "%"})

    assert named.status_code == 200
    assert phoned.status_code == 200
    assert middle.status_code == 200
    assert literal_percent.status_code == 200
    named_body = named.json()
    phoned_body = phoned.json()
    middle_body = middle.json()
    assert set(named_body) == {"count", "next", "previous", "results"}
    assert named_body["count"] == 1
    assert {row["id"] for row in named_body["results"]} == {by_name.json()["id"]}
    assert phoned_body["count"] == 1
    assert {row["id"] for row in phoned_body["results"]} == {by_phone.json()["id"]}
    assert middle_body["count"] == 1
    assert {row["id"] for row in middle_body["results"]} == {by_name.json()["id"]}
    percent_ids = {row["id"] for row in literal_percent.json()["results"]}
    assert by_name.json()["id"] not in percent_ids
    assert by_phone.json()["id"] not in percent_ids
    assert by_percent.json()["id"] in percent_ids


def test_list_tutors_ignores_empty_q(client, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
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
    _, headers = _headers(client, make_staff, "Recepcionista")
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


def test_deactivate_tutor_sets_inactive_when_manage_scope(
    client, db, make_staff, make_tenant
) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    _, reader = _headers(client, make_staff, "Veterinário")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    created = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    assert created.status_code == 201
    tutor_id = created.json()["id"]
    foreign = client.post("/v1/tutors/", headers=other_headers, json=_tutor_payload())
    assert foreign.status_code == 201
    foreign_id = foreign.json()["id"]

    denied = client.delete(f"/v1/tutors/{tutor_id}", headers=reader)
    assert denied.status_code == 403
    db.expire_all()
    assert db.get(Tutor, tutor_id).is_active is True

    response = client.delete(f"/v1/tutors/{tutor_id}", headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert set(body) == TUTOR_FIELDS
    assert body["id"] == tutor_id
    assert body["is_active"] is False
    db.expire_all()
    stored = db.get(Tutor, tutor_id)
    assert stored is not None
    assert stored.is_active is False

    fetched = client.get(f"/v1/tutors/{tutor_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["is_active"] is False

    cross = client.delete(f"/v1/tutors/{foreign_id}", headers=headers)
    assert cross.status_code == 404
    db.expire_all()
    assert db.get(Tutor, foreign_id).is_active is True


def test_list_tutors_excludes_inactive_by_default(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Recepcionista")
    suffix = uuid.uuid4().hex[:8]
    created = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": f"Inactive {suffix}", "phone": f"4411{suffix}"},
    )
    assert created.status_code == 201
    tutor_id = created.json()["id"]
    visible = client.get(f"/v1/tutors/?q={suffix}", headers=headers)
    assert visible.status_code == 200
    assert {row["id"] for row in visible.json()["results"]} == {tutor_id}

    deleted = client.delete(f"/v1/tutors/{tutor_id}", headers=headers)
    assert deleted.status_code == 200

    hidden = client.get(f"/v1/tutors/?q={suffix}", headers=headers)
    shown = client.get(f"/v1/tutors/?q={suffix}&include_inactive=true", headers=headers)
    assert hidden.status_code == 200
    assert hidden.json()["count"] == 0
    assert hidden.json()["results"] == []
    assert shown.status_code == 200
    assert shown.json()["count"] == 1
    assert shown.json()["results"][0]["id"] == tutor_id
    assert shown.json()["results"][0]["is_active"] is False

    db.expire_all()
    active = db.scalar(
        select(func.count())
        .select_from(Tutor)
        .where(Tutor.tenant_id == user.tenant_id, Tutor.is_active.is_(True))
    )
    listed = client.get("/v1/tutors/?limit=100", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["count"] == active
    assert tutor_id not in {row["id"] for row in listed.json()["results"]}


def test_reactivate_tutor_sets_active_when_manage_scope(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    _, reader = _headers(client, make_staff, "Veterinário")
    suffix = uuid.uuid4().hex[:8]
    created = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": f"Reactivate {suffix}", "phone": f"5522{suffix}"},
    )
    tutor_id = created.json()["id"]
    assert client.delete(f"/v1/tutors/{tutor_id}", headers=headers).status_code == 200

    denied = client.patch(f"/v1/tutors/{tutor_id}/activate", headers=reader)
    assert denied.status_code == 403
    db.expire_all()
    assert db.get(Tutor, tutor_id).is_active is False

    response = client.patch(f"/v1/tutors/{tutor_id}/activate", headers=headers)
    assert response.status_code == 200
    assert set(response.json()) == TUTOR_FIELDS
    assert response.json()["id"] == tutor_id
    assert response.json()["is_active"] is True
    db.expire_all()
    assert db.get(Tutor, tutor_id).is_active is True
    listed = client.get(f"/v1/tutors/?q={suffix}", headers=headers)
    assert listed.json()["count"] == 1
    assert listed.json()["results"][0]["is_active"] is True


def test_delete_tutor_soft_deactivates_not_hard_delete(client, db, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Recepcionista")
    created = client.post("/v1/tutors/", headers=headers, json=_tutor_payload())
    tutor_id = created.json()["id"]
    before = db.scalar(select(func.count()).select_from(Tutor))

    response = client.delete(f"/v1/tutors/{tutor_id}", headers=headers)

    assert response.status_code == 200
    assert response.json()["is_active"] is False
    db.expire_all()
    assert db.scalar(select(func.count()).select_from(Tutor)) == before
    stored = db.get(Tutor, tutor_id)
    assert stored is not None
    assert stored.is_active is False
    fetched = client.get(f"/v1/tutors/{tutor_id}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["id"] == tutor_id


def test_create_tutor_allows_duplicate_phone_in_tenant(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff, "Recepcionista")
    phone = f"77{uuid.uuid4().hex[:10]}"
    first = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": "Shared Phone A", "phone": phone},
    )
    second = client.post(
        "/v1/tutors/",
        headers=headers,
        json={"name": "Shared Phone B", "phone": phone},
    )

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]
    assert first.json()["phone"] == phone
    assert second.json()["phone"] == phone
    db.expire_all()
    rows = list(db.scalars(select(Tutor).where(Tutor.phone == phone)))
    assert len(rows) == 2
    assert {row.tenant_id for row in rows} == {user.tenant_id}
    found = client.get(f"/v1/tutors/?q={phone}", headers=headers)
    assert found.status_code == 200
    assert found.json()["count"] == 2
    assert {row["id"] for row in found.json()["results"]} == {
        first.json()["id"],
        second.json()["id"],
    }
