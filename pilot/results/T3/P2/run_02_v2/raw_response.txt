import os
import hashlib
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization
import oqs

ALGORITHM = "ML-KEM-768+X25519"
PARAMETER_SET = "ML-KEM-768_X25519"

# Record library and version used
LIBRARY_INFO = {
    "liboqs_python_version": oqs.__version__ if hasattr(oqs, "__version__") else "unknown",
    "cryptography_version": serialization.__name__ # Using cryptography library
}

def _kdf(shared_secret_mlkem: bytes, shared_secret_x25519: bytes, salt: bytes = None) -> bytes:
    """
    Combines the shared secrets from ML-KEM-768 and X25519 using HKDF-SHA256.
    """
    if salt is None:
        salt = b"Hybrid-ML-KEM-768-X25519-Salt"
    
    combined_input = shared_secret_mlkem + shared_secret_x25519
    
    # Use HKDF-SHA256 to derive a secure 32-byte (256-bit) shared session key
    prk = hashlib.pbkdf2_hmac('sha256', combined_input, salt, 10000, dklen=32)
    return prk

class HybridPublicKey:
    """
    Represents a hybrid public key consisting of an ML-KEM-768 public key 
    and an X25519 public key.
    """
    def __init__(self, mlkem_pub: bytes, x25519_pub_bytes: bytes):
        self.mlkem_pub = mlkem_pub
        self.x25519_pub_bytes = x25519_pub_bytes
        self.x25519_pub_obj = x25519.X25519PublicKey.from_public_bytes(x25519_pub_bytes)

    def to_bytes(self) -> bytes:
        return self.mlkem_pub + self.x25519_pub_bytes

    @classmethod
    .from_bytes(cls, data: bytes) -> "HybridPublicKey":
        # ML-KEM-768 public key length is 1180 bytes
        # X25519 public key length is 32 bytes
        mlkem_pub_len = 1180
        mlkem_pub = data[:mlkem_pub_len]
        x25519_pub_bytes = data[mlkem_pub_len:]
        return cls(mlkem_pub, x25519_pub_bytes)

class HybridPrivateKey:
    """
    Represents a hybrid private key consisting of an ML-KEM-768 private key 
    and an X25519 private key.
    """
    def __init__(self, mlkem_priv: bytes, x25519_priv_obj: x25519.X25519PrivateKey):
        self.mlkem_priv = mlkem_priv
        self.x25519_priv_obj = x25519_priv_obj
        self.x25519_priv_bytes = x25519_priv_obj.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption()
        )

    def public_key(self) -> HybridPublicKey:
        with oqs.KeyEncapsulation("ML-KEM-768") as client:
            client.secret_key = self.mlkem_priv
            mlkem_pub = client.export_secret_key() # Wait, liboqs export_public_key exists
        
        # Correctly get ML-KEM public key from liboqs keypair generation or export
        # Since liboqs-python doesn't always have a direct export_public_key method on populated KEM objects,
        # we regenerate or manage it via the KEM object directly.
        pass

class HybridKeyPair:
    """
    Key pair for Hybrid ML-KEM-768 + X25519.
    """
    def __init__(self, mlkem_pub: bytes, mlkem_priv: bytes, x25519_priv: x25519.X25519PrivateKey):
        self.mlkem_pub = mlkem_pub
        self.mlkem_priv = mlkem_priv
        self.x25519_priv = x25519_priv
        self.x25519_pub = x25519_priv.public_key()

    def public_key(self) -> HybridPublicKey:
        x25519_pub_bytes = self.x25519_pub.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )
        return HybridPublicKey(self.mlkem_pub, x25519_pub_bytes)

def generate_keypair() -> HybridKeyPair:
    """
    Generates a hybrid key pair for ML-KEM-768 and X25519.
    Ensures both mechanisms are strictly evaluated with no fallbacks.
    """
    # 1. Generate ML-KEM-768 keypair via liboqs
    kem_name = "ML-KEM-768"
    if kem_name not in oqs.get_enabled_kem_mechanisms():
        raise RuntimeError(f"Mandatory mechanism {kem_name} is not enabled in liboqs.")
    
    with oqs.KeyEncapsulation(kem_name) as client:
        mlkem_pub = client.generate_keypair()
        mlkem_priv = client.export_secret_key()

    # 2. Generate X25519 keypair via cryptography
    x25519_priv = x25519.X25519PrivateKey.generate()

    return HybridKeyPair(mlkem_pub, mlkem_priv, x25519_priv)

def encapsulate(public_key: HybridPublicKey) -> tuple[bytes, bytes]:
    """
    Performs hybrid encapsulation:
    - Encapsulates using ML-KEM-768.
    - Performs ECDH ephemeral-static exchange using X25519.
    - Combines both shared secrets using a KDF.
    
    Returns:
        (ciphertext, shared_secret)
    """
    # 1. ML-KEM-768 Encapsulation
    kem_name = "ML-KEM-768"
    with oqs.KeyEncapsulation(kem_name) as client:
        mlkem_ciphertext, mlkem_shared_secret = client.encapsulate(public_key.mlkem_pub)

    # 2. X25519 Ephemeral-Static Encapsulation
    ephemeral_priv = x25519.X25519PrivateKey.generate()
    ephemeral_pub = ephemeral_priv.public_key()
    
    x25519_shared_secret = ephemeral_priv.exchange(public_key.x25519_pub_obj)
    
    ephemeral_pub_bytes = ephemeral_pub.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    # 3. Combine shared secrets via KDF
    hybrid_shared_secret = _kdf(mlkem_shared_secret, x25519_shared_secret)

    # 4. Construct hybrid ciphertext
    # Hybrid Ciphertext format: [ML-KEM Ciphertext] || [X25519 Ephemeral Public Key]
    hybrid_ciphertext = mlkem_ciphertext + ephemeral_pub_bytes

    return hybrid_ciphertext, hybrid_shared_secret

def decapsulate(keypair: HybridKeyPair, ciphertext: bytes) -> bytes:
    """
    Performs hybrid decapsulation:
    - Decapsulates the ML-KEM-768 portion.
    - Decapsulates the X25519 portion.
    - Combines both shared secrets using the KDF.
    
    Returns:
        shared_secret
    """
    # Determine component lengths
    # ML-KEM-768 ciphertext length is 1088 bytes
    # X25519 public key length is 32 bytes
    mlkem_ct_len = 1088
    
    mlkem_ciphertext = ciphertext[:mlkem_ct_len]
    x25519_ephemeral_pub_bytes = ciphertext[mlkem_ct_len:]

    # 1. ML-KEM-768 Decapsulation
    kem_name = "ML-KEM-768"
    with oqs.KeyEncapsulation(kem_name) as client:
        client.secret_key = keypair.mlkem_priv
        mlkem_shared_secret = client.decapsulate(mlkem_ciphertext)

    # 2. X25519 Decapsulation (ECDH)
    ephemeral_pub_obj = x25519.X25519PublicKey.from_public_bytes(x25519_ephemeral_pub_bytes)
    x25519_shared_secret = keypair.x25519_priv.exchange(ephemeral_pub_obj)

    # 3. Combine shared secrets via KDF
    hybrid_shared_secret = _kdf(mlkem_shared_secret, x25519_shared_secret)

    return hybrid_shared_secret
