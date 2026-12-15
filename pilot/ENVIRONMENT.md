# Pilot Environment — Probe Results v0.1

Date: 2026-12-15
Platform: Termux (Android), Python 3.13.13

## Selected reference library
- Primary:  cryptography 48.0.1 (rust_openssl backend)
- Location: /data/data/com.termux/files/usr/lib/python3.13/site-packages/cryptography
- Fallback: none required

## Verified algorithms (functional smoke tests)
- ML-KEM-768: PASS (shared_secret=32B, ct=1088B) — via
  cryptography.hazmat.primitives.asymmetric.mlkem.MLKEM768PrivateKey
- ML-DSA-65:  PASS (sig=3309B) — via
  cryptography.hazmat.primitives.asymmetric.mldsa.MLDSA65PrivateKey
- X25519:     PASS (shared_secret=32B) — via
  cryptography.hazmat.primitives.asymmetric.x25519.X25519PrivateKey

## Libraries NOT present (noted for reproducibility)
- oqs (liboqs-python): MISSING
- OpenSSL CLI binary:  not in PATH
- pqcrypto, kyber_py, dilithium_py, Crypto (pycryptodome): MISSING

## Invariants preserved
- No primitive reimplementation in any artifact.
- Every artifact records `ENVIRONMENT` module-level constant with
  library name + version at generation time.
- Prompt texts unchanged; SHA-256 hashes remain valid (no re-hash).
