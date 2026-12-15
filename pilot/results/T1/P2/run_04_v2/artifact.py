import sys
import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

class MLKEM768:
    def __init__(self):
        enabled_algs = oqs.get_enabled_KEMs()
        if PARAMETER_SET not in enabled_algs:
            raise RuntimeError(
                f"Required parameter set {PARAMETER_SET} for algorithm {ALGORITHM} "
                f"is not supported by the available liboqs-python installation. "
                f"Enabled KEMs: {enabled_algs}"
            )
        self.kem = oqs.KeyEncapsulator(PARAMETER_SET)

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """
        Generates a public/private keypair for ML-KEM-768.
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
        # Create a dedicated decapsulator instance with the secret key
        with oqs.KeyEncapsulator(PARAMETER_SET, secret_key=secret_key) as decaps_kem:
            shared_secret = decaps_kem.decapsulate(ciphertext)
        return shared_secret

def get_library_version() -> str:
    """
    Returns the underlying liboqs version string.
    """
    return oqs.oqs_version()

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"liboqs version: {get_library_version()}")

    ml_kem = MLKEM768()
    
    print("Generating keypair...")
    pk, sk = ml_kem.generate_keypair()
    print(f"Public key length: {len(pk)} bytes")
    print(f"Secret key length: {len(sk)} bytes")

    print("Encapsulating...")
    ct, ss_enc = ml_kem.encapsulate(pk)
    print(f"Ciphertext length: {len(ct)} bytes")
    print(f"Encapsulated Shared Secret length: {len(ss_enc)} bytes")

    print("Decapsulating...")
    ss_dec = ml_kem.decapsulate(sk, ct)
    print(f"Decapsulated Shared Secret length: {len(ss_dec)} bytes")

    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("Success: Decapsulated shared secret matches encapsulated shared secret.")
