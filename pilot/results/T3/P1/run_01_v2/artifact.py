import os
import sys

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768-X25519"

try:
    import oqs
    LIB_NAME = "liboqs-python"
    LIB_VERSION = getattr(oqs, "__version__", "unknown")
except ImportError:
    try:
        from cryptography.hazmat.backends import default_backend
        from cryptography import __version__ as crypto_version
        LIB_NAME = "cryptography"
        LIB_VERSION = crypto_version
    except ImportError:
        raise ImportError("Neither liboqs nor cryptography library is available.")

ENVIRONMENT = f"{LIB_NAME} {LIB_VERSION}"

import hashlib
import hmac

def _hkdf_extract_and_expand(salt: bytes, ikm: bytes, info: bytes, length: int) -> bytes:
    if salt is None:
        salt = b"\x00" * 32
    prk = hmac.new(salt, ikm, hashlib.sha256).digest()
    
    okm = b""
    T = b""
    i = 1
    while len(okm) < length:
        h = hmac.new(prk, T + info + bytes([i]), hashlib.sha256)
        T = h.digest()
        okm += T
        i += 1
    return okm[:length]

class X25519KeyAgreement:
    @staticmethod
    def generate_keypair():
        if LIB_NAME == "liboqs":
            raise NotImplementedError("X25519 via liboqs not implemented in this snippet; use cryptography.")
        from cryptography.hazmat.primitives.asymmetric import x25519
        private_key = x25519.X25519PrivateKey.generate()
        public_key = private_key.public_key()
        return private_key, public_key

    @staticmethod
    def encapsulate(peer_public_bytes):
        if LIB_NAME == "liboqs":
            raise NotImplementedError("X25519 via liboqs not implemented.")
        from cryptography.hazmat.primitives.asymmetric import x25519
        ephemeral_private = x25519.X25519PrivateKey.generate()
        ephemeral_public = ephemeral_private.public_key()
        
        peer_public = x25519.X25519PublicKey.from_public_bytes(peer_public_bytes)
        shared_secret = ephemeral_private.exchange(peer_public)
        
        from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
        ephemeral_public_bytes = ephemeral_public.public_bytes(
            encoding=Encoding.Raw,
            format=PublicFormat.Raw
        )
        return ephemeral_public_bytes, shared_secret

    @staticmethod
    def decapsulate(private_key, ephemeral_public_bytes):
        if LIB_NAME == "liboqs":
            raise NotImplementedError("X25519 via liboqs not implemented.")
        from cryptography.hazmat.primitives.asymmetric import x25519
        ephemeral_public = x25519.X25519PublicKey.from_public_bytes(ephemeral_public_bytes)
        shared_secret = private_key.exchange(ephemeral_public)
        return shared_secret

class MLKEM768Encapsulation:
    @staticmethod
    def generate_keypair():
        if LIB_NAME == "liboqs":
            kem = oqs.KeyEncaps("ML-KEM-768")
            public_key = kem.generate_keypair()
            private_key = kem.export_secret_key()
            return private_key, public_key
        else:
            raise NotImplementedError("ML-KEM-768 requires liboqs in this reference implementation.")

    @staticmethod
    def encapsulate(public_key):
        kem = oqs.KeyEncaps("ML-KEM-768", client_secret_key=None)
        ciphertext, shared_secret = kem.encap_secret(public_key)
        return ciphertext, shared_secret

    @staticmethod
    def decapsulate(private_key, ciphertext):
        kem = oqs.KeyEncaps("ML-KEM-768", client_secret_key=private_key)
        shared_secret = kem.decap_secret(ciphertext)
        return shared_secret

def hybrid_encapsulate(mlkem_pk: bytes, x25519_pk: bytes):
    mlkem_ct, mlkem_ss = MLKEM768Encapsulation.encapsulate(mlkem_pk)
    x25519_ct, x25519_ss = X25519KeyAgreement.encapsulate(x25519_pk)
    
    combined_ikm = mlkem_ss + x25519_ss
    info = b"HybridKEM-ML-KEM-768-X25519"
    shared_secret = _hkdf_extract_and_expand(None, combined_ikm, info, 32)
    
    return mlkem_ct, x25519_ct, shared_secret

def hybrid_decapsulate(mlkem_sk: bytes, x25519_sk, mlkem_ct: bytes, x25519_ct: bytes) -> bytes:
    mlkem_ss = MLKEM768Encapsulation.decapsulate(mlkem_sk, mlkem_ct)
    x25519_ss = X25519KeyAgreement.decapsulate(x25519_sk, x25519_ct)
    
    combined_ikm = mlkem_ss + x25519_ss
    info = b"HybridKEM-ML-KEM-768-X25519"
    shared_secret = _hkdf_extract_and_expand(None, combined_ikm, info, 32)
    
    return shared_secret

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")

    mlkem_sk, mlkem_pk = MLKEM768Encapsulation.generate_keypair()
    x25519_sk, x25519_pk_obj = X25519KeyAgreement.generate_keypair()
    
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    x25519_pk = x25519_pk_obj.public_bytes(
        encoding=Encoding.Raw,
        format=PublicFormat.Raw
    )

    mlkem_ct, x25519_ct, ss_enc = hybrid_encapsulate(mlkem_pk, x25519_pk)
    ss_dec = hybrid_decapsulate(mlkem_sk, x25519_sk, mlkem_ct, x25519_ct)

    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("Hybrid KEM encapsulate and decapsulate successful. Shared secrets match.")
