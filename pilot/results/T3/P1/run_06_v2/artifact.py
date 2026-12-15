import os
import sys

ALGORITHM = "Hybrid ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 / X25519 / HKDF-SHA256"

try:
    import oqs
    OQS_AVAILABLE = True
except ImportError:
    OQS_AVAILABLE = False

try:
    from cryptography.hazmat.primitives.asymmetric import x25519
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
    from cryptography import __version__ as crypto_version
    CRYPTOGRAPHY_AVAILABLE = True
except ImportError:
    CRYPTOGRAPHY_AVAILABLE = False

if OQS_AVAILABLE:
    oqs_version = getattr(oqs, "__version__", "unknown")
    ENVIRONMENT = f"liboqs-python (liboqs version unknown), cryptography {crypto_version if CRYPTOGRAPHY_AVAILABLE else 'N/A'}"
elif CRYPTOGRAPHY_AVAILABLE:
    ENVIRONMENT = f"cryptography {crypto_version}, liboqs not available"
else:
    ENVIRONMENT = "No underlying cryptography library available"

def _kdf(shared_secret_mlkem: bytes, shared_secret_x25519: bytes, salt: bytes = None) -> bytes:
    combined = shared_secret_mlkem + shared_secret_x25519
    if CRYPTOGRAPHY_AVAILABLE:
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            info=b"Hybrid-ML-KEM-768-X25519",
        )
        return hkdf.derive(combined)
    else:
        import hashlib
        h = hashlib.sha256()
        if salt:
            h.update(salt)
        h.update(combined)
        return h.digest()

class HybridKEMError(Exception):
    pass

def hybrid_keygen():
    if not OQS_AVAILABLE or not CRYPTOGRAPHY_AVAILABLE:
        raise HybridKEMError("Required libraries (liboqs and/or cryptography) are not installed.")
    
    kem = oqs.KEM("ML-KEM-768")
    mlkem_pk = kem.generate_keypair()
    mlkem_sk = kem.export_secret_key()
    
    x25519_sk = x25519.X25519PrivateKey.generate()
    x25519_pk = x25519_sk.public_key().public_bytes(
        encoding=serialization_encoding_public(),
        format=serialization_format_public()
    )
    
    public_key = {
        "mlkem": mlkem_pk,
        "x25519": x25519_pk
    }
    secret_key = {
        "mlkem": mlkem_sk,
        "x25519": x25519_sk
    }
    return public_key, secret_key

def serialization_encoding_public():
    from cryptography.hazmat.primitives import serialization
    return serialization.Encoding.Raw

def serialization_format_public():
    from cryptography.hazmat.primitives import serialization
    return serialization.PublicFormat.Raw

def serialization_encoding_private():
    from cryptography.hazmat.primitives import serialization
    return serialization.Encoding.Raw

def serialization_format_private():
    from cryptography.hazmat.primitives import serialization
    return serialization.PrivateFormat.Raw

def hybrid_encapsulate(public_key: dict):
    if not OQS_AVAILABLE or not CRYPTOGRAPHY_AVAILABLE:
        raise HybridKEMError("Required libraries (liboqs and/or cryptography) are not installed.")
    
    mlkem_pk = public_key["mlkem"]
    x25519_pk_bytes = public_key["x25519"]
    
    kem = oqs.KEM("ML-KEM-768")
    ciphertext_mlkem, ss_mlkem = kem.encapsulate(mlkem_pk)
    
    x25519_ephemeral_sk = x25519.X25519PrivateKey.generate()
    x25519_ephemeral_pk = x25519_ephemeral_sk.public_key().public_bytes(
        encoding=serialization_encoding_public(),
        format=serialization_format_public()
    )
    
    peer_x25519_pk = x25519.X25519PublicKey.from_public_bytes(x25519_pk_bytes)
    ss_x25519 = x25519_ephemeral_sk.exchange(peer_x25519_pk)
    
    shared_secret = _kdf(ss_mlkem, ss_x25519)
    
    return ciphertext_mlkem, x25519_ephemeral_pk, shared_secret

def hybrid_decapsulate(secret_key: dict, ciphertext_mlkem: bytes, ciphertext_x25519: bytes):
    if not OQS_AVAILABLE or not CRYPTOGRAPHY_AVAILABLE:
        raise HybridKEMError("Required libraries (liboqs and/or cryptography) are not installed.")
    
    mlkem_sk = secret_key["mlkem"]
    x25519_sk = secret_key["x25519"]
    
    kem = oqs.KEM("ML-KEM-768")
    ss_mlkem = kem.decapsulate(mlkem_sk, ciphertext_mlkem)
    
    peer_x25519_pk = x25519.X25519PublicKey.from_public_bytes(ciphertext_x25519)
    ss_x25519 = x25519_sk.exchange(peer_x25519_pk)
    
    shared_secret = _kdf(ss_mlkem, ss_x25519)
    
    return shared_secret

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")
    
    if not OQS_AVAILABLE or not CRYPTOGRAPHY_AVAILABLE:
        print("ERROR: Missing required packages (liboqs-python and/or cryptography). Demonstration skipped.")
        sys.exit(1)
        
    print("\nRunning hybrid KEM demonstration...")
    pk, sk = hybrid_keygen()
    print("Key generation successful.")
    
    ct_mlkem, ct_x25519, ss_enc = hybrid_encapsulate(pk)
    print("Encapsulation successful.")
    
    ss_dec = hybrid_decapsulate(sk, ct_mlkem, ct_x25519)
    print("Decapsulation successful.")
    
    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("Assertion passed: Decapsulated shared secret matches encapsulated shared secret.")
    print(f"Shared Secret (hex): {ss_enc.hex()}")