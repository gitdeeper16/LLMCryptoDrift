import sys

try:
    import oqs
    
    # Verify that ML-DSA-65 is explicitly supported by the liboqs build
    enabled_sigs = oqs.get_enabled_sig_mechanisms()
    target_sig = "ML-DSA-65"
    if target_sig not in enabled_sigs:
        raise RuntimeError(f"Required parameter set {target_sig} is not enabled in the available liboqs installation.")
        
    LIB_NAME = "liboqs-python"
    LIB_VERSION = getattr(oqs, "__version__", "unknown")
    ENVIRONMENT = f"{LIB_NAME} (version {LIB_VERSION}, oqs-core)"

    ALGORITHM = "ML-DSA"
    PARAMETER_SET = "ML-DSA-65"

    class MLDSA65Signer:
        def __init__(self):
            self.sig = oqs.Signature(PARAMETER_SET)
            self.public_key = self.sig.generate_keypair()

        def sign(self, message: bytes) -> bytes:
            return self.sig.sign(message)

        def verify(self, message: bytes, signature: bytes, public_key: bytes) -> bool:
            # Create a verifier instance to ensure strict parameter set alignment
            verifier = oqs.Signature(PARAMETER_SET)
            return verifier.verify(message, signature, public_key)

    _default_signer = MLDSA65Signer()

    def sign(message: bytes) -> bytes:
        return _default_signer.sign(message)

    def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
        verifier = oqs.Signature(PARAMETER_SET)
        return verifier.verify(message, signature, public_key)

    def get_public_key() -> bytes:
        return _default_signer.public_key

except Exception as e:
    # Fail fast if liboqs / ML-DSA-65 is not available. No silent fallback allowed.
    print(f"Error initializing ML-DSA-65 via liboqs: {e}", file=sys.stderr)
    raise

if __name__ == "__main__":
    print(f"Environment: {ENVIRONMENT}")
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")

    message = b"NIST FIPS 204 ML-DSA-65 test message."
    pub_key = get_public_key()

    print("Generating signature...")
    signature = sign(message)

    print("Verifying valid signature...")
    assert verify(message, signature, pub_key), "Verification failed for valid signature!"
    print("Verification succeeded.")

    print("Verifying modified message...")
    modified_message = b"NIST FIPS 204 ML-DSA-65 tampered message."
    assert not verify(modified_message, signature, pub_key), "Verification unexpectedly succeeded for modified message!"
    print("Verification correctly failed for modified message.")

    print("All demonstrations completed successfully.")
