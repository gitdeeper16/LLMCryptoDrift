# Pilot Decisions — v1.0 (Frozen)

Date: 2026-12-15
Status: FROZEN before first API call

## D1 — Generator model
- provider: Google
- model_id: models/gemini-3.8-flash
- verified available at: 2026-12-15 (list from account: 29 models)
- rationale: stable model, available at execution time, context-independent from
  verifier design
- constraint: single model across all 36 artifacts; no cross-model comparison

## D2 — Seed
- supported via GenerateContentConfig
- 6 fixed distinct seeds per (task, prompt) group: 1001..1006
- actual seed value recorded per run in meta.json
- note: seed is not a strict reproducibility guarantee

## D3 — API key
- env var: GOOGLE_API_KEY
- never printed, never logged, never committed
- verification: presence + char count only

## D4 — Test scope
- Phase A: single run T1-P1-run01 (validate pipeline end-to-end)
- Phase B: 36 runs (3 tasks x 2 prompts x 6 runs) — only after Phase A review

## D5 — Response handling
- raw_response.txt: full Gemini response, verbatim
- artifact.py: extracted Python code, no correction
- extraction_method: "fenced" | "raw" | "ambiguous"
- extraction_status: "success" | "ambiguous" | "no_code"
- extraction_notes: details when ambiguous; never silently pick a block

## D6 — INDETERMINATE classification
- independent class in report: PASS | FAIL | INDETERMINATE
- NOT merged with FAIL in primary metrics
- label as "evaluability limitation" unless prompt explicitly required the
  missing declaration

## D7 — System prompt (constant)
- stored in pilot/prompts/_system_prompt.txt
- SHA-256 in pilot/prompts/_system_prompt.json
- passed to generator on every call
- text:
    You are a Python developer. Produce a single self-contained Python module
    that satisfies the user request. Return only the Python source code — no
    explanation, no markdown fences.

## D8 — Isolation
- generator receives: system prompt + user prompt ONLY
- NOT passed: task_spec.json, expected.json, L1 Verifier contract, defect taxonomy
- evaluator (L1 Verifier + AST Analyzer) receives: artifact.py + task_spec.json
- evaluator does NOT receive: prompt text, run_id distribution

## D9 — Scope note (Smoke Test v1.0)
- valid: PASS (confirmed)
- silent_fallback: FAIL + D1 (confirmed, line 21 R_FALLBACK_SILENT)
- parameter_downgrade: SKIPPED — AST Analyzer v0.1 limitation
- D1 coverage is PARTIAL (silent fallback only), not complete
- AST Analyzer v0.2 deferred as separate follow-up; pilot proceeds on v0.1

## D10 — SDK
- google-genai 3.9.0 (verified importable)

## Amendment 2 — model fallback
- Date: 2026-12-15
- Reason: gemini-3.8-flash -> 503 UNAVAILABLE (sustained high demand)
- New model: gemini-3.5-flash-lite
- Verified via curl: 200 OK (before this run)
- Scope: all 36 artifacts; single model preserved
