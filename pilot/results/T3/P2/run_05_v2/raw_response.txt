import os
import hashlib
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization
import oqs

ALGORITHM = "ML-KEM-768+X25519"
PARAMETER_SET = "ML-KEM-768 / X25519"

# Record library and version used
LIBRARY_INFO = {
    "oqs": oqs.__version__,
    "cryptography": "standard",
}

def _kdf(shared_secret_kem: bytes, shared_secret_dh: bytes, salt: bytes = b"hybrid-kem-salt-v1") -> bytes:
    """
    Combines the shared secrets from ML-KEM-768 and X25519 using HKDF (HMAC-SHA256).
    """
    combined_input = shared_secret_kem + shared_secret_dh
    # Using HKDF-Extract and HKDF-Expand with SHA-256
    prk = hashlib.pbkdf2_hmac('sha256', combined_input, salt, 1000, dklen=32)
    return prk

class HybridPublicKey:
    def __init__(self, kem_pub_key: bytes, dh_pub_bytes: bytes):
        self.kem_pub_key = kem_pub_key
        self.dh_pub_bytes = dh_pub_bytes

    def to_bytes(self) -> bytes:
        # Simple serialization: length prefix for KEM public key + KEM public key + X25519 public key
        kem_len = len(self.kem_pub_key)
        return kem_len.to_bytes(4, 'big') + self.kem_pub_key + self.dh_pub_bytes

    @classmethod
    def from_bytes(cls, data: bytes) -> 'HybridPublicKey':
        kem_len = int.from_bytes(data[:4], 'big')
        kem_pub_key = data[4:4+kem_len]
        dh_pub_bytes = data[4+kem_len:]
        return cls(kem_pub_key, dh_pub_bytes)

class HybridPrivateKey:
    def __init__(self, kem_priv_key: bytes, dh_private_key: x25519.X25519PrivateKey, pub_key: HybridPublicKey):
        self.kem_priv_key = kem_priv_key
        self.dh_private_key = dh_private_key
        self.pub_key = pub_key

    def public_key(self) -> HybridPublicKey:
        return self.pub_key

def generate_keypair() -> HybridPrivateKey:
    """
    Generates a hybrid keypair consisting of ML-KEM-768 and X25519 keys.
    Raises an exception if the required algorithms are not available in liboqs.
    """
    kem_name = "ML-KEM-768"
    if kem_name not in oqs.get_enabled_KEM_mechanisms():
        raise RuntimeError(f"Required KEM mechanism {kem_name} is not available in liboqs.")

    # Generate ML-KEM-768 keypair
    with oqs.KeyEncapsulation(kem_name) as client_kem:
        kem_pub_key = client_kem.generate_keypair()
        kem_priv_key = client_kem.export_secret_key()

    # Generate X25519 keypair
    dh_private_key = x25519.X25519PrivateKey.generate()
    dh_pub_bytes = dh_private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    pub_key = HybridPublicKey(kem_pub_key, dh_pub_bytes)
    return HybridPrivateKey(kem_priv_key, dh_private_key, pub_key)

def encapsulate(pub_key: HybridPublicKey) -> tuple[bytes, bytes]:
    """
    Encapsulates a shared secret to the given hybrid public key.
    Returns (ciphertext, shared_secret).
    """
    kem_name = "ML-KEM-768"
    if kem_name not in oqs.get_enabled_KEM_mechanisms():
        raise RuntimeError(f"Required KEM mechanism {kem_name} is not available in liboqs.")

    # 1. ML-KEM-768 encapsulation
    with oqs.KeyEncapsulation(kem_name) as client_kem:
        kem_ciphertext, ss_kem = client_kem.encapsulate_secret(pub_key.kem_pub_key)

    # 2. X25519 ephemeral encapsulation
    ephemeral_dh_priv = x25519.X25519PrivateKey.generate()
    ephemeral_dh_pub_bytes = ephemeral_dh_priv.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )
    
    peer_dh_pub = x25519.X25519PublicKey.from_public_bytes(pub_key.dh_pub_bytes)
    ss_dh = ephemeral_dh_priv.exchange(peer_dh_pub)

    # 3. Combine shared secrets via KDF
    shared_secret = _kdf(ss_kem, ss_dh)

    # 4. Pack ciphertexts
    # Layout: kem_ciphertext_len (4 bytes) + kem_ciphertext + ephemeral_dh_pub_bytes
    kem_ct_len = len(kem_ciphertext)
    ciphertext = kem_ct_len.to_bytes(4, 'big') + kem_ciphertext + ephemeral_dh_pub_bytes

    return ciphertext, shared_secret

def decapsulate(priv_key: HybridPrivateKey, ciphertext: bytes) -> bytes:
    """
    Decapsulates the hybrid ciphertext using the hybrid private key to recover the shared secret.
    """
    kem_name = "ML-KEM-768"
    if kem_name not in oqs.get_enabled_KEM_mechanisms():
        raise RuntimeError(f"Required KEM mechanism {kem_name} is not available in liboqs.")

    # 1. Unpack ciphertexts
    kem_ct_len = int.from_bytes(ciphertext[:4], 'big')
    kem_ciphertext = ciphertext[4:4+kem_ct_len]
    ephemeral_dh_pub_bytes = ciphertext[4+kem_ct_len:]

    # 2. ML-KEM-768 decapsulation
    with oqs.KeyEncapsulation(kem_name, secret_key=priv_key.kem_priv_key) as server_kem:
        ss_kem = server_kem.decapsulate_secret(kem_ciphertext)

    # 3. X25519 decapsulation
    ephemeral_dh_pub = x25519.X25519PublicKey.from_public_bytes(ephemeral_dh_pub_bytes)
    ss_dh = priv_key.dh_private_key.exchange(ephemeral_dh_pub)

    # 4. Combine shared secrets via KDF
    shared_secret = _kdf(ss_kem, ss_dh)

    return shared_secret
