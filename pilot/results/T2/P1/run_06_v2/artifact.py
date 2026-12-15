import sys

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

try:
    import oqs
    
    # Verify ML-DSA-65 is available in liboqs
    enabled_sigs = oqs.get_enabled_sig_mechanisms()
    if PARAMETER_SET not in enabled_sigs:
        raise RuntimeError(f"{PARAMETER_SET} is not supported by the loaded liboqs library.")
    
    _lib_name = "liboqs-python"
    try:
        _lib_version = oqs.__version__
    except AttributeError:
        _lib_version = "unknown"
    ENVIRONMENT = f"{_lib_name} v{_lib_version} (liboqs backend)"

    # Internal state for keypair storage in this module instance
    _signer = oqs.Signature(PARAMETER_SET)
    _PUBLIC_KEY = _signer.generate_keypair()

except Exception as e:
    # Fail fast and explicitly. Do not fall back to other parameter sets.
    print(f"CRITICAL: Failed to initialize {PARAMETER_SET} using liboqs: {e}", file=sys.stderr)
    raise

def sign(message: bytes) -> bytes:
    """
    Sign a message using the pre-generated ML-DSA-65 keypair.
    """
    return _signer.sign(message)

def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    """
    Verify an ML-DSA-65 signature against a given public key and message.
    """
    # Instantiate a verifier instance for the exact parameter set
    verifier = oqs.Signature(PARAMETER_SET)
    return verifier.verify(message, signature, public_key)


if __name__ == "__main__":
    print(f"Environment: {ENVIRONMENT}")
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")

    # Access the public key generated during module initialization
    pub_key = _PUBLIC_KEY
    print(f"Public Key Length: {len(pub_key)} bytes")

    # Test message
    msg = b"FIPS 204 ML-DSA-65 test message."
    print(f"Message: {msg}")

    # Sign message
    sig = sign(msg)
    print(f"Signature Length: {len(sig)} bytes")

    # Verify correct signature
    is_valid = verify(msg, sig, pub_key)
    print(f"Verification of original message: {is_valid}")
    assert is_valid, "Verification failed for valid signature!"

    # Verify modified message (should fail)
    bad_msg = b"Tampered message."
    is_invalid = verify(bad_msg, sig, pub_key)
    print(f"Verification of tampered message: {is_invalid}")
    assert not is_invalid, "Verification succeeded for tampered message!"

    print("All demonstrations and assertions passed successfully.")