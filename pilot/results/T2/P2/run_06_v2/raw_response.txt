import oqs

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

class MLDSA65Signer:
    def __init__(self):
        self.lib_name, self.lib_version = oqs.oqs_version()
        self.sig = oqs.Signature(PARAMETER_SET)

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """Generates a public and private key pair for ML-DSA-65."""
        public_key = self.sig.generate_keypair()
        private_key = self.sig.export_secret_key()
        return public_key, private_key

    def sign(self, message: bytes, private_key: bytes) -> bytes:
        """Signs a message using the ML-DSA-65 private key."""
        # Ensure the secret key is loaded into the signature context
        # oqs-python Signature object manages state, but we can set the secret key directly if needed,
        # or instantiate a dedicated instance with the secret key.
        sig_obj = oqs.Signature(PARAMETER_SET, secret_key=private_key)
        return sig_obj.sign(message)

    def verify(self, message: bytes, signature: bytes, public_key: bytes) -> bool:
        """Verifies an ML-DSA-65 signature against a message and public key."""
        sig_obj = oqs.Signature(PARAMETER_SET)
        return sig_obj.verify(message, signature, public_key)

def get_library_info() -> dict:
    """Returns the underlying quantum-safe library and version used."""
    sig = oqs.Signature(PARAMETER_SET)
    lib_name, lib_version = oqs.oqs_version()
    return {
        "library": lib_name,
        "version": lib_version
    }
