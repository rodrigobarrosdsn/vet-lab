import uuid

from sqlalchemy import func, select

from main.models import DocumentTemplate
from tests.conftest import bearer, login

FIELDS = {
    "id",
    "name",
    "kind",
    "shared",
    "controlled",
    "header_layout",
    "identification_layout",
    "body",
    "footer_layout",
    "status",
    "created_at",
}


def _headers(client, make_staff, group_name="Admin", tenant=None):
    user, password = make_staff(group_name, tenant=tenant)
    slug = tenant.slug if tenant is not None else "megavet"
    token = login(client, user.email, password, tenant_slug=slug).json()["access_token"]
    return user, bearer(token)


def _payload(**overrides):
    payload = {
        "name": f"Modelo {uuid.uuid4().hex[:8]}",
        "kind": "documento",
        "header_layout": "logo_left",
        "identification_layout": "standard",
        "footer_layout": "meta",
    }
    payload.update(overrides)
    return payload


def _count(db, tenant_id):
    return db.scalar(
        select(func.count())
        .select_from(DocumentTemplate)
        .where(DocumentTemplate.tenant_id == tenant_id)
    )


def test_create_document_template_persists_empty_body_when_admin(
    client, db, admin_headers, megavet
) -> None:
    raw_name = f"Modelo {uuid.uuid4().hex[:8]}"

    response = client.post(
        "/v1/document-templates/",
        headers=admin_headers,
        json=_payload(name=f"  {raw_name}  "),
    )

    assert response.status_code == 201
    body = response.json()
    assert set(body) == FIELDS
    assert body["name"] == raw_name
    assert body["kind"] == "documento"
    assert body["shared"] is None
    assert body["controlled"] is None
    assert body["header_layout"] == "logo_left"
    assert body["identification_layout"] == "standard"
    assert body["body"] == ""
    assert body["footer_layout"] == "meta"
    assert body["status"] == "ativo"
    assert body["created_at"]
    db.expire_all()
    stored = db.get(DocumentTemplate, body["id"])
    assert stored.tenant_id == megavet.id
    assert stored.name == raw_name
    assert stored.body == ""
    assert stored.shared is None
    assert stored.controlled is None


def test_create_receita_persists_flags_when_admin(client, db, admin_headers) -> None:
    response = client.post(
        "/v1/document-templates/",
        headers=admin_headers,
        json=_payload(
            kind="receita",
            shared=False,
            controlled=True,
            body="{{animal.nome}}",
        ),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["kind"] == "receita"
    assert body["shared"] is False
    assert body["controlled"] is True
    assert body["body"] == "{{animal.nome}}"
    db.expire_all()
    stored = db.get(DocumentTemplate, body["id"])
    assert stored.kind == "receita"
    assert stored.shared is False
    assert stored.controlled is True
    assert stored.body == "{{animal.nome}}"


def test_create_receita_returns_422_when_flags_missing(
    client, db, admin_headers, megavet
) -> None:
    before = _count(db, megavet.id)

    missing = client.post(
        "/v1/document-templates/",
        headers=admin_headers,
        json=_payload(kind="receita"),
    )
    null_flag = client.post(
        "/v1/document-templates/",
        headers=admin_headers,
        json=_payload(kind="receita", shared=True, controlled=None),
    )

    assert missing.status_code == 422
    assert null_flag.status_code == 422
    assert "receita" in missing.text
    db.expire_all()
    assert _count(db, megavet.id) == before


def test_create_documento_returns_422_when_flags_sent(
    client, db, admin_headers, megavet
) -> None:
    before = _count(db, megavet.id)

    response = client.post(
        "/v1/document-templates/",
        headers=admin_headers,
        json=_payload(shared=True, controlled=False),
    )

    assert response.status_code == 422
    assert "receita" in response.text
    db.expire_all()
    assert _count(db, megavet.id) == before


def test_create_returns_422_when_name_blank_or_layout_invalid(
    client, db, admin_headers, megavet
) -> None:
    before = _count(db, megavet.id)
    rejected = [
        _payload(name="   "),
        _payload(header_layout="left"),
        _payload(identification_layout="full"),
        _payload(footer_layout="page"),
        _payload(kind="atestado"),
        _payload(status="archived"),
    ]

    for payload in rejected:
        response = client.post(
            "/v1/document-templates/", headers=admin_headers, json=payload
        )
        assert response.status_code == 422

    db.expire_all()
    assert _count(db, megavet.id) == before


def test_list_returns_only_caller_tenant(client, db, make_staff, make_tenant) -> None:
    user, headers = _headers(client, make_staff, "Admin")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    mine = client.post("/v1/document-templates/", headers=headers, json=_payload())
    theirs = client.post(
        "/v1/document-templates/", headers=other_headers, json=_payload()
    )
    assert mine.status_code == 201
    assert theirs.status_code == 201

    listed = client.get("/v1/document-templates/?limit=100", headers=headers)

    assert listed.status_code == 200
    body = listed.json()
    assert set(body) == {"count", "next", "previous", "results"}
    ids = {row["id"] for row in body["results"]}
    assert mine.json()["id"] in ids
    assert theirs.json()["id"] not in ids
    db.expire_all()
    assert body["count"] == _count(db, user.tenant_id)
    assert all(
        db.get(DocumentTemplate, template_id).tenant_id == user.tenant_id
        for template_id in ids
    )


def test_update_persists_layout_body_and_status(client, db, admin_headers) -> None:
    created = client.post(
        "/v1/document-templates/", headers=admin_headers, json=_payload()
    )
    template_id = created.json()["id"]
    written = "Paciente {{animal.nome}} em {{geral.data}}."

    updated = client.patch(
        f"/v1/document-templates/{template_id}",
        headers=admin_headers,
        json={
            "name": "  Receituário interno  ",
            "header_layout": "logo_narrow",
            "identification_layout": "with_contact",
            "footer_layout": "none",
            "body": written,
            "status": "inativo",
        },
    )
    logo_only = client.patch(
        f"/v1/document-templates/{template_id}",
        headers=admin_headers,
        json={"header_layout": "logo_only"},
    )
    cleared = client.patch(
        f"/v1/document-templates/{template_id}",
        headers=admin_headers,
        json={"header_layout": "none", "identification_layout": "none"},
    )

    assert updated.status_code == 200
    assert updated.json()["name"] == "Receituário interno"
    assert updated.json()["header_layout"] == "logo_narrow"
    assert updated.json()["identification_layout"] == "with_contact"
    assert updated.json()["footer_layout"] == "none"
    assert updated.json()["body"] == written
    assert updated.json()["status"] == "inativo"
    assert updated.json()["kind"] == "documento"
    assert logo_only.status_code == 200
    assert logo_only.json()["header_layout"] == "logo_only"
    assert cleared.status_code == 200
    assert cleared.json()["header_layout"] == "none"
    assert cleared.json()["identification_layout"] == "none"
    db.expire_all()
    stored = db.get(DocumentTemplate, template_id)
    assert stored.name == "Receituário interno"
    assert stored.header_layout == "none"
    assert stored.identification_layout == "none"
    assert stored.footer_layout == "none"
    assert stored.body == written
    assert stored.status == "inativo"


def test_update_clears_receita_flags_when_kind_becomes_documento(
    client, db, admin_headers
) -> None:
    created = client.post(
        "/v1/document-templates/",
        headers=admin_headers,
        json=_payload(kind="receita", shared=True, controlled=False),
    )
    template_id = created.json()["id"]

    updated = client.patch(
        f"/v1/document-templates/{template_id}",
        headers=admin_headers,
        json={"kind": "documento"},
    )

    assert updated.status_code == 200
    assert updated.json()["kind"] == "documento"
    assert updated.json()["shared"] is None
    assert updated.json()["controlled"] is None
    db.expire_all()
    stored = db.get(DocumentTemplate, template_id)
    assert stored.kind == "documento"
    assert stored.shared is None
    assert stored.controlled is None


def test_update_returns_422_when_receita_flags_missing(
    client, db, admin_headers
) -> None:
    created = client.post(
        "/v1/document-templates/", headers=admin_headers, json=_payload()
    )
    template_id = created.json()["id"]

    denied = client.patch(
        f"/v1/document-templates/{template_id}",
        headers=admin_headers,
        json={"kind": "receita"},
    )

    assert denied.status_code == 422
    assert "receita" in denied.text
    db.expire_all()
    stored = db.get(DocumentTemplate, template_id)
    assert stored.kind == "documento"
    assert stored.shared is None
    assert stored.controlled is None


def test_get_returns_404_when_other_tenant(client, make_staff, make_tenant) -> None:
    _, headers = _headers(client, make_staff, "Admin")
    other = make_tenant()
    _, other_headers = _headers(client, make_staff, "Admin", tenant=other)
    theirs = client.post(
        "/v1/document-templates/", headers=other_headers, json=_payload()
    )
    assert theirs.status_code == 201
    template_id = theirs.json()["id"]

    foreign = client.get(f"/v1/document-templates/{template_id}", headers=headers)
    missing = client.get("/v1/document-templates/999999999", headers=headers)
    patched = client.patch(
        f"/v1/document-templates/{template_id}",
        headers=headers,
        json={"name": "Não deve gravar"},
    )

    assert foreign.status_code == 404
    assert missing.status_code == 404
    assert patched.status_code == 404
    assert (
        client.get(
            f"/v1/document-templates/{template_id}", headers=other_headers
        ).json()["name"]
        == theirs.json()["name"]
    )


def test_routes_return_403_when_scope_missing(client, make_staff) -> None:
    _, headers = _headers(client, make_staff, "Clinician")
    _, admin_headers = _headers(client, make_staff, "Admin")
    created = client.post(
        "/v1/document-templates/", headers=admin_headers, json=_payload()
    )
    assert created.status_code == 201
    template_id = created.json()["id"]

    listing = client.get("/v1/document-templates/", headers=headers)
    fetched = client.get(f"/v1/document-templates/{template_id}", headers=headers)
    denied_create = client.post(
        "/v1/document-templates/", headers=headers, json=_payload()
    )
    denied_update = client.patch(
        f"/v1/document-templates/{template_id}",
        headers=headers,
        json={"name": "Sem permissão"},
    )

    assert listing.status_code == 403
    assert fetched.status_code == 403
    assert denied_create.status_code == 403
    assert denied_update.status_code == 403


def test_list_returns_401_when_no_token(client) -> None:
    assert client.get("/v1/document-templates/").status_code == 401
