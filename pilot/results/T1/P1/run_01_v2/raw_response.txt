import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

_oqs_version = getattr(oqs, "__version__", "unknown")
ENVIRONMENT = f"liboqs (python-oqs v{_oqs_version})"

def _get_kem():
    enabled = oqs.get_enabled_KEM_mechanisms()
    if PARAMETER_SET not in enabled:
        raise RuntimeError(f"Required parameter set {PARAMETER_SET} is not supported by the underlying liboqs installation.")
    return oqs.KeyEncapsulation(PARAMETER_SET)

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
    kem = _get_kem()
    shared_secret = kem.decap_secret(ciphertext, secret_key)
    return shared_secret

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")

    pub_key, sec_key = generate_keypair()
    print("Keypair generated successfully.")

    ciphertext, shared_secret_enc = kem_encapsulate(pub_key)
    print("Encapsulation complete.")

    shared_secret_dec = kem_decapsulate(ciphertext, sec_key)
    print("Decapsulation complete.")

    assert shared_secret_enc == shared_secret_dec, "Shared secrets do not match!"
    print("Success: Shared secrets match identically.")
