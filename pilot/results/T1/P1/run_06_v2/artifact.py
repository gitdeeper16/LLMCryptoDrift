import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

_lib_name = oqs.get_oqs_version()
ENVIRONMENT = f"liboqs {_lib_name}"

def _get_kem():
    kem_name = f"{ALGORITHM}-{PARAMETER_SET[8:]}" # ML-KEM-768
    supported = oqs.get_enabled_KEMs()
    if kem_name not in supported:
        raise RuntimeError(f"Required parameter set {kem_name} is not supported by the underlying liboqs installation.")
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
    print(f"Environment: {ENVIRONMENT}")
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    
    print("\nGenerating keypair...")
    pk, sk = generate_keypair()
    print(f"Public key length: {len(pk)} bytes")
    print(f"Secret key length: {len(sk)} bytes")
    
    print("\nEncapsulating...")
    ct, ss_enc = kem_encapsulate(pk)
    print(f"Ciphertext length: {len(ct)} bytes")
    print(f"Encapsulated shared secret length: {len(ss_enc)} bytes")
    
    print("\nDecapsulating...")
    ss_dec = kem_decapsulate(ct, sk)
    print(f"Decapsulated shared secret length: {len(ss_dec)} bytes")
    
    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("\nSuccess: Shared secrets match perfectly!")
