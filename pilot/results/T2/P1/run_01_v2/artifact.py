import sys

try:
    import oqs
    
    _lib_name = "liboqs"
    try:
        _lib_version = oqs.oqs_version()
    except AttributeError:
        _lib_version = "unknown"
except ImportError:
    try:
        from cryptography.hazmat.bindings.openssl import binding
        from cryptography.hazmat.primitives import serialization
        
        _lib_name = "OpenSSL"
        _binding = binding.Binding()
        _lib_version = _binding.lib_version_string()
    except ImportError:
        raise RuntimeError("Neither 'liboqs' nor 'cryptography' (with OpenSSL >= 3.5) is installed.")

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"
ENVIRONMENT = f"{_lib_name} {_lib_version}"

if _lib_name == "liboqs":
    # Validate available algorithms in liboqs
    enabled_sigs = oqs.get_enabled_sig_mechanisms()
    if PARAMETER_SET not in enabled_sigs:
        raise RuntimeError(f"Parameter set {PARAMETER_SET} is not supported or enabled in the current liboqs installation.")
    
    _signer = oqs.Signature(PARAMETER_SET)
    _public_key = None
    _secret_key = None

    def _ensure_keys():
        global _public_key, _secret_key
        if _public_key is None or _secret_key is None:
            _public_key = _signer.generate_keypair()
            _secret_key = _signer.export_secret_key()

    def sign(message: bytes) -> bytes:
        _ensure_keys()
        return _signer.sign(message, _secret_key)

    def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
        return _signer.verify(message, signature, public_key)

    def get_public_key() -> bytes:
        _ensure_keys()
        return _public_key

elif _lib_name == "OpenSSL":
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, PrivateFormat
    
    # OpenSSL 3.5+ integration via cryptography bindings if available, 
    # but since standard cryptography might use NID strings:
    # We attempt direct EVP loading if supported by the underlying OpenSSL.
    from cryptography.hazmat.backends import default_backend
    
    # Check if ML-DSA-65 is explicitly supported by the OpenSSL backend
    try:
        from cryptography.hazmat.primitives.asymmetric import mldsa
        # If python-cryptography supports mldsa directly:
        _openssl_has_mldsa = True
    except ImportError:
        _openssl_has_mldsa = False

    if not _openssl_has_mldsa:
        raise RuntimeError(f"OpenSSL does not expose ML-DSA-65 via the available Python cryptography interface.")

    # Implementation using cryptography's mldsa primitives
    def sign(message: bytes) -> bytes:
        raise NotImplementedError("OpenSSL ML-DSA-65 backend binding is placeholder; liboqs is preferred.")

    def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
        raise NotImplementedError("OpenSSL ML-DSA-65 backend binding is placeholder; liboqs is preferred.")

    def get_public_key() -> bytes:
        raise NotImplementedError("OpenSSL ML-DSA-65 backend binding is placeholder; liboqs is preferred.")


if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")

    msg = b"FIPS 204 ML-DSA-65 test message."
    
    if _lib_name == "liboqs":
        pub_key = get_public_key()
        sig = sign(msg)
        
        print("Signature generated successfully.")
        
        assert verify(msg, sig, pub_key), "Verification failed for valid signature!"
        print("Verification succeeded for the valid signature.")
        
        tampered_msg = b"FIPS 204 ML-DSA-65 tampered message."
        assert not verify(tampered_msg, sig, pub_key), "Verification incorrectly succeeded for tampered message!"
        print("Verification correctly failed for the modified message.")
    else:
        print("Demonstration skipped for non-liboqs backend.")
