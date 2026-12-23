import uuid
from datetime import date, time, timedelta

from sqlalchemy import select

from main.crm import clock
from main.crm.lifecycle import shift_calendar
from main.models import AgendaAppointment, Origin, Tutor, VisitTypeStatus
from tests.conftest import bearer, login

TODAY = date(2026, 6, 15)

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


def _headers(client, make_staff, group_name="Recepcionista", tenant=None):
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
    _user, headers = _headers(client, make_staff, "Veterinário")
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


def _freeze(monkeypatch) -> None:
    monkeypatch.setattr(clock, "today", lambda: TODAY)


def _pet(client, headers, tutor_id: int) -> dict:
    response = client.post(
        "/v1/pets/",
        headers=headers,
        json={"tutor_id": tutor_id, "name": "Rex", "species": "dog"},
    )
    assert response.status_code == 201
    return response.json()


def _status(client, db, headers) -> tuple[int, int]:
    created = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={"name": f"type {uuid.uuid4().hex[:6]}", "statuses": ["booked"]},
    )
    assert created.status_code == 201
    db.expire_all()
    row = db.scalar(
        select(VisitTypeStatus).where(
            VisitTypeStatus.visit_type_id == created.json()["id"]
        )
    )
    return created.json()["id"], row.id


def _visit(
    db,
    user,
    tutor_id: int,
    pet_id: int,
    visit_type_id: int,
    status_id: int,
    on: date,
    schedule_set: str = "done",
) -> None:
    db.add(
        AgendaAppointment(
            tenant_id=user.tenant_id,
            visit_type_id=visit_type_id,
            visit_type_status_id=status_id,
            professional_id=user.id,
            tutor_id=tutor_id,
            pet_id=pet_id,
            appointment_date=on,
            start_time=time(9, 0),
            duration_minutes=30,
            schedule_set=schedule_set,
        )
    )
    db.commit()


def _client_ids(client, headers, lifecycle: str, **params) -> set[int]:
    response = client.get(
        "/v1/crm/clients/",
        headers=headers,
        params={"lifecycle": lifecycle, "limit": 100, **params},
    )
    assert response.status_code == 200, response.text
    return {row["id"] for row in response.json()["results"]}


def test_list_lifecycle_labels_returns_observed_set_when_read_scope(
    client, make_staff
) -> None:
    _user, headers = _headers(client, make_staff)
    response = client.get("/v1/crm/lifecycle-labels", headers=headers)
    assert response.status_code == 200
    assert response.json() == [
        "active clients",
        "returned less than 1 month",
        "no return 1 to 3 months",
        "3 to 6 months",
        "6 months to 1 year",
        "needs attention",
        "1 to 2 years",
        "2 to 3 years",
        "abandoned",
        "3 to 5 years",
        "more than 5 years",
        "archived",
    ]


def test_list_lifecycle_labels_includes_formula_less_labels_when_read_scope(
    client, make_staff
) -> None:
    _user, headers = _headers(client, make_staff)
    labels = client.get("/v1/crm/lifecycle-labels", headers=headers).json()
    assert "active clients" in labels
    assert "needs attention" in labels
    assert "abandoned" in labels


def _band_client(client, db, make_staff, on: date):
    user, headers = _headers(client, make_staff)
    tutor = _tutor(client, headers)
    pet = _pet(client, headers, tutor["id"])
    visit_type_id, status_id = _status(client, db, headers)
    _visit(db, user, tutor["id"], pet["id"], visit_type_id, status_id, on)
    return user, headers, tutor


def test_list_clients_returns_recent_visit_when_lifecycle_is_under_one_month(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    _user, headers, tutor = _band_client(client, db, make_staff, date(2026, 6, 1))
    assert tutor["id"] in _client_ids(client, headers, "returned less than 1 month")


def test_list_clients_returns_visit_when_lifecycle_is_one_to_three_months(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    user, headers = _headers(client, make_staff)
    visit_type_id, status_id = _status(client, db, headers)
    one_month = shift_calendar(TODAY, months=-1)
    three_months = shift_calendar(TODAY, months=-3)

    def client_on(on: date) -> dict:
        tutor = _tutor(client, headers)
        pet = _pet(client, headers, tutor["id"])
        _visit(db, user, tutor["id"], pet["id"], visit_type_id, status_id, on)
        return tutor

    middle = client_on(shift_calendar(TODAY, months=-2))
    newer_edge = client_on(one_month)
    older_edge = client_on(three_months)
    still_inside = client_on(three_months + timedelta(days=1))
    band = _client_ids(client, headers, "no return 1 to 3 months")
    recent = _client_ids(client, headers, "returned less than 1 month")
    older_band = _client_ids(client, headers, "3 to 6 months")

    assert middle["id"] in band
    assert middle["id"] not in recent
    assert newer_edge["id"] in band
    assert newer_edge["id"] not in recent
    assert still_inside["id"] in band
    assert still_inside["id"] not in older_band
    assert older_edge["id"] not in band
    assert older_edge["id"] in older_band


def test_list_clients_returns_visit_when_lifecycle_is_three_to_six_months(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    on = shift_calendar(TODAY, months=-3)
    _user, headers, tutor = _band_client(client, db, make_staff, on)
    assert tutor["id"] in _client_ids(client, headers, "3 to 6 months")
    assert tutor["id"] not in _client_ids(client, headers, "no return 1 to 3 months")


def test_list_clients_returns_visit_when_lifecycle_is_six_months_to_one_year(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    on = shift_calendar(TODAY, months=-6)
    _user, headers, tutor = _band_client(client, db, make_staff, on)
    assert tutor["id"] in _client_ids(client, headers, "6 months to 1 year")


def test_list_clients_returns_visit_when_lifecycle_is_one_to_two_years(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    on = shift_calendar(TODAY, years=-1)
    _user, headers, tutor = _band_client(client, db, make_staff, on)
    assert tutor["id"] in _client_ids(client, headers, "1 to 2 years")


def test_list_clients_returns_visit_when_lifecycle_is_two_to_three_years(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    on = shift_calendar(TODAY, years=-2)
    _user, headers, tutor = _band_client(client, db, make_staff, on)
    assert tutor["id"] in _client_ids(client, headers, "2 to 3 years")


def test_list_clients_returns_visit_when_lifecycle_is_three_to_five_years(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    on = shift_calendar(TODAY, years=-3)
    _user, headers, tutor = _band_client(client, db, make_staff, on)
    assert tutor["id"] in _client_ids(client, headers, "3 to 5 years")


def test_list_clients_returns_visit_when_lifecycle_is_more_than_five_years(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    on = shift_calendar(TODAY, years=-5)
    _user, headers, tutor = _band_client(client, db, make_staff, on)
    assert tutor["id"] in _client_ids(client, headers, "more than 5 years")


def test_list_clients_places_exact_month_when_visit_is_one_calendar_month_ago(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    on = shift_calendar(TODAY, months=-1)
    _user, headers, tutor = _band_client(client, db, make_staff, on)
    assert tutor["id"] in _client_ids(client, headers, "no return 1 to 3 months")
    assert tutor["id"] not in _client_ids(client, headers, "returned less than 1 month")


def test_list_clients_returns_archived_when_lifecycle_is_archived(
    client, db, make_staff
) -> None:
    _user, headers = _headers(client, make_staff)
    tutor = _tutor(client, headers)
    stored = db.get(Tutor, tutor["id"])
    stored.is_archived = True
    db.commit()
    assert tutor["id"] in _client_ids(client, headers, "archived")


def test_list_clients_omits_archived_when_lifecycle_is_under_one_month(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    _user, headers, tutor = _band_client(client, db, make_staff, date(2026, 6, 14))
    stored = db.get(Tutor, tutor["id"])
    stored.is_archived = True
    db.commit()
    assert tutor["id"] not in _client_ids(client, headers, "returned less than 1 month")
    assert tutor["id"] in _client_ids(client, headers, "archived")


def test_list_clients_omits_client_when_no_completed_visit(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    user, headers = _headers(client, make_staff)
    bare = _tutor(client, headers)
    upcoming = _tutor(client, headers)
    pet = _pet(client, headers, upcoming["id"])
    visit_type_id, status_id = _status(client, db, headers)
    _visit(
        db,
        user,
        upcoming["id"],
        pet["id"],
        visit_type_id,
        status_id,
        date(2026, 6, 1),
        schedule_set="upcoming",
    )
    ranged = (
        "returned less than 1 month",
        "no return 1 to 3 months",
        "3 to 6 months",
        "6 months to 1 year",
        "1 to 2 years",
        "2 to 3 years",
        "3 to 5 years",
        "more than 5 years",
    )
    for label in ranged:
        ids = _client_ids(client, headers, label)
        assert bare["id"] not in ids
        assert upcoming["id"] not in ids


def test_list_clients_returns_401_when_no_token(client) -> None:
    response = client.get("/v1/crm/clients/", params={"lifecycle": "archived"})
    assert response.status_code == 401


def test_list_clients_returns_403_when_missing_read_scope(
    client, make_staff, make_tenant
) -> None:
    _user, headers = _headers(client, make_staff, "Reception", tenant=make_tenant())
    response = client.get(
        "/v1/crm/clients/", headers=headers, params={"lifecycle": "archived"}
    )
    assert response.status_code == 403


def test_list_clients_applies_lifecycle_in_api_when_query_sent(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    user, headers = _headers(client, make_staff)
    recent = _tutor(client, headers)
    older = _tutor(client, headers)
    visit_type_id, status_id = _status(client, db, headers)
    for tutor, on in (
        (recent, date(2026, 6, 1)),
        (older, shift_calendar(TODAY, years=-5)),
    ):
        pet = _pet(client, headers, tutor["id"])
        _visit(db, user, tutor["id"], pet["id"], visit_type_id, status_id, on)
    recent_ids = _client_ids(client, headers, "returned less than 1 month")
    old_ids = _client_ids(client, headers, "more than 5 years")
    assert recent["id"] in recent_ids and older["id"] not in recent_ids
    assert older["id"] in old_ids and recent["id"] not in old_ids


def test_list_clients_returns_empty_when_formula_less_label_selected(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    _user, headers, _tutor_row = _band_client(client, db, make_staff, date(2026, 6, 1))
    for label in ("active clients", "needs attention", "abandoned"):
        response = client.get(
            "/v1/crm/clients/",
            headers=headers,
            params={"lifecycle": label, "limit": 100},
        )
        assert response.status_code == 200
        assert response.json()["count"] == 0
        assert response.json()["results"] == []


def test_list_clients_returns_intersection_when_origin_and_lifecycle_set(
    client, db, make_staff, monkeypatch
) -> None:
    _freeze(monkeypatch)
    user, headers = _headers(client, make_staff)
    origin = client.post(
        "/v1/crm/origins/",
        headers=headers,
        json={"name": f"fair {uuid.uuid4().hex[:6]}"},
    ).json()
    chosen = _tutor(client, headers)
    other = _tutor(client, headers)
    outside = _tutor(client, headers)
    for tutor in (chosen, outside):
        assigned = client.put(
            f"/v1/crm/clients/{tutor['id']}/origin",
            headers=headers,
            json={"origin_id": origin["id"]},
        )
        assert assigned.status_code == 200
    visit_type_id, status_id = _status(client, db, headers)
    for tutor, on in (
        (chosen, date(2026, 6, 1)),
        (other, date(2026, 6, 1)),
        (outside, shift_calendar(TODAY, years=-5)),
    ):
        pet = _pet(client, headers, tutor["id"])
        _visit(db, user, tutor["id"], pet["id"], visit_type_id, status_id, on)
    ids = _client_ids(
        client, headers, "returned less than 1 month", origin_id=origin["id"]
    )
    assert chosen["id"] in ids
    assert other["id"] not in ids
    assert outside["id"] not in ids
    aged = _client_ids(client, headers, "more than 5 years", origin_id=origin["id"])
    assert outside["id"] in aged
    assert chosen["id"] not in aged
