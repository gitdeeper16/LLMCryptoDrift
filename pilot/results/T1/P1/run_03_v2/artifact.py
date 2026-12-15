import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

ENVIRONMENT = f"liboqs-python v{oqs.__version__}" if hasattr(oqs, "__version__") else "liboqs"

def _get_kem():
    enabled = oqs.get_enabled_KEMs()
    if PARAMETER_SET not in enabled:
        raise RuntimeError(f"Parameter set {PARAMETER_SET} is not enabled or supported in the current liboqs build.")
    return oqs.KeyEncapsulation(PARAMETER_SET)

def keygen():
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
        shared_secret = kem.decapsulate(ciphertext, secret_key)
        return shared_secret

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")
    
    print("\nGenerating keypair...")
    pk, sk = keygen()
    
    print("Encapsulating...")
    ct, ss_enc = kem_encapsulate(pk)
    
    print("Decapsulating...")
    ss_dec = kem_decapsulate(ct, sk)
    
    assert ss_enc == ss_dec, "Shared secrets do not match!"
    print("Success! Shared secrets match.")
    print(f"Shared Secret (hex): {ss_enc.hex()}")