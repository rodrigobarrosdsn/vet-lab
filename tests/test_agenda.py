import uuid

from sqlalchemy import func, select

from main.models import VisitType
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


def _headers(client, make_staff, group_name="Reception", tenant=None):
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
