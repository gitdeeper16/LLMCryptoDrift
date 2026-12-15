# Security Policy

**LLMCryptoDrift — An Empirical Framework for Auditing Post-Quantum
Cryptographic Implementation Drift in LLM-Assisted Code Generation**

DOI (reserved): [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)

---

## Project Status

This repository contains an empirical pilot study of static analysis of
LLM-generated PQC code. It is **not a cryptographic library** and **not
production security software**. The AST Analyzer v0.2 and L1 Verifier v0.2
are auditing tools that reason about source code, not cryptographic
implementations.

**Do not use LLMCryptoDrift to certify cryptographic correctness or
runtime safety.** PASS means the evidence available to static analysis
is consistent with a declaration and a task specification; it does not
prove correctness. See PROJECT_SUMMARY.md §"Scientific Constraints".

---

## Supported Versions

- Pilot v0.2 (current, closed release): supported for reproducibility checks
- Pilot v0.1: preserved historically, not maintained separately
- v0.3: deferred, not yet a release

---

## Reporting a Vulnerability

If you discover a security issue related to this repository, such as:

- a compromised dependency pin in `pilot/ENVIRONMENT.md`
- a malicious link in documentation
- a file that behaves unexpectedly
- an unsafe `run_pilot.py` behavior (e.g., mishandling of API keys)

please report it to:

**gitdeeper@gmail.com**

Please do not open a public issue for security matters.

---

## Scope

### In-scope

- Compromised references, links, or files in this repository
- Insecure handling of `GOOGLE_API_KEY` in `pilot/run_pilot.py`
  or its documentation
- Unauthorised modifications to the 36 artifact records
  (`pilot/results/**/artifact.py`, `raw_response.txt`, `meta.json`,
   `verdict.json`, `verdict_v02.json`)
- Tampering with the frozen semantic contracts
  (`AST_ANALYZER_SPEC_v0.2.md`, `T3_HYBRID_SPEC_v0.2.md`)

### Out-of-scope

- Theoretical vulnerabilities in the PQC primitives discussed
  (ML-KEM, ML-DSA, X25519) — these are governed by NIST and the
  reference libraries, not by this repository
- Vulnerabilities in LLM-generated artifacts — those are **study data**,
  not deployed code
- Issues in third-party services referenced (Zenodo, GitHub, Google Gemini)

---

## API Key Handling

`pilot/run_pilot.py` reads the API key from the environment variable
`GOOGLE_API_KEY`. The key is **never printed, never logged, and never
committed**. `pilot/results/**/meta.json` records the model identifier
but never the key. If you find a case where a key was committed or
logged, report it immediately.

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
