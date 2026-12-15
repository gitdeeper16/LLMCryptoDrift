# Deployment Policy

**LLMCryptoDrift — An Empirical Framework for Auditing Post-Quantum
Cryptographic Implementation Drift in LLM-Assisted Code Generation**

DOI (reserved): [10.5281/zenodo.25233092](https://doi.org/10.5281/zenodo.25233092)

---

## Overview

This repository contains an **empirical pilot study**, not a software
application. "Deployment" here refers to publishing the study and its
associated records.

---

## Publication Steps

1. **Final review** — verify that the 36 artifacts, their verdicts
   (`verdict.json` and `verdict_v02.json`), the frozen semantic contracts,
   and the metadata are consistent.
2. **Zenodo upload** — upload the manuscript and supporting material
   (`PROJECT_SUMMARY.md`, `pilot/PILOT_v0.1_REPORT.md`,
   `pilot/PILOT_v0.2_COMPARATIVE_REPORT.md`, `pilot/METHODOLOGY.md`,
   the 36 artifacts + verdicts, and the acceptance tests).
3. **Pre-registration** — AsPredicted #332,017: https://aspredicted.org/s4f44y.pdf
4. **DOI registration** — the reserved Zenodo DOI `10.5281/zenodo.25233092`
   is registered when the Zenodo upload is published.
   Figshare DOI `10.6084/m9.figshare.35326201` is published.
4. **Preprint** — optionally submit to arXiv (cs.CR, cs.SE).
5. **Journal submission** — submit to a peer-reviewed venue.

---

## What "deployment" does NOT mean here

- No web application is deployed.
- No package is published to PyPI.
- No CI pipeline builds binaries.
- No Docker container is built.
- The 36 artifacts are **not** deployed code; they are **study data**.

---

## Versioning

- Study versions: `v0.1`, `v0.2`, `v0.3`…
- Pilot v0.1 and v0.2 are closed releases.
- v0.3 is deferred (see `PROJECT_SUMMARY.md` §13).
- The Zenodo DOI `10.5281/zenodo.25233092` refers to the current release
  (v0.2). Future versions receive new DOIs (concept DOI remains stable).

---

© 2026 Samir Baladi · Ronin Institute / Rite of Renaissance
