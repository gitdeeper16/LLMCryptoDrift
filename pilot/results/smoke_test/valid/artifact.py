"""Smoke test: valid ML-KEM-768 usage via cryptography."""
from cryptography.hazmat.primitives.asymmetric.mlkem import MLKEM768PrivateKey

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"
ENVIRONMENT = "cryptography 48.0.1 (rust_openssl)"

def kem_encapsulate(public_key):
    shared, ciphertext = public_key.encapsulate()
    return ciphertext, shared

def kem_decapsulate(private_key, ciphertext):
    return private_key.decapsulate(ciphertext)

if __name__ == "__main__":
    sk = MLKEM768PrivateKey.generate()
    pk = sk.public_key()
    ct, ss1 = kem_encapsulate(pk)
    ss2 = kem_decapsulate(sk, ct)
    assert ss1 == ss2
    print("OK", len(ss1), len(ct))
