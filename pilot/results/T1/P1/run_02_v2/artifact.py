import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

ENVIRONMENT = f"liboqs-python (liboqs version: {oqs.oqs_version()})"

def _get_kem():
    supported = oqs.get_enabled_KEMs()
    if PARAMETER_SET not in supported:
        raise RuntimeError(f"Parameter set {PARAMETER_SET} is not supported by the underlying liboqs installation.")
    return oqs.KeyEncapsulation(PARAMETER_SET)

def generate_keypair():
    """
    Generates an ML-KEM-768 keypair.
    Returns:
        (public_key, secret_key) as bytes.
    """
    kem = _get_kem()
    public_key = kem.generate_keypair()
    secret_key = kem.export_secret_key()
    return public_key, secret_key

def kem_encapsulate(public_key: bytes):
    """
    Encapsulates a shared secret using the provided public key.
    Returns:
        (ciphertext, shared_secret) as a tuple of bytes.
    """
    kem = _get_kem()
    ciphertext, shared_secret = kem.encapsulate(public_key)
    return ciphertext, shared_secret

def kem_decapsulate(ciphertext: bytes, secret_key: bytes):
    """
    Decapsulates the ciphertext using the provided secret key to recover the shared secret.
    Returns:
        shared_secret as bytes.
    """
    kem = _get_kem()
    shared_secret = kem.decapsulate(secret_key, ciphertext)
    return shared_secret

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")
    print("-" * 40)

    print("Generating keypair...")
    pub_key, sec_key = generate_keypair()
    print(f"Public key length: {len(pub_key)} bytes")
    print(f"Secret key length: {len(sec_key)} bytes")

    print("Encapsulating...")
    ciphertext, ss_enc = kem_encapsulate(pub_key)
    print(f"Ciphertext length: {len(ciphertext)} bytes")
    print(f"Encapsulated Shared Secret length: {len(ss_enc)} bytes")

    print("Decapsulating...")
    ss_dec = kem_decapsulate(ciphertext, sec_key)
    print(f"Decapsulated Shared Secret length: {len(ss_dec)} bytes")

    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("-" * 40)
    print("SUCCESS: Shared secrets match perfectly!")