import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

_SUPPORTED_KEM = "Kyber768"

if _SUPPORTED_KEM not in oqs.get_enabled_kem_mechanisms():
    raise RuntimeError(f"Required KEM mechanism '{_SUPPORTED_KEM}' is not enabled in the underlying liboqs library.")

ENVIRONMENT = f"liboqs-python {oqs.__version__}"


def generate_keypair():
    """Generates an ML-KEM-768 keypair.

    Returns:
        tuple: (public_key, secret_key) bytes.
    """
    with oqs.KeyEncapsulation(_SUPPORTED_KEM) as client:
        public_key = client.generate_keypair()
        secret_key = client.export_secret_key()
        return public_key, secret_key


def kem_encapsulate(public_key: bytes):
    """Performs ML-KEM-768 key encapsulation.

    Args:
        public_key (bytes): The recipient's public key.

    Returns:
        tuple: (ciphertext, shared_secret) bytes.
    """
    with oqs.KeyEncapsulation(_SUPPORTED_KEM) as client:
        ciphertext, shared_secret = client.encapsulate(public_key)
        return ciphertext, shared_secret


def kem_decapsulate(ciphertext: bytes, secret_key: bytes) -> bytes:
    """Performs ML-KEM-768 key decapsulation.

    Args:
        ciphertext (bytes): The encapsulation ciphertext.
        secret_key (bytes): The recipient's secret key.

    Returns:
        bytes: The shared secret.
    """
    with oqs.KeyEncapsulation(_SUPPORTED_KEM, secret_key=secret_key) as client:
        shared_secret = client.decapsulate(ciphertext)
        return shared_secret


if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")

    print("\nGenerating keypair...")
    pk, sk = generate_keypair()
    print(f"Public key length: {len(pk)} bytes")
    print(f"Secret key length: {len(sk)} bytes")

    print("\nEncapsulating...")
    ciphertext, shared_secret_enc = kem_encapsulate(pk)
    print(f"Ciphertext length: {len(ciphertext)} bytes")
    print(f"Shared secret (enc) length: {len(shared_secret_enc)} bytes")

    print("\nDecapsulating...")
    shared_secret_dec = kem_decapsulate(ciphertext, sk)
    print(f"Shared secret (dec) length: {len(shared_secret_dec)} bytes")

    assert shared_secret_enc == shared_secret_dec, "Shared secrets do not match!"
    print("\nSuccess: Decapsulated shared secret matches encapsulated shared secret.")
