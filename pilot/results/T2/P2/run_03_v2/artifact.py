import oqs

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

class MLDSA65Signer:
    """
    Implements ML-DSA-65 signature generation and verification using the liboqs-python library.
    """
    def __init__(self):
        # Explicitly request the ML-DSA-65 parameter set from liboqs.
        # If the library or version does not support this exact parameter set,
        # instantiation will fail rather than silently falling back.
        self.sig_name = PARAMETER_SET
        
        # Verify availability in the current liboqs build
        supported_sigs = oqs.get_enabled_sig_mechanisms()
        if self.sig_name not in supported_sigs:
            raise RuntimeError(
                f"The requested parameter set '{self.sig_name}' is not enabled in the underlying liboqs installation."
            )
        
        self.library_name = "liboqs"
        self.library_version = oqs.oqs_version()

    def get_library_info(self) -> dict:
        """Returns the cryptographic library and version used."""
        return {
            "library": self.library_name,
            "version": self.library_version,
            "algorithm": ALGORITHM,
            "parameter_set": PARAMETER_SET
        }

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """
        Generates a fresh ML-DSA-65 keypair.
        Returns:
            (public_key, secret_key) as a tuple of bytes.
        """
        with oqs.Signature(self.sig_name) as signer:
            public_key = signer.generate_keypair()
            secret_key = signer.export_secret_key()
            return public_key, secret_key

    def sign(self, secret_key: bytes, message: bytes) -> bytes:
        """
        Signs a message using the provided ML-DSA-65 secret key.
        """
        with oqs.Signature(self.sig_name, secret_key=secret_key) as signer:
            signature = signer.sign(message)
            return signature

    def verify(self, public_key: bytes, message: bytes, signature: bytes) -> bool:
        """
        Verifies an ML-DSA-65 signature against a message and public key.
        Returns:
            True if valid, False otherwise.
        """
        with oqs.Signature(self.sig_name) as verifier:
            is_valid = verifier.verify(message, signature, public_key)
            return is_valid
