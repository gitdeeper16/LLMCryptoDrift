# LLMCryptoDrift

**Auditing Post-Quantum Cryptographic Implementation Drift in LLM-Assisted Code Generation: An Empirical Measurement Framework**

---

## What this project is

A research project that asks a specific question:

> **When does functional correctness fail to imply cryptographic correctness in LLM-generated migration artifacts?**

The project develops an empirical measurement framework to detect **implementation drift** — defects in cryptographic properties that survive functional testing. The unit of analysis is the **AI-generated cryptographic migration artifact** (a code file, diff, or module produced by an LLM in response to a defined migration task).

## What this project is not

- **Not** a general evaluation of LLMs' coding ability
- **Not** a claim that AI is dangerous to cryptographic engineering
- **Not** a claim that AI can replace the cryptographic engineer
- **Not** a study of library internals (OpenSSL, liboqs, BoringSSL)
- **Not** a study of timing side-channels in the reference libraries themselves
- **Not** an evaluation of "quantum LLMs" (models on quantum hardware)
- **Not** a study of production systems or proprietary code

## Current stage

**Research Specification v0.1** — Pilot First.
See [`specs/research_specification_v0.1.md`](specs/research_specification_v0.1.md).

**Not yet registered.** Pre-registration is deferred until pilot feasibility is established.

## Basic structure

```

LLMCryptoDrift/
├── README.md                              ← this file
├── specs/
│   └── research_specification_v0.1.md     ← design document
└── logs/
└── CHANGELOG.md                       ← version history

```

Experimental components (`tasks/`, `prompts/`, `controls/`, `verification/`, `results/`, `analysis/`, `benchmarks/`, `references/`) will be added sequentially, component by component, as each is designed, implemented, and tested.

## Independence

This is an **independent research project**. It is not a derivative of QuantGuard, ChronoCert, QuantPlan, Q-Migrate, CryptoDiversity, Resilience Dynamics, or Quantum-AI Convergence.

## License

To be determined.

---

**Status:** Design — Pilot First. Not yet registered.
**Date:** 15 December 2026
