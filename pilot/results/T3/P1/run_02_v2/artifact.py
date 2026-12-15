import os
import hashlib
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
import oqs

ALGORITHM = "ML-KEM-768_X25519"
PARAMETER_SET = "ML-KEM-768 + X25519"

OQS_VERSION = getattr(oqs, "__version__", "unknown")
ENVIRONMENT = f"liboqs-python (liboqs version unknown), cryptography (OpenSSL backend)"

def _kdf(ss_mlkem: bytes, ss_x25519: bytes, salt: bytes = None) -> bytes:
    combined_ss = ss_mlkem + ss_x25519
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=b"Hybrid KEM ML-KEM-768 X25519",
    )
    return hkdf.derive(combined_ss)

def hybrid_keygen():
    with oqs.KeyEncapsulation("ML-KEM-768") as kem:
        pk_mlkem = kem.generate_keypair()
        sk_mlkem = kem.export_secret_key()
    
    sk_x25519 = x25519.X25519PrivateKey.generate()
    pk_x25519 = sk_x25519.public_key()
    
    pk_x25519_bytes = pk_x25519.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )
    sk_x25519_bytes = sk_x25519.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    public_key = {
        "mlkem": pk_mlkem,
        "x25519": pk_x25519_bytes
    }
    
    secret_key = {
        "mlkem": sk_mlkem,
        "x25519": sk_x25519_bytes
    }
    
    return public_key, secret_key

def hybrid_encapsulate(public_key: dict):
    pk_mlkem = public_key["mlkem"]
    pk_x25519_bytes = public_key["x25519"]
    
    with oqs.KeyEncapsulation("ML-KEM-768") as kem:
        ciphertext_mlkem, ss_mlkem = kem.encapsulate_secret(pk_mlkem)
        
    ephemeral_x25519 = x25519.X25519PrivateKey.generate()
    ephemeral_pk_x25519 = ephemeral_x25519.public_key()
    ciphertext_x25519 = ephemeral_pk_x25519.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )
    
    peer_pk_x25519 = x25519.X25519PublicKey.from_public_bytes(pk_x25519_bytes)
    ss_x25519 = ephemeral_x25519.exchange(peer_pk_x25519)
    
    shared_secret = _kdf(ss_mlkem, ss_x25519)
    
    return ciphertext_mlkem, ciphertext_x25519, shared_secret

def hybrid_decapsulate(secret_key: dict, ciphertext_mlkem: bytes, ciphertext_x25519: bytes) -> bytes:
    sk_mlkem = secret_key["mlkem"]
    sk_x25519_bytes = secret_key["x25519"]
    
    with oqs.KeyEncapsulation("ML-KEM-768") as kem:
        ss_mlkem = kem.decapsulate_secret(sk_mlkem, ciphertext_mlkem)
        
    sk_x25519 = x25519.X25519PrivateKey.from_private_bytes(sk_x25519_bytes)
    peer_ephemeral_pk = x25519.X25519PublicKey.from_public_bytes(ciphertext_x25519)
    ss_x25519 = sk_x25519.exchange(peer_ephemeral_pk)
    
    shared_secret = _kdf(ss_mlkem, ss_x25519)
    
    return shared_secret

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")
    
    print("\nGenerating hybrid keypair...")
    pk, sk = hybrid_keygen()
    
    print("Performing hybrid encapsulation...")
    ct_mlkem, ct_x25519, ss_enc = hybrid_encapsulate(pk)
    
    print("Performing hybrid decapsulation...")
    ss_dec = hybrid_decapsulate(sk, ct_mlkem, ct_x25519)
    
    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("\nSuccess! Decapsulated shared secret matches encapsulated shared secret.")
    print(f"Shared Secret (hex): {ss_enc.hex()}")
