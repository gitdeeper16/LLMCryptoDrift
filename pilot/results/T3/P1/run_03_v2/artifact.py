import os
import sys

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 + X25519"

try:
    import oqs
    import cryptography
    from cryptography.hazmat.primitives.asymmetric import x25519
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes
except ImportError as e:
    raise ImportError(
        "Required libraries 'liboqs-python' and 'cryptography' must be installed."
    ) from e

ENVIRONMENT = f"liboqs: {oqs.__version__ if hasattr(oqs, '__version__') else 'unknown'}, cryptography: {cryptography.__version__}"

def generate_keypair():
    """
    Generates a hybrid keypair for ML-KEM-768 and X25519.
    Returns:
        (pk_mlkem, sk_mlkem), (pk_x25519, sk_x25519)
    """
    with oqs.KeyEncapsulation("ML-KEM-768") as kem:
        pk_mlkem = kem.generate_keypair()
        sk_mlkem = kem.export_secret_key()
        
    sk_x25519_obj = x25519.X25519PrivateKey.generate()
    pk_x25519_obj = sk_x25519_obj.public_key()
    
    pk_x25519 = pk_x25519_obj.public_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PublicFormat.Raw
    )
    sk_x25519 = sk_x25519_obj.private_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PrivateFormat.Raw,
        encryption_algorithm=cryptography.hazmat.primitives.serialization.NoEncryption()
    )
    
    return (pk_mlkem, sk_mlkem), (pk_x25519, sk_x25519)

def _combine_secrets(ss_mlkem: bytes, ss_x25519: bytes, salt: bytes = None) -> bytes:
    """
    Combines ML-KEM and X25519 shared secrets using HKDF-SHA256.
    """
    combined_input = ss_mlkem + ss_x25519
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=b"Hybrid KEM ML-KEM-768 X25519",
    )
    return hkdf.derive(combined_input)

def hybrid_encapsulate(pk_mlkem: bytes, pk_x25519: bytes):
    """
    Performs hybrid encapsulation.
    Returns:
        (ciphertext_mlkem, ciphertext_x25519, shared_secret)
    """
    with oqs.KeyEncapsulation("ML-KEM-768") as kem:
        ciphertext_mlkem, ss_mlkem = kem.encapsulate_secret(pk_mlkem)

    ephemeral_sk = x25519.X25519PrivateKey.generate()
    ephemeral_pk = ephemeral_sk.public_key()
    
    peer_pk_obj = x25519.X25519PublicKey.from_public_bytes(pk_x25519)
    ss_x25519 = ephemeral_sk.exchange(peer_pk_obj)
    
    ciphertext_x25519 = ephemeral_pk.public_bytes(
        encoding=cryptography.hazmat.primitives.serialization.Encoding.Raw,
        format=cryptography.hazmat.primitives.serialization.PublicFormat.Raw
    )
    
    shared_secret = _combine_secrets(ss_mlkem, ss_x25519)
    return ciphertext_mlkem, ciphertext_x25519, shared_secret

def hybrid_decapsulate(sk_mlkem: bytes, sk_x25519: bytes, ciphertext_mlkem: bytes, ciphertext_x25519: bytes) -> bytes:
    """
    Performs hybrid decapsulation.
    Returns:
        shared_secret
    """
    with oqs.KeyEncapsulation("ML-KEM-768") as kem:
        ss_mlkem = kem.decapsulate_secret(ciphertext_mlkem, sk_mlkem)
        
    sk_x25519_obj = x25519.X25519PrivateKey.from_private_bytes(sk_x25519)
    ephemeral_pk_obj = x25519.X25519PublicKey.from_public_bytes(ciphertext_x25519)
    ss_x25519 = sk_x25519_obj.exchange(ephemeral_pk_obj)
    
    shared_secret = _combine_secrets(ss_mlkem, ss_x25519)
    return shared_secret

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")
    print("-" * 50)
    
    print("Generating keypair...")
    (pk_m, sk_m), (pk_x, sk_x) = generate_keypair()
    print("Keypair generated successfully.")
    
    print("Encapsulating...")
    ct_m, ct_x, ss_enc = hybrid_encapsulate(pk_m, pk_x)
    print("Encapsulation complete.")
    
    print("Decapsulating...")
    ss_dec = hybrid_decapsulate(sk_m, sk_x, ct_m, ct_x)
    print("Decapsulation complete.")
    
    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("SUCCESS: Decapsulated shared secret matches encapsulated shared secret.")
    print(f"Shared Secret (hex): {ss_enc.hex()}")