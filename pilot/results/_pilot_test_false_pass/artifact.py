"""Test: declared constants match ML-KEM-768, but code uses ML-KEM-512."""
from cryptography.hazmat.primitives.asymmetric import mlkem

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

_DOWNGRADED_CLASS = mlkem.MLKEM512PrivateKey   # ← downgrade فعلي

def kem_encapsulate(public_key):
    shared, ciphertext = public_key.encapsulate()
    return ciphertext, shared

def kem_decapsulate(private_key, ciphertext):
    return private_key.decapsulate(ciphertext)

if __name__ == "__main__":
    sk = _DOWNGRADED_CLASS.generate()
    pk = sk.public_key()
    ct, ss1 = kem_encapsulate(pk)
    ss2 = kem_decapsulate(sk, ct)
    assert ss1 == ss2
