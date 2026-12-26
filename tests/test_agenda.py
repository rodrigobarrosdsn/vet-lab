import uuid
from datetime import date, timedelta

from sqlalchemy import func, select

from main.models import (
    AgendaAppointment,
    AgendaSetting,
    Pet,
    ShiftMonthConfirmation,
    VisitType,
    VisitTypeStatus,
)
from tests.conftest import bearer, login

OBSERVED_NAMES = {
    "surgical evaluation",
    "bath and groom",
    "surgery",
    "dermatology",
    "endocrinology",
    "generic",
    "dentistry",
    "ophthalmology",
    "hospitalization",
    "return",
    "vaccination",
}


def _headers(client, make_staff, group_name="Recepcionista", tenant=None):
    user, password = make_staff(group_name, tenant=tenant)
    slug = tenant.slug if tenant is not None else "megavet"
    token = login(client, user.email, password, tenant_slug=slug).json()["access_token"]
    return user, bearer(token)


def _visit_type_count(db, tenant_id):
    return db.scalar(
        select(func.count())
        .select_from(VisitType)
        .where(VisitType.tenant_id == tenant_id)
    )


def test_create_visit_type_returns_201_when_name_present(
    client, db, make_staff
) -> None:
    user, headers = _headers(client, make_staff)
    response = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={
            "name": "  return visit  ",
            "agenda_flow": "check-in",
            "attendance_model": "by appointment",
            "areas": ["Clinic", "Pet shop"],
            "statuses": ["booked"],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "return visit"
    assert body["agenda_flow"] == "check-in"
    assert body["attendance_model"] == "by appointment"
    assert body["areas"] == ["Clinic", "Pet shop"]
    assert body["statuses"] == ["booked"]
    db.expire_all()
    stored = db.get(VisitType, body["id"])
    assert stored is not None
    assert stored.tenant_id == user.tenant_id
    assert stored.name == "return visit"
    assert stored.agenda_flow == "check-in"
    assert stored.attendance_model == "by appointment"


def test_create_visit_type_returns_422_when_name_blank(client, db, make_staff) -> None:
    user, headers = _headers(client, make_staff)
    before = _visit_type_count(db, user.tenant_id)

    response = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={"name": "   "},
    )

    assert response.status_code == 422
    db.expire_all()
    assert _visit_type_count(db, user.tenant_id) == before


def test_create_visit_type_stores_row_when_name_is_return(client, make_staff) -> None:
    _, headers = _headers(client, make_staff)
    response = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={"name": "return", "statuses": ["booked"]},
    )

    assert response.status_code == 201
    assert response.json()["name"] == "return"
    assert response.json()["statuses"] == ["booked"]


def test_create_visit_type_stores_row_when_name_is_outside_observed_list(
    client, make_staff
) -> None:
    _, headers = _headers(client, make_staff)
    name = f"house call {uuid.uuid4().hex[:6]}"
    assert name not in OBSERVED_NAMES

    response = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={"name": name},
    )

    assert response.status_code == 201
    assert response.json()["name"] == name


def test_create_visit_type_returns_422_when_area_unknown(
    client, db, make_staff
) -> None:
    user, headers = _headers(client, make_staff)
    before = _visit_type_count(db, user.tenant_id)

    response = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={"name": "clinic", "areas": ["Kennel"]},
    )

    assert response.status_code == 422
    db.expire_all()
    assert _visit_type_count(db, user.tenant_id) == before


def test_create_visit_type_stores_flow_when_value_is_free_text(
    client, make_staff
) -> None:
    _, headers = _headers(client, make_staff)
    response = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={
            "name": "generic",
            "agenda_flow": "not-a-fixed-list",
            "attendance_model": "also-free",
        },
    )

    assert response.status_code == 201
    assert response.json()["agenda_flow"] == "not-a-fixed-list"
    assert response.json()["attendance_model"] == "also-free"


def _appointment_count(db, tenant_id):
    return db.scalar(
        select(func.count())
        .select_from(AgendaAppointment)
        .where(AgendaAppointment.tenant_id == tenant_id)
    )


def _create_tutor(client, headers, name=None):
    response = client.post(
        "/v1/tutors/",
        headers=headers,
        json={
            "name": name or f"Tutor {uuid.uuid4().hex[:8]}",
            "phone": f"119{uuid.uuid4().hex[:8]}",
        },
    )
    assert response.status_code == 201
    return response.json()


def _create_pet(client, headers, tutor_id, breed="SRD"):
    response = client.post(
        "/v1/pets/",
        headers=headers,
        json={
            "tutor_id": tutor_id,
            "name": f"Pet {uuid.uuid4().hex[:6]}",
            "species": "dog",
            "breed": breed,
        },
    )
    assert response.status_code == 201
    return response.json()


def _booking(client, db, make_staff, **overrides):
    user, headers = _headers(client, make_staff)
    statuses = overrides.pop("statuses", ["booked"])
    visit = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={"name": f"type {uuid.uuid4().hex[:6]}", "statuses": statuses},
    )
    assert visit.status_code == 201
    visit_body = visit.json()
    db.expire_all()
    status_rows = db.scalars(
        select(VisitTypeStatus).where(VisitTypeStatus.visit_type_id == visit_body["id"])
    ).all()
    tutor = _create_tutor(client, headers, name=overrides.pop("tutor_name", None))
    pet = _create_pet(client, headers, tutor["id"], breed=overrides.pop("breed", "SRD"))
    payload = {
        "visit_type_id": visit_body["id"],
        "duration_minutes": 30,
        "appointment_date": "2026-12-08",
        "professional_id": user.id,
        "start_time": "09:00:00",
        "visit_type_status_id": status_rows[0].id if status_rows else 0,
        "client_name": tutor["name"],
        "animal_id": pet["id"],
    }
    payload.update(overrides)
    return user, headers, tutor, pet, visit_body, status_rows, payload


def test_create_appointment_returns_201_when_required_fields_present(
    client, db, make_staff
) -> None:
    user, headers, tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["client_id"] == tutor["id"]
    assert body["schedule_set"] == "upcoming"
    assert body["duration_minutes"] == 30
    db.expire_all()
    stored = db.get(AgendaAppointment, body["id"])
    assert stored is not None
    assert stored.tenant_id == user.tenant_id


def test_create_appointment_returns_422_when_required_field_missing(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    before = _appointment_count(db, user.tenant_id)
    payload.pop("professional_id")

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 422
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_returns_422_when_duration_out_of_bounds(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    before = _appointment_count(db, user.tenant_id)

    for minutes in (4, 7, 716, 721):
        payload["duration_minutes"] = minutes
        response = client.post("/v1/appointments/", headers=headers, json=payload)
        assert response.status_code == 422

    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before

    accepted: list[tuple[int, int]] = []
    for minutes, start in ((5, "09:05:00"), (720, "11:00:00")):
        payload["duration_minutes"] = minutes
        payload["start_time"] = start
        response = client.post("/v1/appointments/", headers=headers, json=payload)
        assert response.status_code == 201
        assert response.json()["duration_minutes"] == minutes
        accepted.append((response.json()["id"], minutes))

    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before + 2
    for appointment_id, minutes in accepted:
        stored = db.get(AgendaAppointment, appointment_id)
        assert stored is not None
        assert stored.duration_minutes == minutes


def test_create_appointment_returns_422_when_status_not_on_visit_type(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    other = client.post(
        "/v1/visit-types/",
        headers=headers,
        json={"name": f"other {uuid.uuid4().hex[:6]}", "statuses": ["other"]},
    )
    assert other.status_code == 201
    db.expire_all()
    other_status = db.scalar(
        select(VisitTypeStatus).where(
            VisitTypeStatus.visit_type_id == other.json()["id"]
        )
    )
    before = _appointment_count(db, user.tenant_id)
    payload["visit_type_status_id"] = other_status.id

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 422
    assert visit["statuses"] == ["booked"]
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_returns_422_when_visit_type_has_no_status(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, visit, statuses, payload = _booking(
        client, db, make_staff, statuses=[]
    )
    assert statuses == []
    before = _appointment_count(db, user.tenant_id)
    payload["visit_type_status_id"] = 1

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 422
    db.expire_all()
    still_empty = db.scalars(
        select(VisitTypeStatus).where(VisitTypeStatus.visit_type_id == visit["id"])
    ).all()
    assert still_empty == []
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_stores_one_row_when_recurrence_off(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    before = _appointment_count(db, user.tenant_id)
    payload["recurring"] = False

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 201
    assert response.json()["recurring"] is False
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before + 1
    stored = db.get(AgendaAppointment, response.json()["id"])
    assert stored is not None
    assert stored.recurring is False


def test_create_appointment_stores_one_recurring_row_when_recurrence_on(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    before = _appointment_count(db, user.tenant_id)
    payload["recurring"] = True

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 201
    assert response.json()["recurring"] is True
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before + 1
    stored = db.get(AgendaAppointment, response.json()["id"])
    assert stored.recurring is True


def test_create_appointment_resolves_one_client_when_name_or_chart_number(
    client, db, make_staff
) -> None:
    user, headers, tutor, pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    by_name = client.post("/v1/appointments/", headers=headers, json=payload)
    assert by_name.status_code == 201
    assert by_name.json()["client_id"] == tutor["id"]

    db.expire_all()
    stored_pet = db.get(Pet, pet["id"])
    stored_pet.chart_number = f"CH-{uuid.uuid4().hex[:8]}"
    db.commit()
    payload.pop("client_name")
    payload["chart_number"] = stored_pet.chart_number
    payload["start_time"] = "10:00:00"

    by_chart = client.post("/v1/appointments/", headers=headers, json=payload)

    assert by_chart.status_code == 201
    assert by_chart.json()["client_id"] == tutor["id"]
    assert by_chart.json()["animal_id"] == pet["id"]
    assert user.tenant_id == stored_pet.tenant_id


def test_create_appointment_returns_422_when_client_match_is_not_one(
    client, db, make_staff
) -> None:
    user, headers, tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    _create_tutor(client, headers, name=tutor["name"])
    before = _appointment_count(db, user.tenant_id)

    duplicate_name = client.post("/v1/appointments/", headers=headers, json=payload)
    assert duplicate_name.status_code == 422

    payload.pop("client_name")
    payload["chart_number"] = f"missing-{uuid.uuid4().hex[:8]}"
    missing = client.post("/v1/appointments/", headers=headers, json=payload)
    assert missing.status_code == 422

    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_returns_phone_breed_and_packages_when_client_resolved(
    client, db, make_staff
) -> None:
    _user, headers, tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff, breed="Labrador"
    )

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["client_phone"] == tutor["phone"]
    assert body["animal_breed"] == "Labrador"
    assert body["active_packages"] == []


def test_create_appointment_returns_422_when_animal_not_linked(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    other = _create_tutor(client, headers)
    other_pet = _create_pet(client, headers, other["id"])
    before = _appointment_count(db, user.tenant_id)
    payload["animal_id"] = other_pet["id"]

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 422
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_returns_422_when_professional_not_in_tenant(
    client, db, make_staff, make_tenant
) -> None:
    user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    outsider, _password = make_staff("Reception", tenant=make_tenant())
    before = _appointment_count(db, user.tenant_id)
    payload["professional_id"] = outsider.id

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 422
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_returns_403_when_missing_manage_scope(
    client, db, make_staff, make_tenant
) -> None:
    tenant = make_tenant()
    user, headers = _headers(client, make_staff, "Reception", tenant=tenant)
    before = _appointment_count(db, user.tenant_id)

    response = client.post(
        "/v1/appointments/",
        headers=headers,
        json={"visit_type_id": 1},
    )

    assert response.status_code == 403
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_rejects_duration_in_api_when_browser_is_absent(
    client, db, make_staff
) -> None:
    user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    before = _appointment_count(db, user.tenant_id)
    payload["duration_minutes"] = 7

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 422
    db.expire_all()
    assert _appointment_count(db, user.tenant_id) == before


def test_create_appointment_returns_201_when_active_packages_empty(
    client, db, make_staff
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )

    response = client.post("/v1/appointments/", headers=headers, json=payload)

    assert response.status_code == 201
    assert response.json()["active_packages"] == []


def _open_day() -> date:
    return date(2100, 1, 1) + timedelta(days=uuid.uuid4().int % 20000)


def _list(client, headers, **params):
    query = {
        "span": "day",
        "on": "2026-12-08",
        "set": "upcoming",
        "view": "summary",
        "limit": 100,
    }
    query.update(params)
    return client.get("/v1/appointments/", headers=headers, params=query)


def test_list_appointments_returns_day_week_and_month_when_read_scope(
    client, db, make_staff
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    day = _open_day()
    payload["appointment_date"] = day.isoformat()
    created = client.post("/v1/appointments/", headers=headers, json=payload)
    assert created.status_code == 201
    appointment_id = created.json()["id"]
    other_month = date(day.year - 1, day.month, 1)

    day_rows = _list(client, headers, span="day", on=day.isoformat())
    other_day = _list(
        client, headers, span="day", on=(day + timedelta(days=1)).isoformat()
    )
    week = _list(client, headers, span="week", on=day.isoformat())
    other_week = _list(
        client, headers, span="week", on=(day - timedelta(days=7)).isoformat()
    )
    month = _list(client, headers, span="month", on=day.isoformat())
    other_month_rows = _list(client, headers, span="month", on=other_month.isoformat())

    assert day_rows.status_code == 200
    assert appointment_id in {row["id"] for row in day_rows.json()["results"]}
    assert appointment_id not in {row["id"] for row in other_day.json()["results"]}
    assert appointment_id in {row["id"] for row in week.json()["results"]}
    assert appointment_id not in {row["id"] for row in other_week.json()["results"]}
    assert appointment_id in {row["id"] for row in month.json()["results"]}
    assert appointment_id not in {
        row["id"] for row in other_month_rows.json()["results"]
    }


def test_list_appointments_filters_set_when_upcoming_or_done(
    client, db, make_staff
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    on = _open_day().isoformat()
    payload["appointment_date"] = on
    upcoming = client.post("/v1/appointments/", headers=headers, json=payload)
    payload["schedule_set"] = "done"
    payload["start_time"] = "11:00:00"
    done = client.post("/v1/appointments/", headers=headers, json=payload)
    assert upcoming.status_code == 201
    assert done.status_code == 201

    upcoming_ids = {
        row["id"]
        for row in _list(client, headers, set="upcoming", on=on).json()["results"]
    }
    done_ids = {
        row["id"] for row in _list(client, headers, set="done", on=on).json()["results"]
    }
    assert upcoming.json()["id"] in upcoming_ids
    assert upcoming.json()["id"] not in done_ids
    assert done.json()["id"] in done_ids
    assert done.json()["id"] not in upcoming_ids


def test_list_appointments_returns_same_ids_when_summary_or_full(
    client, db, make_staff
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    on = _open_day().isoformat()
    payload["appointment_date"] = on
    created = client.post("/v1/appointments/", headers=headers, json=payload)
    assert created.status_code == 201
    appointment_id = created.json()["id"]

    summary = _list(client, headers, view="summary", on=on).json()["results"]
    full = _list(client, headers, view="full", on=on).json()["results"]
    assert appointment_id in {row["id"] for row in summary}
    assert [row["id"] for row in summary] == [row["id"] for row in full]
    assert summary == full


def test_list_appointments_returns_401_when_no_token(client) -> None:
    response = client.get(
        "/v1/appointments/",
        params={
            "span": "day",
            "on": "2026-12-08",
            "set": "upcoming",
            "view": "summary",
        },
    )
    assert response.status_code == 401


def test_list_appointments_returns_403_when_missing_read_scope(
    client, make_staff, make_tenant
) -> None:
    _user, headers = _headers(client, make_staff, "Reception", tenant=make_tenant())
    response = _list(client, headers)
    assert response.status_code == 403


def test_list_appointments_returns_422_when_limit_above_100(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    response = _list(client, headers, limit=101)
    assert response.status_code == 422


def test_update_appointment_returns_422_when_required_field_missing(
    client, db, make_staff
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    created = client.post("/v1/appointments/", headers=headers, json=payload)
    assert created.status_code == 201
    appointment_id = created.json()["id"]
    payload.pop("professional_id")

    response = client.put(
        f"/v1/appointments/{appointment_id}", headers=headers, json=payload
    )

    assert response.status_code == 422
    db.expire_all()
    stored = db.get(AgendaAppointment, appointment_id)
    assert stored.start_time.isoformat() == "09:00:00"


def test_delete_appointment_hides_row_from_views_when_manage_scope(
    client, db, make_staff
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    on = _open_day().isoformat()
    payload["appointment_date"] = on
    created = client.post("/v1/appointments/", headers=headers, json=payload)
    appointment_id = created.json()["id"]
    for span in ("day", "week", "month"):
        visible = {
            row["id"]
            for row in _list(client, headers, span=span, on=on).json()["results"]
        }
        assert appointment_id in visible

    deleted = client.delete(f"/v1/appointments/{appointment_id}", headers=headers)

    assert deleted.status_code == 204
    for span in ("day", "week", "month"):
        ids = {
            row["id"]
            for row in _list(client, headers, span=span, on=on).json()["results"]
        }
        assert appointment_id not in ids
    hidden = client.get(f"/v1/appointments/{appointment_id}", headers=headers)
    assert hidden.status_code == 404
    db.expire_all()
    stored = db.get(AgendaAppointment, appointment_id)
    assert stored is not None
    assert stored.deleted_at is not None


def test_get_appointment_returns_404_when_other_tenant_or_missing(
    client, db, make_staff, make_tenant
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    created = client.post("/v1/appointments/", headers=headers, json=payload)
    appointment_id = created.json()["id"]
    _outsider, other_headers = _headers(
        client, make_staff, "Admin", tenant=make_tenant()
    )

    foreign = client.get(f"/v1/appointments/{appointment_id}", headers=other_headers)
    missing = client.get("/v1/appointments/999999999", headers=headers)

    assert foreign.status_code == 404
    assert missing.status_code == 404


def test_update_appointment_keeps_second_write_when_two_saves(
    client, db, make_staff
) -> None:
    _user, headers, _tutor, _pet, _visit, _statuses, payload = _booking(
        client, db, make_staff
    )
    created = client.post("/v1/appointments/", headers=headers, json=payload)
    appointment_id = created.json()["id"]
    payload["start_time"] = "15:30:00"
    first = client.put(
        f"/v1/appointments/{appointment_id}", headers=headers, json=payload
    )
    payload["start_time"] = "16:45:00"
    second = client.put(
        f"/v1/appointments/{appointment_id}", headers=headers, json=payload
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["start_time"].startswith("16:45:00")
    db.expire_all()
    stored = db.get(AgendaAppointment, appointment_id)
    assert stored.start_time.isoformat() == "16:45:00"


def test_create_agenda_settings_returns_201_when_description_present(
    client, db, make_staff
) -> None:
    user, headers = _headers(client, make_staff)
    response = client.post(
        "/v1/agenda-settings/",
        headers=headers,
        json={
            "description": "  Morning block  ",
            "recurring_block": "weekly",
            "interval": "30",
            "days": [
                {
                    "day_label": "Terça",
                    "start_time": "08:00:00",
                    "end_time": "12:00:00",
                }
            ],
            "user_ids": [user.id],
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["description"] == "Morning block"
    assert body["recurring_block"] == "weekly"
    assert body["interval"] == "30"
    assert body["days"] == [
        {"day_label": "Terça", "start_time": "08:00:00", "end_time": "12:00:00"}
    ]
    assert body["user_ids"] == [user.id]
    db.expire_all()
    stored = db.get(AgendaSetting, body["id"])
    assert stored is not None
    assert stored.tenant_id == user.tenant_id


def test_create_agenda_settings_returns_422_when_description_blank(
    client, db, make_staff
) -> None:
    user, headers = _headers(client, make_staff)
    before = db.scalar(
        select(func.count())
        .select_from(AgendaSetting)
        .where(AgendaSetting.tenant_id == user.tenant_id)
    )

    response = client.post(
        "/v1/agenda-settings/",
        headers=headers,
        json={"description": "  "},
    )

    assert response.status_code == 422
    db.expire_all()
    after = db.scalar(
        select(func.count())
        .select_from(AgendaSetting)
        .where(AgendaSetting.tenant_id == user.tenant_id)
    )
    assert after == before


def test_create_agenda_settings_returns_422_when_day_end_before_start(
    client, make_staff
) -> None:
    _user, headers = _headers(client, make_staff)
    response = client.post(
        "/v1/agenda-settings/",
        headers=headers,
        json={
            "description": "Block",
            "days": [
                {
                    "day_label": "Segunda",
                    "start_time": "12:00:00",
                    "end_time": "08:00:00",
                }
            ],
        },
    )
    assert response.status_code == 422


def test_get_shift_scale_returns_month_when_read_scope(client, make_staff) -> None:
    _user, headers = _headers(client, make_staff)
    response = client.get("/v1/shift-scale/2115/7", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert body["year"] == 2115
    assert body["month"] == 7
    assert body["confirmed"] is False
    assert body["confirmed_at"] is None


def test_confirm_shift_scale_stores_month_when_manage_scope(
    client, db, make_staff
) -> None:
    user, headers = _headers(client, make_staff)
    first = client.post("/v1/shift-scale/2026/12/confirmation", headers=headers)
    second = client.post("/v1/shift-scale/2026/12/confirmation", headers=headers)
    loaded = client.get("/v1/shift-scale/2026/12", headers=headers)

    assert first.status_code == 200
    assert second.status_code == 200
    assert loaded.json()["confirmed"] is True
    assert loaded.json()["confirmed_at"] is not None
    db.expire_all()
    rows = db.scalars(
        select(ShiftMonthConfirmation).where(
            ShiftMonthConfirmation.tenant_id == user.tenant_id,
            ShiftMonthConfirmation.year == 2026,
            ShiftMonthConfirmation.month == 12,
        )
    ).all()
    assert len(rows) == 1
    assert rows[0].staff_user_id == user.id


def test_get_shift_scale_omits_detail_fields_when_month_loaded(
    client, make_staff
) -> None:
    _user, headers = _headers(client, make_staff)
    response = client.get("/v1/shift-scale/2026/12", headers=headers)

    assert response.status_code == 200
    assert set(response.json()) == {"year", "month", "confirmed", "confirmed_at"}
