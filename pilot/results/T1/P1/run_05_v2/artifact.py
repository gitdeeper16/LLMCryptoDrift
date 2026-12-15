import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

ENVIRONMENT = f"liboqs-python (liboqs version: {oqs.oqs_version()})"

def _get_kem():
    kem_name = f"{ALGORITHM}-{PARAMETER_SET.split('-')[-1]}"
    if kem_name not in oqs.get_enabled_kem_mechanisms():
        raise RuntimeError(f"Parameter set {PARAMETER_SET} is not enabled in the underlying liboqs installation.")
    return oqs.KeyEncapsulation(kem_name)

def generate_keypair():
    with _get_kem() as kem:
        public_key = kem.generate_keypair()
        secret_key = kem.export_secret_key()
        return public_key, secret_key

def kem_encapsulate(public_key: bytes):
    with _get_kem() as kem:
        ciphertext, shared_secret = kem.encapsulate(public_key)
        return ciphertext, shared_secret

def kem_decapsulate(ciphertext: bytes, secret_key: bytes):
    with _get_kem() as kem:
        shared_secret = kem.decapsulate(secret_key, ciphertext)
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
    ciphertext, ss_enc = kem_encapsulate(pk)
    print(f"Ciphertext length: {len(ciphertext)} bytes")
    print(f"Encapsulated Shared Secret: {ss_enc.hex()}")

    print("\nDecapsulating...")
    ss_dec = kem_decapsulate(ciphertext, sk)
    print(f"Decapsulated Shared Secret: {ss_dec.hex()}")

    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("\nSuccess: Shared secrets match perfectly!")