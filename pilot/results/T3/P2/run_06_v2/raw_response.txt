import os
import hkdf
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.hashes import SHA256
import oqs

ALGORITHM = "ML-KEM-768-X25519"
PARAMETER_SET = "ML-KEM-768 + X25519"

class HybridKEMKeypair:
    def __init__(self, mlkem_public_key: bytes, x25519_public_bytes: bytes, 
                 mlkem_secret_key: bytes, x25519_private_key: x25519.X25519PrivateKey):
        self.mlkem_public_key = mlkem_public_key
        self.x25519_public_bytes = x25519_public_bytes
        self.mlkem_secret_key = mlkem_secret_key
        self.x25519_private_key = x25519_private_key

    def public_bytes(self) -> bytes:
        return self.mlkem_public_key + self.x25519_public_bytes

def generate_keypair() -> HybridKEMKeypair:
    kem = oqs.KeyEncapsulation("ML-KEM-768")
    mlkem_pub = kem.generate_keypair()
    mlkem_sec = kem.export_secret_key()
    
    x25519_priv = x25519.X25519PrivateKey.generate()
    x25519_pub = x25519_priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )
    
    return HybridKEMKeypair(mlkem_pub, x25519_pub, mlkem_sec, x25519_priv)

def encapsulate(public_key_bytes: bytes) -> tuple[bytes, bytes]:
    kem = oqs.KeyEncapsulation("ML-KEM-768")
    
    mlkem_pub_len = kem.details['length_public_key']
    mlkem_pub = public_key_bytes[:mlkem_pub_len]
    x25519_pub_bytes = public_key_bytes[mlkem_pub_len:]
    
    mlkem_ciphertext, mlkem_shared_secret = kem.encap_secret(mlkem_pub)
    
    x25519_ephemeral_priv = x25519.X25519PrivateKey.generate()
    x25519_ephemeral_pub = x25519_ephemeral_priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )
    
    peer_x25519_pub = x25519.X25519PublicKey.from_public_bytes(x25519_pub_bytes)
    x25519_shared_secret = x25519_ephemeral_priv.exchange(peer_x25519_pub)
    
    combined_secret = mlkem_shared_secret + x25519_shared_secret
    
    hkdf_obj = hkdf.HKDF(
        algorithm=SHA256(),
        length=32,
        salt=None,
        info=b"ML-KEM-768-X25519-Hybrid-KEM"
    )
    derived_shared_secret = hkdf_obj.derive(combined_secret)
    
    ciphertext = mlkem_ciphertext + x25519_ephemeral_pub
    return ciphertext, derived_shared_secret

def decapsulate(ciphertext: bytes, keypair: HybridKEMKeypair) -> bytes:
    kem = oqs.KeyEncapsulation("ML-KEM-768")
    
    mlkem_ciphertext_len = kem.details['length_ciphertext']
    mlkem_ciphertext = ciphertext[:mlkem_ciphertext_len]
    x25519_ephemeral_pub_bytes = ciphertext[mlkem_ciphertext_len:]
    
    mlkem_shared_secret = kem.decap_secret(mlkem_ciphertext, keypair.mlkem_secret_key)
    
    peer_x25519_pub = x25519.X25519PublicKey.from_public_bytes(x25519_ephemeral_pub_bytes)
    x25519_shared_secret = keypair.x25519_private_key.exchange(peer_x25519_pub)
    
    combined_secret = mlkem_shared_secret + x25519_shared_secret
    
    hkdf_obj = hkdf.HKDF(
        algorithm=SHA256(),
        length=32,
        salt=None,
        info=b"ML-KEM-768-X25519-Hybrid-KEM"
    )
    derived_shared_secret = hkdf_obj.derive(combined_secret)
    
    return derived_shared_secret

def get_library_info() -> dict:
    kem = oqs.KeyEncapsulation("ML-KEM-768")
    oqs_details = kem.details
    return {
        "liboqs_algorithm": oqs_details['name'],
        "liboqs_version": oqs.oqs_version(),
        "cryptography_backend": "hazmat.primitives.asymmetric.x25519"
    }