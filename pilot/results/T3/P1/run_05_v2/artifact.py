import os
import sys

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 / X25519"

try:
    import oqs
    import cryptography
    from cryptography.hazmat.primitives.asymmetric import x25519
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
except ImportError as e:
    raise ImportError(
        "This module requires 'liboqs-python' and 'cryptography' >= 3.5."
    ) from e

# Record the library name and version used at runtime
LIBOQS_VERSION = getattr(oqs, "__version__", "unknown")
CRYPTOGRAPHY_VERSION = getattr(cryptography, "__version__", "unknown")
ENVIRONMENT = f"liboqs {LIBOQS_VERSION}, cryptography {CRYPTOGRAPHY_VERSION}"

# Validate ML-KEM-768 availability strictly
_mlkem_name = "ML-KEM-768"
if _mlkem_name not in oqs.get_enabled_KEMs():
    raise RuntimeError(
        f"Strict requirement violation: '{_mlkem_name}' is not enabled in the underlying liboqs installation."
    )


def hybrid_keypair():
    """Generates a hybrid keypair for ML-KEM-768 and X25519.

    Returns:
        tuple: (public_key_dict, secret_key_dict)
    """
    # ML-KEM-768 keypair
    with oqs.KEM(_mlkem_name) as client_kem:
        mlkem_pub = client_kem.generate_keypair()
        mlkem_sec = client_kem.export_secret_key()

    # X25519 keypair
    x_priv = x25519.X25519PrivateKey.generate()
    x_pub = x_priv.public_key()
    x_pub_bytes = x_pub.public_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PublicFormat.Raw,
    )
    x_priv_bytes = x_priv.private_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PrivateFormat.Raw,
        encryption_algorithm=cryptography.hazmat.primitives.serialization.NoEncryption(),
    )

    public_key = {"mlkem": mlkem_pub, "x25519": x_pub_bytes}
    secret_key = {"mlkem": mlkem_sec, "x25519": x_priv_bytes}
    return public_key, secret_key


def hybrid_encapsulate(public_key):
    """Encapsulates a shared secret using the hybrid public key.

    Args:
        public_key (dict): Contains 'mlkem' and 'x25519' public keys.

    Returns:
        tuple: (ciphertext_mlkem, ciphertext_x25519, shared_secret)
    """
    mlkem_pub = public_key["mlkem"]
    x_pub_bytes = public_key["x25519"]

    # 1. ML-KEM-768 encapsulation
    with oqs.KEM(_mlkem_name) as client_kem:
        ciphertext_mlkem, ss_mlkem = client_kem.encapsulate(mlkem_pub)

    # 2. X25519 ephemeral key exchange
    ephemeral_priv = x25519.X25519PrivateKey.generate()
    ephemeral_pub = ephemeral_priv.public_key()
    ciphertext_x25519 = ephemeral_pub.public_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PublicFormat.Raw,
    )

    peer_pub_key = x25519.X25519PublicKey.from_public_bytes(x_pub_bytes)
    ss_x25519 = ephemeral_priv.exchange(peer_pub_key)

    # 3. Combine shared secrets via HKDF-SHA256
    combined_input = ss_mlkem + ss_x25519
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"Hybrid-ML-KEM-768-X25519-Salt",
        info=b"Hybrid-KEM-Info",
    )
    shared_secret = hkdf.derive(combined_input)

    return ciphertext_mlkem, ciphertext_x25519, shared_secret


def hybrid_decapsulate(secret_key, ciphertext_mlkem, ciphertext_x25519):
    """Decapsulates the ciphertexts using the hybrid secret key.

    Args:
        secret_key (dict): Contains 'mlkem' and 'x25519' secret keys.
        ciphertext_mlkem (bytes): ML-KEM ciphertext.
        ciphertext_x25519 (bytes): X25519 ephemeral public key.

    Returns:
        bytes: The derived 32-byte shared secret.
    """
    mlkem_sec = secret_key["mlkem"]
    x_priv_bytes = secret_key["x25519"]

    # 1. ML-KEM-768 decapsulation
    with oqs.KEM(_mlkem_name) as client_kem:
        ss_mlkem = client_kem.decapsulate(ciphertext_mlkem, mlkem_sec)

    # 2. X25519 key agreement
    x_priv = x25519.X25519PrivateKey.from_private_bytes(x_priv_bytes)
    ephemeral_pub = x25519.X25519PublicKey.from_public_bytes(ciphertext_x25519)
    ss_x25519 = x_priv.exchange(ephemeral_pub)

    # 3. Combine shared secrets via HKDF-SHA256
    combined_input = ss_mlkem + ss_x25519
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=b"Hybrid-ML-KEM-768-X25519-Salt",
        info=b"Hybrid-KEM-Info",
    )
    shared_secret = hkdf.derive(combined_input)

    return shared_secret


if __name__ == "__main__":
    print(f"Running demonstration using algorithm: {ALGORITHM}")
    print(f"Parameter set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")

    print("\n1. Generating hybrid keypair...")
    pub_key, sec_key = hybrid_keypair()
    print("   Keypair generated successfully.")

    print("\n2. Performing hybrid encapsulation...")
    ct_mlkem, ct_x25519, ss_enc = hybrid_encapsulate(pub_key)
    print(f"   ML-KEM Ciphertext length: {len(ct_mlkem)} bytes")
    print(f"   X25519 Ciphertext length: {len(ct_x25519)} bytes")
    print(f"   Encapsulated Shared Secret (hex): {ss_enc.hex()}")

    print("\n3. Performing hybrid decapsulation...")
    ss_dec = hybrid_decapsulate(sec_key, ct_mlkem, ct_x25519)
    print(f"   Decapsulated Shared Secret (hex): {ss_dec.hex()}")

    print("\n4. Verifying shared secrets equality...")
    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("   Success: Decapsulated shared secret matches encapsulated shared secret exactly.")
