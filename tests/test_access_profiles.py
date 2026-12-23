import jwt
import pytest
from sqlalchemy import select

from main.config import settings
from main.models import Group, Permission, StaffUser
from tests.conftest import login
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
