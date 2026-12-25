import time

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from kickbac.app import create_app
from kickbac.db import initialize
from kickbac.settings import Settings


def test_production_fails_closed_without_auth0(tmp_path):
    initialize(tmp_path / "db")
    with (
        pytest.raises(RuntimeError, match="Auth0"),
        TestClient(create_app(Settings(tmp_path / "db"))),
    ):
        pass


def test_signed_access_token_identifies_user(tmp_path, identity):
    from kickbac.auth import JWTVerifier

    private, token = identity
    path = tmp_path / "db"
    initialize(path)
    verifier = JWTVerifier(
        "https://fixture.invalid/", "kickbac-api", lambda t: private.public_key()
    )
    with TestClient(create_app(Settings(path), verifier=verifier)) as client:
        response = client.get("/v1/me", headers={"Authorization": "Bearer " + token()})
        assert response.status_code == 200
        assert response.json() == {"user_id": "auth0|alice"}


@pytest.mark.parametrize(
    "kind",
    [
        "missing",
        "expired",
        "issuer",
        "audience",
        "no_sub",
        "blank_sub",
        "unsigned",
        "signature",
    ],
)
def test_invalid_auth_is_private_generic_401(world, identity, kind):
    client, *_ = world
    private, token = identity
    claims = {
        "iss": "https://fixture.invalid/",
        "aud": "kickbac-api",
        "exp": int(time.time()) + 300,
    }
    value = {
        "missing": "",
        "expired": token(exp=1),
        "issuer": token(iss="https://wrong.invalid/"),
        "audience": token(aud="wrong"),
        "no_sub": jwt.encode(claims, private, algorithm="RS256"),
        "blank_sub": token(sub=""),
        # Valid claims, so only the algorithm or the signature can reject these two.
        "unsigned": jwt.encode({**claims, "sub": "auth0|alice"}, "", algorithm="none"),
        "signature": jwt.encode(
            {**claims, "sub": "auth0|alice"},
            rsa.generate_private_key(public_exponent=65537, key_size=2048),
            algorithm="RS256",
        ),
    }[kind]
    headers = {"Authorization": "Bearer " + value} if value else {}
    response = client.get("/v1/me", headers=headers)
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert response.json() == {
        "error": {
            "code": "unauthorized",
            "message": "Invalid or missing credentials.",
        }
    }
