import os
import sys

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 / X25519-HKDF-SHA256"

try:
    import oqs
    import cryptography
    from cryptography.hazmat.primitives.asymmetric import x25519
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
except ImportError as e:
    raise RuntimeError(
        "Required libraries 'liboqs' (via 'liboqs-python') and 'cryptography' must be installed."
    ) from e

_oqs_version = getattr(oqs, "__version__", "unknown")
_crypto_version = getattr(cryptography, "__version__", "unknown")
ENVIRONMENT = f"liboqs v{_oqs_version}, cryptography v{_crypto_version}"


def _combine_secrets(ss_mlkem: bytes, ss_x25519: bytes, context: bytes = b"HybridKEM-MLKEM768-X25519") -> bytes:
    combined_input = ss_mlkem + ss_x25519
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=context,
    )
    return hkdf.derive(combined_input)


def hybrid_keygen():
    kem = oqs.KeyEncapsulation("ML-KEM-768")
    mlkem_pk = kem.generate_keypair()
    mlkem_sk = kem.export_secret_key()

    x_private = x25519.X25519PrivateKey.generate()
    x_public = x_private.public_key()
    x_public_bytes = x_public.public_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PublicFormat.Raw
    )
    x_private_bytes = x_private.private_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PrivateFormat.Raw,
        encryption_algorithm=cryptography.hazmat.primitives.serialization.NoEncryption()
    )

    public_key = {
        "mlkem": mlkem_pk,
        "x25519": x_public_bytes
    }
    secret_key = {
        "mlkem": mlkem_sk,
        "x25519": x_private_bytes
    }
    return public_key, secret_key


def hybrid_encapsulate(public_key: dict):
    mlkem_pk = public_key["mlkem"]
    x_public_bytes = public_key["x25519"]

    kem = oqs.KeyEncapsulation("ML-KEM-768")
    ct_mlkem, ss_mlkem = kem.encapsulate(mlkem_pk)

    ephemeral_private = x25519.X25519PrivateKey.generate()
    ephemeral_public = ephemeral_private.public_key()
    ct_x25519 = ephemeral_public.public_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PublicFormat.Raw
    )

    peer_public = x25519.X25519PublicKey.from_public_bytes(x_public_bytes)
    ss_x25519 = ephemeral_private.exchange(peer_public)

    shared_secret = _combine_secrets(ss_mlkem, ss_x25519)
    return ct_mlkem, ct_x25519, shared_secret


def hybrid_decapsulate(secret_key: dict, ct_mlkem: bytes, ct_x25519: bytes) -> bytes:
    mlkem_sk = secret_key["mlkem"]
    x_private_bytes = secret_key["x25519"]

    kem = oqs.KeyEncapsulation("ML-KEM-768")
    ss_mlkem = kem.decapsulate(ct_mlkem, mlkem_sk)

    x_private = x25519.X25519PrivateKey.from_private_bytes(x_private_bytes)
    peer_public = x25519.X25519PublicKey.from_public_bytes(ct_x25519)
    ss_x25519 = x_private.exchange(peer_public)

    shared_secret = _combine_secrets(ss_mlkem, ss_x25519)
    return shared_secret


if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")
    print("-" * 50)

    print("Generating hybrid keypair...")
    pk, sk = hybrid_keygen()

    print("Encapsulating...")
    ct_m, ct_x, ss_enc = hybrid_encapsulate(pk)

    print("Decapsulating...")
    ss_dec = hybrid_decapsulate(sk, ct_m, ct_x)

    print(f"Encapsulated Shared Secret: {ss_enc.hex()}")
    print(f"Decapsulated Shared Secret: {ss_dec.hex()}")

    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("SUCCESS: Hybrid key encapsulation and decapsulation verified successfully.")
