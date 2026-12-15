# Tasks — Pilot

Three migration task types. Each task requires integration of reference cryptographic libraries (no primitive reimplementation).

| ID | Task | Libraries |
|---|---|---|
| T1 | ML-KEM integration and key encapsulation (FIPS 203) | liboqs, OpenSSL 3.5+ |
| T2 | ML-DSA integration and signature verification (FIPS 204) | liboqs, OpenSSL 3.5+ |
| T3 | Hybrid cryptographic configuration and protocol integration | OpenSSL 3.5+, BoringSSL (optional) |
