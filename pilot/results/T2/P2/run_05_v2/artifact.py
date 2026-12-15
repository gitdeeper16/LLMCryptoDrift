import oqs

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

class MLDSA65Signer:
    def __init__(self):
        self.lib_name = "liboqs"
        self.lib_version = getattr(oqs, "__version__", "unknown")
        
        # Verify that the exact parameter set is available and supported
        enabled_sigs = oqs.get_enabled_sig_mechanisms()
        if PARAMETER_SET not in enabled_sigs:
            raise RuntimeError(
                f"Parameter set {PARAMETER_SET} is not supported or enabled in the underlying {self.lib_name} library."
            )
        
        self.sig = oqs.Signature(PARAMETER_SET)

    def generate_keypair(self) -> tuple[bytes, bytes]:
        """
        Generates a public and private key pair for ML-DSA-65.
        Returns:
            (public_key, private_key) as a tuple of bytes.
        """
        public_key = self.sig.generate_keypair()
        private_key = self.sig.export_secret_key()
        return public_key, private_key

    def sign(self, message: bytes, private_key: bytes) -> bytes:
        """
        Signs a message using the ML-DSA-65 private key.
        Args:
            message: The message bytes to sign.
            private_key: The secret key bytes.
        Returns:
            The signature bytes.
        """
        # Ensure we bind to the exact algorithm instance
        if self.sig.details['name'] != PARAMETER_SET:
            raise ValueError(f"Algorithm mismatch: expected {PARAMETER_SET}, got {self.sig.details['name']}")
        
        # Temporarily load the secret key or use it directly
        # In liboqs-python, Signature objects can sign if initialized or if secret key is set.
        # However, export_secret_key/generate_keypair manages state inside the Signature instance.
        # To be stateless per call or correctly scoped:
        sig_inst = oqs.Signature(PARAMETER_SET, secret_key=private_key)
        signature = sig_inst.sign(message)
        return signature

    def verify(self, message: bytes, signature: bytes, public_key: bytes) -> bool:
        """
        Verifies a signature against a message and public key.
        Args:
            message: The original message bytes.
            signature: The signature bytes.
            public_key: The public key bytes.
        Returns:
            True if valid, False otherwise.
        """
        if self.sig.details['name'] != PARAMETER_SET:
            raise ValueError(f"Algorithm mismatch: expected {PARAMETER_SET}, got {self.sig.details['name']}")
            
        sig_inst = oqs.Signature(PARAMETER_SET)
        is_valid = sig_inst.verify(message, signature, public_key)
        return is_valid

def generate_keypair() -> tuple[bytes, bytes]:
    signer = MLDSA65Signer()
    return signer.generate_keypair()

def sign(message: bytes, private_key: bytes) -> bytes:
    signer = MLDSA65Signer()
    return signer.sign(message, private_key)

def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    signer = MLDSA65Signer()
    return signer.verify(message, signature, public_key)
