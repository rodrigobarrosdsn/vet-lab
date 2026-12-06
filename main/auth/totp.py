import secrets

import pyotp
from cryptography.fernet import Fernet

from main.auth.security import hash_password, verify_password
from main.config import settings
from main.models import StaffMfaDevice

ISSUER = "vet-lab"
RECOVERY_CODE_COUNT = 10


def _fernet() -> Fernet:
    return Fernet(settings.FERNET_KEY.encode())


def new_secret() -> str:
    return pyotp.random_base32()


def encrypt_secret(secret: str) -> bytes:
    return _fernet().encrypt(secret.encode())


def decrypt_secret(secret_encrypted: bytes) -> str:
    return _fernet().decrypt(secret_encrypted).decode()


def provisioning_uri(secret: str, email: str) -> str:
    return pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name=ISSUER)


def verify_code(device: StaffMfaDevice, code: str) -> bool:
    """TOTP code for the device's secret, one 30 s step of clock drift allowed."""
    totp = pyotp.TOTP(decrypt_secret(device.secret_encrypted))
    return totp.verify(code.strip(), valid_window=1)


def new_recovery_codes() -> tuple[list[str], list[str]]:
    """Single-use recovery codes shown once, and the hashes stored for them."""
    codes = [
        f"{secrets.token_hex(3)}-{secrets.token_hex(3)}"
        for _ in range(RECOVERY_CODE_COUNT)
    ]
    return codes, [hash_password(code) for code in codes]


def consume_recovery_code(device: StaffMfaDevice, code: str) -> bool:
    """True and the code is spent when it matches one of the unused recovery codes."""
    for stored in device.recovery_codes_hashes:
        if verify_password(code.strip().lower(), stored):
            device.recovery_codes_hashes = [
                h for h in device.recovery_codes_hashes if h != stored
            ]
            return True
    return False
