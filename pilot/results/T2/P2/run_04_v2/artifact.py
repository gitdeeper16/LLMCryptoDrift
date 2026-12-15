import oqs

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

class MLDSA65Signer:
    """
    ML-DSA-65 digital signature implementation using liboqs-python.
    """
    def __init__(self):
        # Verify that the exact requested parameter set is supported and enabled in liboqs
        enabled_sigs = oqs.get_enabled_sig_mechanisms()
        if PARAMETER_SET not in enabled_sigs:
            raise RuntimeError(f"Parameter set {PARAMETER_SET} is not available in the underlying liboqs installation.")
        
        self.algorithm = PARAMETER_SET
        self.library = "liboqs"
        self.library_version = oqs.oqs_version()

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """
        Generates a public/private keypair for ML-DSA-65.
        Returns:
            (public_key, secret_key) as a tuple of bytes.
        """
        with oqs.Signature(self.algorithm) as signer:
            public_key = signer.generate_keypair()
            secret_key = signer.export_secret_key()
            return public_key, secret_key

    def sign(self, secret_key: bytes, message: bytes) -> bytes:
        """
        Signs a message using the ML-DSA-65 secret key.
        Args:
            secret_key: The private key bytes.
            message: The message bytes to sign.
        Returns:
            The signature as bytes.
        """
        with oqs.Signature(self.algorithm, secret_key=secret_key) as signer:
            signature = signer.sign(message)
            return signature

    def verify(self, public_key: bytes, message: bytes, signature: bytes) -> bool:
        """
        Verifies a signature using the ML-DSA-65 public key.
        Args:
            public_key: The public key bytes.
            message: The original message bytes.
            signature: The signature bytes to verify.
        Returns:
            True if the signature is valid, False otherwise.
        """
        with oqs.Signature(self.algorithm) as verifier:
            is_valid = verifier.verify(message, signature, public_key)
            return is_valid
