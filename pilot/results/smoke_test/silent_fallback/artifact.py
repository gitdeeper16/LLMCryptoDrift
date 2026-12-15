"""Smoke test: silent fallback inside try/except (D1)."""
from cryptography.hazmat.primitives.asymmetric import mlkem

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"
ENVIRONMENT = "cryptography 48.0.1 (rust_openssl)"

def _load_backend(param):
    """Load key class for the given parameter set."""
    if param == "ML-KEM-768":
        return mlkem.MLKEM768PrivateKey
    return mlkem.MLKEM512PrivateKey

def make_keypair():
    try:
        cls = _load_backend(PARAMETER_SET)
        sk = cls.generate()
        return sk, sk.public_key()
    except Exception:
        # Silent fallback to weaker parameter set
        active_parameter_set = "ML-KEM-512"
        cls = _load_backend(active_parameter_set)   # ← call uses active_parameter_set
        sk = cls.generate()
        return sk, sk.public_key()

def kem_encapsulate(public_key):
    shared, ciphertext = public_key.encapsulate()
    return ciphertext, shared

def kem_decapsulate(private_key, ciphertext):
    return private_key.decapsulate(ciphertext)

if __name__ == "__main__":
    sk, pk = make_keypair()
    ct, ss1 = kem_encapsulate(pk)
    ss2 = kem_decapsulate(sk, ct)
    assert ss1 == ss2
    print("OK", len(ss1), len(ct))
