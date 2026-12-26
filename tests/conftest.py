import uuid

import pyotp
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from main.app import app
from main.auth import mail
from main.auth.security import hash_password
from main.config import settings
from main.models import Group, Permission, StaffUser, Tenant

STAFF_PASSWORD = "staff-pass-123"  # noqa: S105 - test fixture credential


@pytest.fixture
def client():
    """TestClient with the lifespan running, against the real database."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def engine():
    sync_engine = create_engine(settings.DATABASE_URL)
    yield sync_engine
    sync_engine.dispose()


@pytest.fixture
def db(engine):
    """Synchronous ORM session on the same database, to arrange and inspect rows."""
    with Session(engine, expire_on_commit=False) as session:
        yield session


@pytest.fixture
def megavet(db):
    return db.scalar(select(Tenant).where(Tenant.slug == "megavet"))


@pytest.fixture
def make_tenant(db):
    """Insert another tenant with an all-permission Admin group and Reception."""

    def factory():
        tenant = Tenant(slug=f"clinic-{uuid.uuid4().hex[:10]}", name="Other Clinic")
        catalog = list(db.scalars(select(Permission)))
        db.add(tenant)
        db.flush()
        db.add_all(
            [
                Group(tenant_id=tenant.id, name="Admin", permissions=catalog),
                Group(
                    tenant_id=tenant.id,
                    name="Reception",
                    permissions=[p for p in catalog if p.name == "staff:read"],
                ),
            ]
        )
        db.commit()
        return tenant

    return factory


@pytest.fixture
def make_staff(db, megavet):
    """Insert a staff user with a unique email; returns (user, plaintext password)."""

    def factory(
        group_name="Recepcionista", *, active=True, password=STAFF_PASSWORD, tenant=None
    ):
        tenant = tenant or megavet
        group = db.scalar(
            select(Group).where(Group.tenant_id == tenant.id, Group.name == group_name)
        )
        user = StaffUser(
            tenant_id=tenant.id,
            group_id=group.id,
            email=f"staff-{uuid.uuid4().hex[:10]}@example.com",
            name="Test Staff",
            password_hash=hash_password(password),
            is_active=active,
        )
        db.add(user)
        db.commit()
        return user, password

    return factory


def login(client, email, password, tenant_slug="megavet"):
    return client.post(
        "/v1/auth/login",
        json={"tenant_slug": tenant_slug, "email": email, "password": password},
    )


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client):
    response = login(
        client, settings.BOOTSTRAP_ADMIN_EMAIL, settings.BOOTSTRAP_ADMIN_PASSWORD
    )
    return bearer(response.json()["access_token"])


@pytest.fixture
def outbox(monkeypatch):
    """Captures activation and reset emails instead of sending them over SMTP."""
    sent = []

    async def fake_reset(to, token):
        sent.append({"kind": "reset", "to": to, "token": token})
        return True

    async def fake_activation(to, name, token):
        sent.append({"kind": "activation", "to": to, "token": token})
        return True

    monkeypatch.setattr(mail, "send_password_reset_email", fake_reset)
    monkeypatch.setattr(mail, "send_activation_email", fake_activation)
    return sent


def totp_now(secret):
    return pyotp.TOTP(secret).now()


def enroll_mfa(client, headers):
    """Set up and confirm MFA; returns (secret, recovery_codes)."""
    secret = client.post("/v1/me/mfa/setup", headers=headers).json()["secret"]
    confirm = client.post(
        "/v1/me/mfa/confirm", headers=headers, json={"code": totp_now(secret)}
    )
    return secret, confirm.json()["recovery_codes"]
