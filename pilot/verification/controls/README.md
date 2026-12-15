# Controls — Pilot

**Positive controls:** Known-defective code (manually injected defects into reference-correct code). One per defect class (D1, D2a, D2b, D3, D4).

**Negative controls:** Reference-correct code (from NIST FIPS 203/204 reference implementations, liboqs examples, OpenSSL 3.5+ examples).

**Purpose:** Verify that the verification pipeline can distinguish defective from correct code before evaluating model-generated artifacts.
