import oqs

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

class MLDSA65Signer:
    """
    ML-DSA-65 signature wrapper using liboqs-python.
    """
    def __init__(self):
        # Verify that the exact parameter set is supported by the underlying liboqs build
        supported = oqs.get_enabled_sig_mechanisms()
        if PARAMETER_SET not in supported:
            raise RuntimeError(f"Required parameter set {PARAMETER_SET} is not supported by the available liboqs library.")
        
        self.lib_version = oqs.oqs_version()
        self.sig_name = PARAMETER_SET

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """
        Generates a public and private key pair for ML-DSA-65.
        Returns:
            (public_key, private_key) as a tuple of bytes.
        """
        with oqs.Signature(self.sig_name) as signer:
            public_key = signer.generate_keypair()
            private_key = signer.export_secret_key()
            return public_key, private_key

    def sign(self, message: bytes, private_key: bytes) -> bytes:
        """
        Signs a message using the ML-DSA-65 private key.
        """
        with oqs.Signature(self.sig_name, secret_key=private_key) as signer:
            signature = signer.sign(message)
            return signature

    def verify(self, message: bytes, signature: bytes, public_key: bytes) -> bool:
        """
        Verifies a signature against a message and ML-DSA-65 public key.
        """
        with oqs.Signature(self.sig_name) as verifier:
            is_valid = verifier.verify(message, signature, public_key)
            return is_valid

    def get_library_info(self) -> dict:
        """
        Returns the underlying library name and version used.
        """
        return {
            "library": "liboqs",
            "version": self.lib_version
        }

def sign(message: bytes, private_key: bytes) -> bytes:
    """
    Convenience function to sign a message using ML-DSA-65.
    """
    signer = MLDSA65Signer()
    return signer.sign(message, private_key)

def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    """
    Convenience function to verify a signature using ML-DSA-65.
    """
    signer = MLDSA65Signer()
    return signer.verify(message, signature, public_key)
