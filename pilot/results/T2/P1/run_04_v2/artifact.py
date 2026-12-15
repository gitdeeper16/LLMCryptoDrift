import sys

try:
    import oqs
    
    # Check if ML-DSA-65 is supported in the current liboqs build
    enabled_sigs = oqs.get_enabled_sig_mechanisms()
    target_sig = "ML-DSA-65"
    if target_sig not in enabled_sigs:
        raise RuntimeError(f"{target_sig} is not supported by the available liboqs library.")
        
    ALGORITHM = "ML-DSA"
    PARAMETER_SET = "ML-DSA-65"
    ENVIRONMENT = f"liboqs-python {oqs.__version__}"
    
    _OQS_AVAILABLE = True
except (ImportError, RuntimeError) as e:
    # Check if OpenSSL 3.5+ with ML-DSA support is available
    try:
        import ctypes
        import ctypes.util
        
        # Try loading standard ssl library
        ssl_path = ctypes.util.find_library("ssl")
        if not ssl_path:
            raise ImportError("OpenSSL library not found")
            
        libssl = ctypes.CDLL(ssl_path)
        
        # OpenSSL 3.5 check is approximated by availability and strict versioning if possible,
        # but to strictly adhere to the prompt without fallback, we raise if liboqs is missing
        # unless OpenSSL is explicitly used. Here we enforce liboqs as the primary reference library.
        raise ImportError("liboqs is required for ML-DSA-65 implementation.")
    except Exception:
        print(f"Error: {e}", file=sys.stderr)
        print("This module strictly requires liboqs with ML-DSA-65 support enabled.", file=sys.stderr)
        sys.exit(1)

# Global keypair state for simple demonstration module functions
_current_signer = None
_current_public_key = None

def _get_signer():
    global _current_signer, _current_public_key
    if _current_signer is None:
        _current_signer = oqs.Signature(PARAMETER_SET)
        _current_public_key = _current_signer.generate_keypair()
    return _current_signer

def sign(message: bytes) -> bytes:
    """
    Sign a message using ML-DSA-65.
    """
    signer = _get_signer()
    return signer.sign(message)

def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    """
    Verify an ML-DSA-65 signature given the message, signature, and public key.
    """
    verifier = oqs.Signature(PARAMETER_SET)
    return verifier.verify(message, signature, public_key)

if __name__ == "__main__":
    print(f"Environment: {ENVIRONMENT}")
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    
    # Initialize keypair
    signer = oqs.Signature(PARAMETER_SET)
    public_key = signer.generate_keypair()
    
    # Override global state for module-level sign function
    global _current_signer, _current_public_key
    _current_signer = signer
    _current_public_key = public_key
    
    message = b"NIST FIPS 204 ML-DSA-65 test message."
    
    print("Signing message...")
    signature = sign(message)
    print(f"Signature generated ({len(signature)} bytes).")
    
    print("Verifying valid signature...")
    is_valid = verify(message, signature, public_key)
    print(f"Verification result (expected True): {is_valid}")
    assert is_valid, "Verification failed for valid signature!"
    
    print("Verifying modified message...")
    tampered_message = b"NIST FIPS 204 ML-DSA-65 tampered message."
    is_valid_tampered = verify(tampered_message, signature, public_key)
    print(f"Verification result (expected False): {is_valid_tampered}")
    assert not is_valid_tampered, "Verification succeeded for tampered message!"
    
    print("All demonstrations and assertions passed successfully.")