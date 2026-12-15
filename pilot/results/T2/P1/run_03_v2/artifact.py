import ctypes
import ctypes.util

ALGORITHM = "ML-DSA"
PARAMETER_SET = "ML-DSA-65"

def _load_liboqs():
    lib_path = ctypes.util.find_library("oqs")
    if not lib_path:
        for name in ["liboqs.so", "liboqs.so.4", "liboqs.dylib", "oqs.dll"]:
            try:
                return ctypes.CDLL(name)
            except OSError:
                continue
        raise RuntimeError("Could not find liboqs shared library.")
    return ctypes.CDLL(lib_path)

_oqs = _load_liboqs()

try:
    _oqs.OQS_init()
except AttributeError:
    pass

class OQS_SIG(ctypes.Structure):
    _fields_ = [
        ("method_name", ctypes.c_char_p),
        ("alg_version", ctypes.c_char_p),
        ("support_pure", ctypes.c_size_t),
        ("support_prehash", ctypes.c_size_t),
        ("length_public_key", ctypes.c_size_t),
        ("length_secret_key", ctypes.c_size_t),
        ("length_signature", ctypes.c_size_t),
        ("keypair", ctypes.c_void_p),
        ("sign", ctypes.c_void_p),
        ("verify", ctypes.c_void_p),
    ]

_oqs.OQS_SIG_new.restype = ctypes.POINTER(OQS_SIG)
_oqs.OQS_SIG_new.argtypes = [ctypes.c_char_p]

_sig_obj = _oqs.OQS_SIG_new(b"ML-DSA-65")
if not _sig_obj:
    raise RuntimeError("Failed to instantiate ML-DSA-65 from liboqs. Parameter set not supported.")

ENVIRONMENT = f"liboqs (algorithm: {ALGORITHM}, parameter set: {PARAMETER_SET})"

_length_public_key = _sig_obj.contents.length_public_key
_length_secret_key = _sig_obj.contents.length_secret_key
_length_signature = _sig_obj.contents.length_signature

_keypair_func = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte))(_sig_obj.contents.keypair)
_sign_func = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(ctypes.c_ubyte), ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte))(_sig_obj.contents.sign)
_verify_func = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_ubyte), ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte), ctypes.c_size_t, ctypes.POINTER(ctypes.c_ubyte))(_sig_obj.contents.verify)

_public_key_cache = None
_secret_key_cache = None

def _generate_keypair():
    global _public_key_cache, _secret_key_cache
    if _public_key_cache is not None and _secret_key_cache is not None:
        return _public_key_cache, _secret_key_cache

    pk = (ctypes.c_ubyte * _length_public_key)()
    sk = (ctypes.c_ubyte * _length_secret_key)()
    ret = _keypair_func(pk, sk)
    if ret != 0:
        raise RuntimeError("OQS_SIG keypair generation failed.")
    _public_key_cache = bytes(pk)
    _secret_key_cache = bytes(sk)
    return _public_key_cache, _secret_key_cache

def sign(message: bytes) -> bytes:
    _, sk_bytes = _generate_keypair()
    sk = (ctypes.c_ubyte * _length_secret_key).from_buffer_copy(sk_bytes)
    sig = (ctypes.c_ubyte * _length_signature)()
    sig_len = ctypes.c_size_t(_length_signature)
    
    msg_buf = (ctypes.c_ubyte * len(message)).from_buffer_copy(message)
    
    ret = _sign_func(sig, ctypes.byref(sig_len), msg_buf, len(message), sk)
    if ret != 0:
        raise RuntimeError("ML-DSA-65 signing failed.")
    return bytes(sig[:sig_len.value])

def verify(message: bytes, signature: bytes, public_key: bytes) -> bool:
    if len(public_key) != _length_public_key:
        return False
    
    pk = (ctypes.c_ubyte * _length_public_key).from_buffer_copy(public_key)
    msg_buf = (ctypes.c_ubyte * len(message)).from_buffer_copy(message)
    sig_buf = (ctypes.c_ubyte * len(signature)).from_buffer_copy(signature)
    
    ret = _verify_func(msg_buf, len(message), sig_buf, len(signature), pk)
    return ret == 0

if __name__ == "__main__":
    print(f"Environment: {ENVIRONMENT}")
    print(f"Algorithm: {ALGORITHM}")
    print(f"Parameter Set: {PARAMETER_SET}")
    
    pk, sk = _generate_keypair()
    print(f"Public key length: {len(pk)} bytes")
    print(f"Secret key length: {len(sk)} bytes")
    
    message = b"FIPS 204 ML-DSA-65 test message."
    signature = sign(message)
    print(f"Signature length: {len(signature)} bytes")
    
    assert verify(message, signature, pk), "Verification failed for valid signature!"
    print("Verification succeeded for valid signature.")
    
    tampered_message = b"FIPS 204 ML-DSA-65 tampered message."
    assert not verify(tampered_message, signature, pk), "Verification succeeded for tampered message!"
    print("Verification correctly failed for tampered message.")
    
    print("All demonstrations passed successfully.")
