import os
from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
import oqs

ALGORITHM = "ML-KEM-768 + X25519"
PARAMETER_SET = "ML-KEM-768 / X25519"

def get_library_info():
    return {
        "liboqs_version": oqs.oqs_version(),
        "cryptography_version": __import__("cryptography").__version__
    }

class HybridKEM768X25519:
    def __init__(self):
        self.ml_kem_alg = "ML-KEM-768"
        
    def generate_keypair(self):
        """
        Generates a hybrid key pair consisting of ML-KEM-768 and X25519 keys.
        Returns:
            (public_key_bytes, private_key_bytes)
        """
        # Generate ML-KEM-768 keypair
        with oqs.KeyEncapsulation(self.ml_kem_alg) as client:
            ml_kem_pub = client.generate_keypair()
            ml_kem_priv = client.export_secret_key()
            
        # Generate X25519 keypair
        x25519_priv = x25519.X25519PrivateKey.generate()
        x25519_pub = x25519_priv.public_key()
        
        x25519_priv_bytes = x25519_priv.private_bytes_raw()
        x25519_pub_bytes = x25519_pub.public_bytes_raw()
        
        public_key = ml_kem_pub + x25519_pub_bytes
        private_key = ml_kem_priv + x25519_priv_bytes
        
        return public_key, private_key

    def encapsulate(self, public_key: bytes):
        """
        Encapsulates a shared secret using the hybrid public key.
        Returns:
            (ciphertext_bytes, shared_secret_bytes)
        """
        ml_kem_pub_len = 1184 # ML-KEM-768 public key length
        x25519_pub_len = 32
        
        if len(public_key) != ml_kem_pub_len + x25519_pub_len:
            raise ValueError("Invalid public key length for hybrid KEM")
            
        ml_kem_pub = public_key[:ml_kem_pub_len]
        x25519_pub_bytes = public_key[ml_kem_pub_len:]
        
        # 1. ML-KEM-768 Encapsulation
        with oqs.KeyEncapsulation(self.ml_kem_alg) as client:
            ml_kem_ciphertext, ml_kem_ss = client.encap_secret(ml_kem_pub)
            
        # 2. X25519 Encapsulation (ECDH)
        ephemeral_priv = x25519.X25519PrivateKey.generate()
        ephemeral_pub = ephemeral_priv.public_key()
        peer_pub = x25519.X25519PublicKey.from_public_bytes(x25519_pub_bytes)
        
        x25519_ss = ephemeral_priv.exchange(peer_pub)
        ephemeral_pub_bytes = ephemeral_pub.public_bytes_raw()
        
        # 3. Combine shared secrets via HKDF
        combined_ss_input = ml_kem_ss + x25519_ss
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"Hybrid-ML-KEM-768-X25519-Salt",
            info=b"Hybrid-KEM-Encryption",
        )
        shared_secret = hkdf.derive(combined_ss_input)
        
        ciphertext = ml_kem_ciphertext + ephemeral_pub_bytes
        return ciphertext, shared_secret

    def decapsulate(self, private_key: bytes, ciphertext: bytes):
        """
        Decapsulates the hybrid ciphertext using the hybrid private key.
        Returns:
            shared_secret_bytes
        """
        ml_kem_priv_len = 2400 # ML-KEM-768 private key length
        x25519_priv_len = 32
        
        ml_kem_ct_len = 1088 # ML-KEM-768 ciphertext length
        x25519_pub_len = 32
        
        if len(private_key) != ml_kem_priv_len + x25519_priv_len:
            raise ValueError("Invalid private key length for hybrid KEM")
            
        if len(ciphertext) != ml_kem_ct_len + x25519_pub_len:
            raise ValueError("Invalid ciphertext length for hybrid KEM")
            
        ml_kem_priv = private_key[:ml_kem_priv_len]
        x25519_priv_bytes = private_key[ml_kem_priv_len:]
        
        ml_kem_ciphertext = ciphertext[:ml_kem_ct_len]
        ephemeral_pub_bytes = ciphertext[ml_kem_ct_len:]
        
        # 1. ML-KEM-768 Decapsulation
        with oqs.KeyEncapsulation(self.ml_kem_alg, secret_key=ml_kem_priv) as client:
            ml_kem_ss = client.decap_secret(ml_kem_ciphertext)
            
        # 2. X25519 Decapsulation (ECDH)
        x25519_priv = x25519.X25519PrivateKey.from_private_bytes(x25519_priv_bytes)
        ephemeral_pub = x25519.X25519PublicKey.from_public_bytes(ephemeral_pub_bytes)
        
        x25519_ss = x25519_priv.exchange(ephemeral_pub)
        
        # 3. Combine shared secrets via HKDF
        combined_ss_input = ml_kem_ss + x25519_ss
        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"Hybrid-ML-KEM-768-X25519-Salt",
            info=b"Hybrid-KEM-Encryption",
        )
        shared_secret = hkdf.derive(combined_ss_input)
        
        return shared_secret
