"""Retry an Always Free Ampere launch in sa-saopaulo-1 until vet-lab exists.

The OCI SDK is not an application dependency. Run this with the repo venv:

    .venv/bin/python scripts/oci_launch_retry.py

Each attempt is appended to scripts/oci-launch.log. Out of host capacity and
transient network or DNS failures sleep 60s. HTTP 429 / TooManyRequests sleeps
600s: with 60s, two in three attempts came back 429 (two in five with 600s).
NameResolutionError, connection errors, timeouts, and OSError from the OCI
client are transient. Any other ServiceError exits non-zero instead of looping.
"""

import configparser
import logging
import os
import shutil
import sys
import time
from pathlib import Path

import oci
import urllib3.exceptions
from oci.core.models import (
    CreateVnicDetails,
    Instance,
    InstanceSourceViaImageDetails,
    LaunchInstanceDetails,
    LaunchInstanceShapeConfigDetails,
)

COMPARTMENT_ID = (
    "ocid1.tenancy.oc1..aaaaaaaaeny3n32o2t6o3moupuxmj5fny2rlblwl7ngwwfhurhec3zewaeta"
)
REGION = "sa-saopaulo-1"
AVAILABILITY_DOMAIN = "iMtg:SA-SAOPAULO-1-AD-1"
SUBNET_ID = (
    "ocid1.subnet.oc1.sa-saopaulo-1."
    "aaaaaaaandnsdowrgklqn2w6z5c3yiya5lckmojlqb6xbcopz3epm3zxjpla"
)
IMAGE_ID = (
    "ocid1.image.oc1.sa-saopaulo-1."
    "aaaaaaaahq3h6xkq46no3ued5alq6a3xlmotrosfxrkcz3hriutmfw77emaa"
)
DISPLAY_NAME = "vet-lab"
SHAPE = "VM.Standard.A1.Flex"
# 2 OCPU / 12 GB first; 1 OCPU / 6 GB once in the same cycle on capacity errors.
SHAPE_SIZES = ((2, 12), (1, 6))
SLEEP_SECONDS = 60
RATE_LIMIT_SLEEP_SECONDS = 600
SSH_PUB = Path("/mnt/c/Users/rodri/Downloads/ssh-key-2026-12-06.key.pub")
SSH_PUB_FALLBACK = Path.home() / ".ssh" / "vet-lab-2026-12-06.key.pub"
LOG_PATH = Path(__file__).resolve().parent / "oci-launch.log"

log = logging.getLogger("oci-launch")


def configure_logging() -> None:
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s %(levelname)s %(message)s", "%Y-%m-%dT%H:%M:%S%z"
        )
    )
    log.setLevel(logging.INFO)
    log.handlers.clear()
    log.addHandler(handler)
    log.propagate = False


def load_ssh_public_key() -> str:
    """Read the public key. Copy it to ~/.ssh only if the source is unreadable."""
    path = SSH_PUB
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        log.info(
            "ssh public key not readable at %s (%s); copying to %s",
            path,
            exc,
            SSH_PUB_FALLBACK,
        )
        SSH_PUB_FALLBACK.parent.mkdir(mode=0o700, exist_ok=True)
        shutil.copyfile(SSH_PUB, SSH_PUB_FALLBACK)
        SSH_PUB_FALLBACK.chmod(0o600)
        path = SSH_PUB_FALLBACK
        text = path.read_text(encoding="utf-8")
    text = text.strip()
    if not text.startswith("ssh-"):
        raise RuntimeError(f"file {path} is not an OpenSSH public key")
    return text + "\n"


def is_out_of_host_capacity(exc: oci.exceptions.ServiceError) -> bool:
    parts = (exc.message or "", exc.code or "", str(exc))
    return any("Out of host capacity" in part for part in parts)


def is_too_many_requests(exc: oci.exceptions.ServiceError) -> bool:
    code = exc.code or ""
    message = exc.message or ""
    return (
        exc.status == 429 or code == "TooManyRequests" or "TooManyRequests" in message
    )


def find_active_instances(compute: oci.core.ComputeClient) -> list:
    result = oci.pagination.list_call_get_all_results(
        compute.list_instances,
        COMPARTMENT_ID,
        display_name=DISPLAY_NAME,
    )
    return [
        instance for instance in result.data if instance.lifecycle_state != "TERMINATED"
    ]


def launch(
    compute: oci.core.ComputeClient,
    ssh_public_key: str,
    ocpus: int,
    memory_in_gbs: int,
) -> Instance:
    details = LaunchInstanceDetails(
        compartment_id=COMPARTMENT_ID,
        availability_domain=AVAILABILITY_DOMAIN,
        display_name=DISPLAY_NAME,
        shape=SHAPE,
        shape_config=LaunchInstanceShapeConfigDetails(
            ocpus=ocpus,
            memory_in_gbs=memory_in_gbs,
        ),
        source_details=InstanceSourceViaImageDetails(
            source_type="image",
            image_id=IMAGE_ID,
        ),
        create_vnic_details=CreateVnicDetails(
            subnet_id=SUBNET_ID,
            assign_public_ip=True,
        ),
        is_pv_encryption_in_transit_enabled=True,
        metadata={"ssh_authorized_keys": ssh_public_key},
    )
    response = compute.launch_instance(
        details,
        retry_strategy=oci.retry.NoneRetryStrategy(),
    )
    return response.data


def run_cycle(compute: oci.core.ComputeClient, ssh_public_key: str) -> str:
    """Return 'exists', 'launched', 'capacity', or 'rate_limited'."""
    for ocpus, memory_in_gbs in SHAPE_SIZES:
        existing = find_active_instances(compute)
        if existing:
            for instance in existing:
                log.info(
                    "instance already exists id=%s lifecycle_state=%s",
                    instance.id,
                    instance.lifecycle_state,
                )
            return "exists"
        log.info(
            "attempt shape=%s ocpus=%s memory_in_gbs=%s",
            SHAPE,
            ocpus,
            memory_in_gbs,
        )
        try:
            instance = launch(compute, ssh_public_key, ocpus, memory_in_gbs)
        except oci.exceptions.ServiceError as exc:
            if is_too_many_requests(exc):
                log.info(
                    "rate limited ocpus=%s memory_in_gbs=%s "
                    "status=%s code=%s message=%s",
                    ocpus,
                    memory_in_gbs,
                    exc.status,
                    exc.code,
                    exc.message,
                )
                return "rate_limited"
            if is_out_of_host_capacity(exc):
                log.info(
                    "capacity error ocpus=%s memory_in_gbs=%s "
                    "status=%s code=%s message=%s",
                    ocpus,
                    memory_in_gbs,
                    exc.status,
                    exc.code,
                    exc.message,
                )
                continue
            raise
        log.info(
            "launched id=%s lifecycle_state=%s",
            instance.id,
            instance.lifecycle_state,
        )
        return "launched"
    return "capacity"


def main() -> int:
    configure_logging()
    log.info(
        "start pid=%s region=%s display_name=%s", os.getpid(), REGION, DISPLAY_NAME
    )
    try:
        ssh_public_key = load_ssh_public_key()
        config = oci.config.from_file(profile_name="DEFAULT")
        config["region"] = REGION
        oci.config.validate_config(config)
        compute = oci.core.ComputeClient(config)
    except (
        OSError,
        RuntimeError,
        ValueError,
        configparser.Error,
        oci.exceptions.ClientError,
        oci.exceptions.ServiceError,
    ) as exc:
        log.error("fatal setup error %s: %s", type(exc).__name__, exc)
        return 1

    while True:
        try:
            outcome = run_cycle(compute, ssh_public_key)
        except oci.exceptions.ServiceError as exc:
            if is_too_many_requests(exc):
                log.info(
                    "rate limited status=%s code=%s message=%s",
                    exc.status,
                    exc.code,
                    exc.message,
                )
                outcome = "rate_limited"
            else:
                log.error(
                    "fatal api error status=%s code=%s message=%s",
                    exc.status,
                    exc.code,
                    exc.message,
                )
                return 1
        except (OSError, urllib3.exceptions.HTTPError) as exc:
            # urllib3.NameResolutionError is an HTTPError, not an OSError.
            # OCI wraps the same DNS failure in RequestException (an OSError).
            log.error(
                "transient network error %s: %s; sleeping %ss",
                type(exc).__name__,
                exc,
                SLEEP_SECONDS,
            )
            time.sleep(SLEEP_SECONDS)
            continue
        except (ValueError, oci.exceptions.ClientError) as exc:
            log.error("fatal error %s: %s", type(exc).__name__, exc)
            return 1
        if outcome in ("exists", "launched"):
            return 0
        if outcome == "rate_limited":
            log.info("too many requests; sleeping %ss", RATE_LIMIT_SLEEP_SECONDS)
            time.sleep(RATE_LIMIT_SLEEP_SECONDS)
            continue
        log.info("both sizes out of host capacity; sleeping %ss", SLEEP_SECONDS)
        time.sleep(SLEEP_SECONDS)


if __name__ == "__main__":
    sys.exit(main())
