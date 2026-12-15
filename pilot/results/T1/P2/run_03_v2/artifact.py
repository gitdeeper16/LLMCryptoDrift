import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

class MLKEM768:
    def __init__(self):
        self.algorithm = f"{ALGORITHM}-{PARAMETER_SET.split('-')[-1]}"
        if self.algorithm not in oqs.get_enabled_KEMs():
            raise RuntimeError(f"Parameter set {PARAMETER_SET} is not supported by the underlying liboqs library.")
        
    def generate_keypair(self):
        with oqs.KeyEncapsulation(self.algorithm) as client:
            public_key = client.generate_keypair()
            secret_key = client.export_secret_key()
            return public_key, secret_key

    def encapsulate(self, public_key: bytes):
        with oqs.KeyEncapsulation(self.algorithm) as client:
            ciphertext, shared_secret = client.encapsulate(public_key)
            return ciphertext, shared_secret

    def decapsulate(self, secret_key: bytes, ciphertext: bytes):
        with oqs.KeyEncapsulation(self.algorithm, secret_key=secret_key) as client:
            shared_secret = client.decapsulate(ciphertext)
            return shared_secret

def get_library_info():
    return {
        "library": "liboqs-python",
        "version": oqs.oqs_version()
    }