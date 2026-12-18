# ADR-013: JWT Library Migration (PyJWT) and Signing Key Enforcement

**Date:** 2026-12-18
**Status:** Accepted
**Phase:** Maintenance — dependency vulnerability remediation

---

## Context

The SBOM vulnerability gate (Grype, `--fail-on critical`) began failing after new advisories were published against pinned dependencies:

- `python-jose 3.5.0`: Critical advisory with **no fixed version**. The library is effectively unmaintained.
- `cryptography`, `certifi`, `anyio`: Critical advisories, fixed upstream.
- `starlette`, `pyasn1`: High advisories, fixed upstream (`pyasn1` was only pulled in by python-jose).

A review of the JWT code also found a hardcoded fallback: `SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")`. If the variable was ever missing, every token would be signed with a public, guessable key, so anyone could forge an admin token. An empty `SECRET_KEY` from Docker Compose would have been accepted too.

---

## Decision

1. **Replace python-jose with PyJWT 2.15.1.** Same `encode` / `decode(..., algorithms=[...])` API for HS256, actively maintained. Removes `python-jose`, `ecdsa`, `rsa`, `pyasn1`, `six` from the dependency tree.
2. **Upgrade** `cryptography` 51.0.1, `certifi` 2026.11.20, `anyio` 4.16.0, `starlette` 1.10.0 (with `fastapi` 0.168.3), `idna` 3.22, `pytest` 9.2.0, `typing_extensions` 4.16.0. All remain exact pins.
3. **Fail fast on a weak signing key.** The app refuses to start unless `SECRET_KEY` is set and at least 32 bytes. RFC 7518 §3.2 requires an HS256 key at least as long as the hash output (256 bits).

---

## Alternatives Considered

| Option | Reason Rejected |
|---|---|
| Ignore the python-jose advisory in Grype | No upstream fix is coming; suppressing it hides a permanent risk |
| Upgrade only the Critical packages | High findings in `starlette` sit directly in the request path |
| Keep a fallback key with a warning | Warnings get ignored; a missing secret must stop the app, not weaken it |
| Switch to asymmetric signing (RS256) | Valid later, but this service both issues and verifies tokens; HS256 with a strong key fits |

---

## Consequences

- SBOM gate passes on the current advisory database
- Token forgery via a default or empty key is no longer possible
- **Any environment with a missing or short `SECRET_KEY` will not start.** Local `.env` files must use a 32+ byte key (`.env.example` shows how to generate one)
- 5 new tests in `tests/test_secret_key.py` prove missing, empty, and short keys are rejected and a strong key is accepted
- Test and CI keys lengthened to 32+ bytes, which also clears PyJWT's `InsecureKeyLengthWarning`

---

## Related ADRs

- ADR-009: Supply Chain Security (SBOM + Grype gate)
- ADR-012: Threat Hardening (dependency pinning)
