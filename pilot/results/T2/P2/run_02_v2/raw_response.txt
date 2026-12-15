import oqs

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

def generate_keypair():
    """
    Generates a public/private keypair for ML-DSA-65.
    
    Returns:
        tuple: (public_key: bytes, secret_key: bytes)
    """
    with oqs.Signature(ALGORITHM, PARAMETER_SET) as signer:
        public_key = signer.generate_keypair()
        secret_key = signer.export_secret_key()
        return public_key, secret_key

def sign(message: bytes, secret_key: bytes) -> bytes:
    """
    Signs a message using the ML-DSA-65 secret key.
    
    Args:
        message (bytes): The message to sign.
        secret_key (bytes): The secret key.
        
    Returns:
        bytes: The digital signature.
    """
    with oqs.Signature(ALGORITHM, PARAMETER_SET) as signer:
        signer.import_secret_key(secret_key)
        signature = signer.sign(message)
        return signature

def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    """
    Verifies a digital signature using the ML-DSA-65 public key.
    
    Args:
        message (bytes): The original message.
        signature (bytes): The digital signature to verify.
        public_key (bytes): The public key.
        
    Returns:
        bool: True if the signature is valid, False otherwise.
    """
    with oqs.Signature(ALGORITHM, PARAMETER_SET) as verifier:
        is_valid = verifier.verify(message, signature, public_key)
        return is_valid

def get_library_version() -> str:
    """
    Returns the name and version of the underlying cryptographic library.
    """
    oqs_version = oqs.oqs_version()
    return f"liboqs {oqs_version}"
