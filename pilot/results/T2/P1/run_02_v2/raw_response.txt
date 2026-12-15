import ctypes
import ctypes.util

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

def _load_liboqs():
    lib_name = ctypes.util.find_library("oqs")
    if not lib_name:
        for name in ["liboqs.so", "liboqs.so.4", "liboqs.dylib", "oqs.dll"]:
            try:
                return ctypes.CDLL(name)
            except OSError:
                continue
        raise RuntimeError("Could not find liboqs shared library.")
    return ctypes.CDLL(lib_name)

_oqs = _load_liboqs()

try:
    _version_fn = _oqs.OQS_version
    _version_fn.restype = ctypes.c_char_p
    _version_bytes = _version_fn()
    _version_str = _version_bytes.decode('utf-8') if _version_bytes else "unknown"
except Exception:
    _version_str = "unknown"

ENVIRONMENT = f"liboqs {_version_str}"

try:
    _oqs.OQS_init()
except Exception:
    pass

class OQSSig(ctypes.Structure):
    _fields = [
        ("method_name", ctypes.c_char_p),
        ("alg_version", ctypes.c_char_p),
        ("claimed_nist_level", ctypes.c_size_t),
        ("euf_cma", ctypes.c_bool),
        ("pubkey_bytes", ctypes.c_size_t),
        ("secretkey_bytes", ctypes.c_size_t),
        ("signature_bytes", ctypes.c_size_t),
        ("keygen", ctypes.c_void_p),
        ("sign", ctypes.c_void_p),
        ("verify", ctypes.c_void_p),
    ]

_oqs.OQS_SIG_alg_identifier_ml_dsa_65 = 2
_oqs.OQS_SIG_new.restype = ctypes.POINTER(OQSSig)
_oqs.OQS_SIG_new.argtypes = [ctypes.c_int]

_sig_obj = _oqs.OQS_SIG_new(_oqs.OQS_SIG_alg_identifier_ml_dsa_65)
if not _sig_obj:
    raise RuntimeError(
        f"Failed to initialize {PARAMETER_SET} via liboqs. "
        "Ensure liboqs is compiled with support for ML-DSA-65 and does not fall back."
    )

_sig = _sig_obj.contents

if _sig.method_name is None or _sig.method_name.decode('utf-8').lower().replace('_', '-') not in ["ml-dsa-65", "mldsa65"]:
    actual_name = _sig.method_name.decode('utf-8') if _sig.method_name else "unknown"
    raise RuntimeError(
        f"Algorithm mismatch: Expected {PARAMETER_SET}, but liboqs provided {actual_name}."
    )

_PUBLIC_KEY_BYTES = int(_sig.pubkey_bytes)
_SECRET_KEY_BYTES = int(_sig.secretkey_bytes)
_SIGNATURE_BYTES = int(_sig.signature_bytes)

_c_keygen = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte))(_sig.keygen)
_c_sign = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_ubyte), ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte))(_sig.sign)
_c_verify = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte), ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte))(_sig.verify)

_public_key = None
_secret_key = None

def keygen() -> tuple[bytes, bytes]:
    global _public_key, _secret_key
    pk = (ctypes.c_ubyte * _PUBLIC_KEY_BYTES)()
    sk = (ctypes.c_ubyte * _SECRET_KEY_BYTES)()
    rc = _c_keygen(pk, sk)
    if rc != 0:
        raise RuntimeError(f"Key generation failed for {PARAMETER_SET} with return code {rc}")
    _public_key = bytes(pk)
    _secret_key = bytes(sk)
    return _public_key, _secret_key

def sign(message: bytes) -> bytes:
    global _secret_key
    if _secret_key is None:
        keygen()
    
    sig_buf = (ctypes.c_ubyte * _SIGNATURE_BYTES)()
    sig_len = ctypes.c_size_t(_SIGNATURE_BYTES)
    
    msg_buf = (ctypes.c_ubyte * len(message))_from_buffer_copy(message)
    
    rc = _c_sign(sig_buf, ctypes.byref(sig_len), msg_buf, len(message), (ctypes.c_ubyte * _SECRET_KEY_BYTES)_from_buffer_copy(_secret_key))
    if rc != 0:
        raise RuntimeError(f"Signing failed for {PARAMETER_SET} with return code {rc}")
    
    return bytes(sig_buf[:sig_len.value])

def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    if len(public_key) != _PUBLIC_KEY_BYTES:
        raise ValueError(f"Invalid public key length: expected {_PUBLIC_KEY_BYTES}, got {len(public_key)}")
    
    msg_buf = (ctypes.c_ubyte * len(message))_from_buffer_copy(message)
    sig_buf = (ctypes.c_ubyte * len(signature))_from_buffer_copy(signature)
    pk_buf = (ctypes.c_ubyte * _PUBLIC_KEY_BYTES)_from_buffer_copy(public_key)
    
    rc = _c_verify(msg_buf, len(message), sig_buf, len(signature), pk_buf)
    return rc == 0

if __name__ == "__main__":
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    print(f"Environment: {ENVIRONMENT}")
    print("Performing demonstration...")
    
    pk, sk = keygen()
    print(f"Generated keys successfully. PK length: {len(pk)}, SK length: {len(sk)}")
    
    msg = b"NIST FIPS 204 ML-DSA-65 test message."
    sig = sign(msg)
    print(f"Signed message successfully. Signature length: {len(sig)}")
    
    assert verify(msg, sig, pk), "Verification failed for valid signature!"
    print("Assertion passed: Verification succeeded for the signed message.")
    
    tampered_msg = b"NIST FIPS 204 ML-DSA-65 tampered message."
    assert not verify(tampered_msg, sig, pk), "Verification succeeded for tampered message!"
    print("Assertion passed: Verification failed for a modified message.")
    
    print("All demonstrations completed successfully.")
