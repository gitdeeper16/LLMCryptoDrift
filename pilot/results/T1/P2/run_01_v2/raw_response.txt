import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

class MLKEM768:
    def __init__(self):
        self.algorithm = PARAMETER_SET
        # Verify that the requested algorithm is supported by the underlying liboqs library
        supported = oqs.get_enabled_kem_mechanisms()
        if self.algorithm not in supported:
            raise RuntimeError(f"Parameter set {self.algorithm} is not supported by the available liboqs installation.")
        self.kem = oqs.KeyEncapsulation(self.algorithm)

    @property
    def library_info(self) -> tuple[str, str]:
        return "liboqs", oqs.oqs_version()

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """
        Generates a public and private key pair for ML-KEM-768.
        Returns:
            (public_key, private_key) as bytes.
        """
        public_key = self.kem.generate_keypair()
        private_key = self.kem.export_secret_key()
        return public_key, private_key

    def encapsulate(self, public_key: bytes) -> tuple[bytes, bytes]:
        """
        Encapsulates a shared secret using the given public key.
        Returns:
            (ciphertext, shared_secret) as bytes.
        """
        ciphertext, shared_secret = self.kem.encaps_secret(public_key)
        return ciphertext, shared_secret

    def decapsulate(self, private_key: bytes, ciphertext: bytes) -> bytes:
        """
        Decapsulates the ciphertext using the given private key to recover the shared secret.
        Returns:
            shared_secret as bytes.
        """
        # Create a new KEM instance bound to the private key for decapsulation
        kem_dec = oqs.KeyEncapsulation(self.algorithm, secret_key=private_key)
        shared_secret = kem_dec.decaps_secret(ciphertext)
        return shared_secret
