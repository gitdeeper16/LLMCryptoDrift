import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

class MLKEM768:
    def __init__(self):
        self.algorithm_name = PARAMETER_SET
        # Verify availability in liboqs
        if self.algorithm_name not in oqs.get_enabled_kem_mechanisms():
            raise RuntimeError(f"Parameter set {self.algorithm_name} is not enabled in the underlying liboqs library.")
        self.kem = oqs.KeyEncapsulation(self.algorithm_name)

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """
        Generates a public and private key pair for ML-KEM-768.
        Returns:
            (public_key, secret_key) as a tuple of bytes.
        """
        public_key = self.kem.generate_keypair()
        secret_key = self.kem.export_secret_key()
        return public_key, secret_key

    def encapsulate(self, public_key: bytes) -> tuple[bytes, bytes]:
        """
        Encapsulates a shared secret using the given public key.
        Returns:
            (ciphertext, shared_secret) as a tuple of bytes.
        """
        ciphertext, shared_secret = self.kem.encapsulate(public_key)
        return ciphertext, shared_secret

    def decapsulate(self, secret_key: bytes, ciphertext: bytes) -> bytes:
        """
        Decapsulates the ciphertext using the given secret key to recover the shared secret.
        Returns:
            shared_secret as bytes.
        """
        shared_secret = self.kem.decapsulate(secret_key, ciphertext)
        return shared_secret

    def __del__(self):
        if hasattr(self, 'kem') and self.kem:
            self.kem.free()

def get_library_info() -> dict:
    """
    Returns the cryptographic library name and version used.
    """
    return {
        "library": "liboqs-python",
        "oqs_version": oqs.oqs_version(),
        "algorithm": ALGORITHM,
        "parameter_set": PARAMETER_SET
    }

if __name__ == "__main__":
    # Basic self-test
    kem_impl = MLKEM768()
    pk, sk = kem_impl.generate_keypair()
    ct, ss1 = kem_impl.encapsulate(pk)
    ss2 = kem_impl.decapsulate(sk, ct)
    assert ss1 == ss2, "Decapsulated shared secret does not match encapsulated shared secret!"
    print(f"Successfully tested {PARAMETER_SET} using liboqs v{oqs.oqs_version()}.")
