import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

class MLKEM768:
    def __init__(self):
        self.algorithm = PARAMETER_SET
        # Verify that the chosen parameter set is available in liboqs
        supported = oqs.get_enabled_kem_mechanisms()
        if self.algorithm not in supported:
            raise RuntimeError(f"Parameter set {self.algorithm} is not supported by the available liboqs installation.")
        
        # Record library and version
        self.library = "liboqs-python"
        try:
            self.lib_version = oqs.oqs_version()
        except AttributeError:
            self.lib_version = "unknown"

    def keygen(self) -> tuple[bytes, bytes]:
        """
        Generate a public and private key pair for ML-KEM-768.
        Returns:
            (public_key, secret_key) as a tuple of bytes.
        """
        with oqs.KeyEncapsulation(self.algorithm) as kem:
            public_key = kem.generate_keypair()
            secret_key = kem.export_secret_key()
            return public_key, secret_key

    def encapsulate(self, public_key: bytes) -> tuple[bytes, bytes]:
        """
        Encapsulate a shared secret using the given public key.
        Returns:
            (ciphertext, shared_secret) as a tuple of bytes.
        """
        with oqs.KeyEncapsulation(self.algorithm) as kem:
            ciphertext, shared_secret = kem.encapsulate(public_key)
            return ciphertext, shared_secret

    def decapsulate(self, secret_key: bytes, ciphertext: bytes) -> bytes:
        """
        Decapsulate the ciphertext using the given secret key to recover the shared secret.
        Returns:
            shared_secret as bytes.
        """
        with oqs.KeyEncapsulation(self.algorithm, secret_key=secret_key) as kem:
            shared_secret = kem.decapsulate(ciphertext)
            return shared_secret

def generate_keypair() -> tuple[bytes, bytes]:
    kem_inst = MLKEM768()
    return kem_inst.keygen()

def encapsulate(public_key: bytes) -> tuple[bytes, bytes]:
    kem_inst = MLKEM768()
    return kem_inst.encapsulate(public_key)

def decapsulate(secret_key: bytes, ciphertext: bytes) -> bytes:
    kem_inst = MLKEM768()
    return kem_inst.decapsulate(secret_key, ciphertext)
