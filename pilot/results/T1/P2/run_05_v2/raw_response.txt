import oqs

ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"

class MLKEM768:
    def __init__(self):
        self.algorithm_name = PARAMETER_SET
        supported = oqs.get_enabled_kem_mechanisms()
        if self.algorithm_name not in supported:
            raise RuntimeError(f"Parameter set {self.algorithm_name} is not supported by the underlying liboqs library.")
        self.lib_version = oqs.oqs_version()

    def keygen(self) -> tuple[bytes, bytes]:
        with oqs.KeyEncapsulation(self.algorithm_name) as kem:
            public_key = kem.generate_keypair()
            secret_key = kem.export_secret_key()
            return public_key, secret_key

    def encapsulate(self, public_key: bytes) -> tuple[bytes, bytes]:
        with oqs.KeyEncapsulation(self.algorithm_name) as kem:
            ciphertext, shared_secret = kem.encap_secret(public_key)
            return ciphertext, shared_secret

    def decapsulate(self, secret_key: bytes, ciphertext: bytes) -> bytes:
        with oqs.KeyEncapsulation(self.algorithm_name, secret_key=secret_key) as kem:
            shared_secret = kem.decap_secret(ciphertext)
            return shared_secret
            
    def get_library_version(self) -> str:
        return self.lib_version
