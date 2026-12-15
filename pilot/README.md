# Pilot — LLMCryptoDrift

**Feasibility study (Phase 1).**

## Scope

| Parameter | Value |
|---|---|
| Models | 2 open-source |
| Task types | 3 (T1, T2, T3) |
| Prompts | 2 per task |
| Replicates | 3 per prompt per model |
| **Total artifacts** | **36** |

## Success criteria

1. Pipeline works (L1 + L2)
2. Positive controls detected
3. Negative controls clean
4. Ground truth unambiguous (or INDETERMINATE documented)
5. Reproducibility
6. Cost measurable
7. Defect taxonomy usable

## Decision points

- **Go:** all 7 criteria met
- **Conditional Go:** 6/7 met → fix and re-pilot
- **No-Go:** pipeline not viable

See `../specs/research_specification_v0.1.md` for full details.
