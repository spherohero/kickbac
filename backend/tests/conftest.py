import shutil
import sqlite3
import time
from datetime import UTC, datetime

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from kickbac.app import create_app
from kickbac.auth import JWTVerifier
from kickbac.cli import provision_device
from kickbac.db import ClosingConnection, initialize
from kickbac.settings import Settings


# A test database never has to survive a power cut, so commits skip the disk sync.
@pytest.fixture(scope="session", autouse=True)
def no_disk_sync():
    def connect(self, *args, **kwargs):
        sqlite3.Connection.__init__(self, *args, **kwargs)
        self.execute("PRAGMA synchronous=OFF")

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(ClosingConnection, "__init__", connect)
        yield


# One key and one migrated database per run; every test copies its own database.
@pytest.fixture(scope="session")
def signing_key():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


@pytest.fixture(scope="session")
def provisioned(tmp_path_factory):
    folder = tmp_path_factory.mktemp("provisioned")
    initialize(folder / "db")
    device_headers = {}
    for device in ["one", "two"]:
        target = folder / (device + ".secret")
        provision_device(folder / "db", device, target)
        device_headers[device] = {
            "Authorization": "Bearer " + target.read_text().strip()
        }
    return folder / "db", device_headers


@pytest.fixture
def identity(signing_key):
    def token(**overrides):
        payload = {
            "iss": "https://fixture.invalid/",
            "aud": "kickbac-api",
            "sub": "auth0|alice",
            "exp": int(time.time()) + 300,
        }
        payload.update(overrides)
        return jwt.encode(
            payload, signing_key, algorithm="RS256", headers={"typ": "JWT"}
        )

    return signing_key, token


@pytest.fixture
def world(tmp_path, identity, provisioned):
    private, token = identity
    template, device_headers = provisioned
    path = tmp_path / "db"
    shutil.copyfile(template, path)
    now = [datetime(2026, 10, 17, tzinfo=UTC)]
    verifier = JWTVerifier(
        "https://fixture.invalid/", "kickbac-api", lambda t: private.public_key()
    )
    app = create_app(Settings(path), verifier, clock=lambda: now[0])
    with TestClient(app) as client:
        yield (
            client,
            {
                u: {"Authorization": "Bearer " + token(sub="auth0|" + u)}
                for u in ["alice", "bob"]
            },
            {name: dict(headers) for name, headers in device_headers.items()},
            now,
            path,
        )
