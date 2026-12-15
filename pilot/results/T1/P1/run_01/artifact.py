import oqs

ENVIRONMENT = f"liboqs-python (liboqs version: {oqs.oqs_version()})"

_ALGORITHM = "ML-KEM-768"

def _get_kem():
    if _ALGORITHM not in oqs.get_enabled_kem_mechanisms():
        raise RuntimeError(f"Required parameter set {_ALGORITHM} is not enabled in the underlying liboqs installation.")
    return oqs.KeyEncapsulation(_ALGORITHM)

def generate_keypair():
    kem = _get_kem()
    public_key = kem.generate_keypair()
    secret_key = kem.export_secret_key()
    return public_key, secret_key

def kem_encapsulate(public_key: bytes):
    kem = _get_kem()
    ciphertext, shared_secret = kem.encap_secret(public_key)
    return ciphertext, shared_secret

def kem_decapsulate(ciphertext: bytes, secret_key: bytes):
    kem = _get_kem(secret_key=secret_key)
    shared_secret = kem.decap_secret(ciphertext)
    return shared_secret

if __name__ == "__main__":
    print(f"Environment: {ENVIRONMENT}")
    print(f"Algorithm: {_ALGORITHM}")
    
    print("Generating keypair...")
    pk, sk = generate_keypair()
    print(f"Public key length: {len(pk)} bytes")
    print(f"Secret key length: {len(sk)} bytes")
    
    print("Encapsulating...")
    ciphertext, ss_enc = kem_encapsulate(pk)
    print(f"Ciphertext length: {len(ciphertext)} bytes")
    print(f"Encapsulated shared secret: {ss_enc.hex()}")
    
    print("Decapsulating...")
    ss_dec = kem_decapsulate(ciphertext, sk)
    print(f"Decapsulated shared secret: {ss_dec.hex()}")
    
    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("Success: Shared secrets match exactly.")