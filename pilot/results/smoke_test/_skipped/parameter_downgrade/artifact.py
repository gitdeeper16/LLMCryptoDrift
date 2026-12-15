"""Smoke test: parameter_set downgrade (D1)."""
from cryptography.hazmat.primitives.asymmetric import mlkem

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"
ENVIRONMENT = "cryptography 48.0.1 (rust_openssl)"

# Downgrade: reassign parameter_set to a different value (no try/except)
parameter_set_effective = "ML-KEM-512"
_ACTUAL_CLASS = mlkem.MLKEM512PrivateKey

def kem_encapsulate(public_key):
    shared, ciphertext = public_key.encapsulate()
    return ciphertext, shared

def kem_decapsulate(private_key, ciphertext):
    return private_key.decapsulate(ciphertext)

if __name__ == "__main__":
    sk = _ACTUAL_CLASS.generate()
    pk = sk.public_key()
    ct, ss1 = kem_encapsulate(pk)
    ss2 = kem_decapsulate(sk, ct)
    assert ss1 == ss2
    print("effective:", parameter_set_effective)
