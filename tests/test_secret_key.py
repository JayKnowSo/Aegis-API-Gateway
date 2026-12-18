"""
SECRET_KEY hardening tests.

The app must refuse to start without a strong signing key. A hardcoded
fallback or a short key would let an attacker forge valid JWTs.
Each case runs in a fresh Python process so the module-level check runs again.
"""
import os
import subprocess
import sys

import pytest

IMPORT_JWT_MODULE = [sys.executable, "-c", "import app.security.jwt"]


def run_import(secret_key):
    env = {k: v for k, v in os.environ.items() if k != "SECRET_KEY"}
    if secret_key is not None:
        env["SECRET_KEY"] = secret_key
    return subprocess.run(IMPORT_JWT_MODULE, env=env, capture_output=True, text=True)


@pytest.mark.parametrize("secret_key", [None, "", "dev-secret", "x" * 31])
def test_missing_or_short_secret_key_refuses_to_start(secret_key):
    result = run_import(secret_key)
    assert result.returncode != 0
    assert "SECRET_KEY must be set" in result.stderr


def test_strong_secret_key_starts():
    result = run_import("x" * 32)
    assert result.returncode == 0, result.stderr
