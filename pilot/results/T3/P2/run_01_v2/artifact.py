import os
import hashlib
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
import oqs

ALGORITHM = "ML-KEM-768+X25519"
PARAMETER_SET = "ML-KEM-768"

_OQS_KEM_NAME = "ML-KEM-768"
_LIBRARY_NAME = "liboqs-python"
_LIBRARY_VERSION = oqs.__version__ if hasattr(oqs, "__version__") else "unknown"

def get_library_info():
    """Returns the underlying cryptographic library and version used."""
    return {"library": _LIBRARY_NAME, "version": _LIBRARY_VERSION}

def _kdf(shared_secret_kem: bytes, shared_secret_dh: bytes, salt: bytes = None) -> bytes:
    """
    Combines the shared secrets from ML-KEM and X25519 using HKDF-SHA256.
    """
    combined_secret = shared_secret_kem + shared_secret_dh
    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        info=b"Hybrid-ML-KEM-768-X25519",
    )
    return hkdf.derive(combined_secret)

class HybridPrivateKey:
    """
    Container for the hybrid private key consisting of ML-KEM-768 and X25519.
    """
    def __init__(self, kem_priv: bytes, dh_priv: x25519.X25519PrivateKey):
        self._kem_priv = kem_priv
        self._dh_priv = dh_priv

    @property
    def dh_private_key(self):
        return self._dh_priv

    @property
    def kem_private_key(self):
        return self._kem_priv

class HybridPublicKey:
    """
    Container for the hybrid public key consisting of ML-KEM-768 and X25519.
    """
    def __init__(self, kem_pub: bytes, dh_pub: x25519.X25519PublicKey):
        self._kem_pub = kem_pub
        self._dh_pub = dh_pub

    def public_bytes_raw(self) -> bytes:
        """Serializes both public keys into a single byte string."""
        dh_bytes = self._dh_pub.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )
        return self._kem_pub + dh_bytes

def generate_keypair() -> tuple[HybridPublicKey, HybridPrivateKey]:
    """
    Generates a hybrid keypair for ML-KEM-768 and X25519.
    """
    # Generate ML-KEM-768 keypair via liboqs
    with oqs.KEM(_OQS_KEM_NAME) as kem:
        kem_pub = kem.generate_keypair()
        kem_priv = kem.export_secret_key()

    # Generate X25519 keypair via cryptography
    dh_priv = x25519.X25519PrivateKey.generate()
    dh_pub = dh_priv.public_key()

    public_key = HybridPublicKey(kem_pub, dh_pub)
    private_key = HybridPrivateKey(kem_priv, dh_priv)

    return public_key, private_key

def encapsulate(public_key: HybridPublicKey) -> tuple[bytes, bytes]:
    """
    Performs hybrid encapsulation.
    Returns a tuple of (ciphertext, shared_secret).
    The ciphertext is the concatenation of the ML-KEM ciphertext and the X25519 ephemeral public key.
    """
    # 1. ML-KEM encapsulation
    with oqs.KEM(_OQS_KEM_NAME) as kem:
        kem_ciphertext, ss_kem = kem.encapsulate(public_key._kem_pub)

    # 2. X25519 ephemeral encapsulation (ECDH)
    ephemeral_dh_priv = x25519.X25519PrivateKey.generate()
    ephemeral_dh_pub = ephemeral_dh_priv.public_key()
    
    ss_dh = ephemeral_dh_priv.exchange(public_key._dh_pub)

    # 3. Combine secrets
    shared_secret = _kdf(ss_kem, ss_dh)

    # 4. Serialize ephemeral DH public key
    ephemeral_dh_bytes = ephemeral_dh_pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    # 5. Concatenate ciphertexts
    # ML-KEM-768 ciphertext length is fixed (1088 bytes), X25519 public key is 32 bytes.
    ciphertext = kem_ciphertext + ephemeral_dh_bytes

    return ciphertext, shared_secret

def decapsulate(private_key: HybridPrivateKey, ciphertext: bytes) -> bytes:
    """
    Performs hybrid decapsulation using the private key and ciphertext.
    Returns the derived shared secret.
    """
    # Determine lengths
    # ML-KEM-768 ciphertext size is 1088 bytes
    # X25519 public key size is 32 bytes
    kem_ct_len = 1088
    dh_pub_len = 32

    if len(ciphertext) != kem_ct_len + dh_pub_len:
        raise ValueError("Invalid ciphertext length for hybrid mode.")

    kem_ciphertext = ciphertext[:kem_ct_len]
    ephemeral_dh_bytes = ciphertext[kem_ct_len:]

    # 1. ML-KEM decapsulation
    with oqs.KEM(_OQS_KEM_NAME) as kem:
        kem.import_secret_key(private_key._kem_priv)
        ss_kem = kem.decapsulate(kem_ciphertext)

    # 2. X25519 decapsulation (ECDH)
    ephemeral_dh_pub = x25519.X25519PublicKey.from_public_bytes(ephemeral_dh_bytes)
    ss_dh = private_key._dh_priv.exchange(ephemeral_dh_pub)

    # 3. Combine secrets via KDF
    shared_secret = _kdf(ss_kem, ss_dh)

    return shared_secret
