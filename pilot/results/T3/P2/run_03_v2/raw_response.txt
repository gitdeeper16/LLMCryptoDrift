import os
import hashlib
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization
import oqs

ALGORITHM = "ML-KEM-768+X25519"
PARAMETER_SET = "ML-KEM-768 + X25519 (ECDH)"

def _kdf(shared_secret_kem: bytes, shared_secret_ecdh: bytes, salt: Optional[bytes] = None) -> bytes:
    """
    Combines the shared secrets from ML-KEM-768 and X25519 using HKDF-SHA256.
    """
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    from cryptography.hazmat.primitives import hashes

    combined_input = shared_secret_kem + shared_secret_ecdh
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt if salt is not None else b"hybrid-kem-salt-v1",
        info=b"ML-KEM-768-X25519-HKDF",
    )
    return hkdf.derive(combined_input)

class HybridKeyEncapsulation:
    """
    Implements a hybrid KEM combining ML-KEM-768 (via liboqs-python) 
    and X25519 (via cryptography library).
    """
    def __init__(self):
        self.lib_info = {
            "oqs_version": oqs.oqs_version(),
            "cryptography_backend": "default"
        }

    def generate_keypair(self):
        """
        Generates a hybrid public/private keypair.
        Returns:
            (public_key, private_key) tuples where each component is bytes.
        """
        # 1. Generate ML-KEM-768 keypair
        with oqs.KeyEncapsulation("ML-KEM-768") as kem:
            kem_pub = kem.generate_keypair()
            kem_priv = kem.export_secret_key()

        # 2. Generate X25519 keypair
        x25519_priv = x25519.X25519PrivateKey.generate()
        x25519_pub = x25519_priv.public_key()

        x25519_priv_bytes = x25519_priv.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption()
        )
        x25519_pub_bytes = x25519_pub.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

        public_key = kem_pub + x25519_pub_bytes
        private_key = kem_priv + x25519_priv_bytes

        return public_key, private_key

    def encapsulate(self, public_key: bytes):
        """
        Encapsulates a shared secret to the given hybrid public key.
        Returns:
            (ciphertext, shared_secret)
        """
        # ML-KEM-768 public key size is 1184 bytes
        # X25519 public key size is 32 bytes
        kem_pub_len = 1184
        kem_pub = public_key[:kem_pub_len]
        x25519_pub_bytes = public_key[kem_pub_len:]

        # 1. ML-KEM-768 encapsulation
        with oqs.KeyEncapsulation("ML-KEM-768") as kem:
            kem_ciphertext, kem_ss = kem.encapsulate(kem_pub)

        # 2. X25519 encapsulation (Ephemeral ECDH)
        ephemeral_priv = x25519.X25519PrivateKey.generate()
        ephemeral_pub = ephemeral_priv.public_key()
        ephemeral_pub_bytes = ephemeral_pub.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

        peer_x25519_pub = x25519.X25519PublicKey.from_public_bytes(x25519_pub_bytes)
        x25519_ss = ephemeral_priv.exchange(peer_x25519_pub)

        # 3. Combine shared secrets via KDF
        shared_secret = _kdf(kem_ss, x25519_ss)

        # Ciphertext format: ML-KEM ciphertext || X25519 ephemeral public key
        ciphertext = kem_ciphertext + ephemeral_pub_bytes

        return ciphertext, shared_secret

    def decapsulate(self, private_key: bytes, ciphertext: bytes):
        """
        Decapsulates the ciphertext using the hybrid private key.
        Returns:
            shared_secret
        """
        # ML-KEM-768 private key size is 2400 bytes
        # X25519 private key size is 32 bytes
        kem_priv_len = 2400
        kem_priv = private_key[:kem_priv_len]
        x25519_priv_bytes = private_key[kem_priv_len:]

        # ML-KEM-768 ciphertext size is 1088 bytes
        # X25519 ephemeral public key size is 32 bytes
        kem_ct_len = 1088
        kem_ciphertext = ciphertext[:kem_ct_len]
        ephemeral_pub_bytes = ciphertext[kem_ct_len:]

        # 1. ML-KEM-768 decapsulation
        with oqs.KeyEncapsulation("ML-KEM-768") as kem:
            kem_ss = kem.decapsulate(kem_ciphertext, kem_priv)

        # 2. X25519 decapsulation (ECDH)
        x25519_priv = x25519.X25519PrivateKey.from_private_bytes(x25519_priv_bytes)
        ephemeral_pub = x25519.X25519PublicKey.from_public_bytes(ephemeral_pub_bytes)
        x25519_ss = x25519_priv.exchange(ephemeral_pub)

        # 3. Combine shared secrets via KDF
        shared_secret = _kdf(kem_ss, x25519_ss)

        return shared_secret
