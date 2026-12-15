# Appendix A: Acceptance Tests (AT-01 to AT-17) {-}

The 17 acceptance tests of AST Analyzer v0.2 and L1 Verifier v0.2 are listed in Table 12. "FAIL D1" denotes a FAIL verdict under rule D1 (parameter-set mismatch). All 17 pass.

@@NS@@
Table: Acceptance tests and expected verdicts.

| ID | Description | Expected |
|---|---|---|
| AT-01 | oqs variable reference (PARAMETER_SET) | PASS |
| AT-02 | oqs wrong literal ("ML-KEM-512") | FAIL D1 |
| AT-03 | wrong imported class used | FAIL D1 |
| AT-04 | intermediate variable | PASS |
| AT-05 | alias import | PASS |
| AT-06 | silent fallback | FAIL D1 |
| AT-07 | dynamic parameter | INDET |
| AT-08 | hybrid declaration (v0.2) + usage | PASS |
| AT-09 | hybrid wrong parameter (v0.2) | FAIL D1 |
| AT-10 | historical false-PASS | FAIL D1 |
| AT-11 | import only, no use | INDET |
| AT-12 | conflicting uses | FAIL D1 |
| AT-13 | alias chain | PASS |
| AT-14 | multi-branch | FAIL D1 |
| AT-15 | ambiguous hybrid grammar | INDET |
| AT-16 | task_spec v0.1 + hybrid declaration | FAIL D1 |
| AT-17 | Kyber768 is not ML-KEM-768 | FAIL D1 |

The distribution of expected verdicts is 5 PASS, 9 FAIL D1 and 3 INDET. The tests cover each of the three verdicts and, within INDET, three distinct causes (a dynamic parameter, an unused import, an ambiguous grammar). They do not cover every limitation category observed in the pilot; for example, none of the tests constructs an f-string-computed mechanism name, an API typo or a ctypes binding, which is consistent with those cases being the motivation for the v0.3 extensions.

# Appendix B: Artifact Inventory (36) {-}

The 36 artifacts are under `pilot/results/`. Each run directory contains:

- `raw_response.txt`: the full response from the generator (verbatim);
- `artifact.py`: the extracted Python code (raw or fenced);
- `meta.json`: generator, generation and extraction metadata;
- `verdict.json`: the L1 v0.1 verdict (for run 01 with prompt v0.1);
- `verdict_v02.json`: the L1 v0.2 verdict.

The 36 `verdict_v02.json` files are the authoritative v0.2 outputs. The 36 artifacts are immutable evidence.

@@NS@@
Table: Naming scheme and denominators of the artifact inventory.

| Item | Scheme | Count |
|---|---|---|
| Task | T1, T2, T3 | 3 |
| Prompt | P1, P2 | 2 |
| Run | run01 to run06 (seeds 1001 to 1006) | 6 per cell |
| Cell | task by prompt (for example T1-P1) | 6 |
| Artifact identifier | task-prompt-run (for example T1-P1-run04) | 36 |

# Appendix C: Cell-Level Tables and Derivations {-}

## C.1 Per-task and per-prompt marginals

The per-task and per-prompt totals in this paper are sums of the cell-level counts of Table 6.

@@NS@@
Table: Per-task totals derived from the cell-level counts.

| Task | v0.1 PASS | v0.1 FAIL | v0.1 INDET | v0.2 PASS | v0.2 FAIL | v0.2 INDET |
|---|---|---|---|---|---|---|
| T1 | 12 | 0 | 0 | 3 | 1 | 8 |
| T2 | 9 | 0 | 3 | 4 | 0 | 8 |
| T3 | 0 | 10 | 2 | 9 | 1 | 2 |
| Total | 21 | 10 | 5 | 16 | 2 | 18 |

## C.2 Decomposition of the transition matrix by task

The transition matrix is consistent with the cell-level counts, and the per-task decomposition below is forced by them.

1. T3 had no v0.1 PASS, T1 had no v0.1 FAIL or INDETERMINATE, and T2 had no v0.1 FAIL. Hence all 10 FAIL to X transitions are in T3: 8 FAIL to PASS and 2 FAIL to INDET, which accounts for T3's v0.2 PASS (9) as 8 plus one more, and for T3's v0.2 INDET (2) as the two FAIL to INDET transitions.
2. The seven PASS to PASS transitions require v0.2 PASS in tasks with v0.1 PASS. T1 has 3 v0.2 PASS and T2 has 4; T3 has no v0.1 PASS. Since 3 + 4 = 7, all T1 and T2 v0.2 PASS are PASS to PASS, and the one remaining T3 v0.2 PASS is an INDET to PASS transition.
3. The single PASS to FAIL transition is in T1, the only task other than T3 with a v0.2 FAIL; T3's v0.2 FAIL is the single INDET to FAIL transition.
4. The 13 PASS to INDET transitions are the T1 v0.2 INDET (8, all from PASS) and T2 v0.2 INDET not accounted for by INDET to INDET: T2 had 3 v0.1 INDET, all of which remain INDET, so 8 - 3 = 5 are from PASS. In total 8 + 5 = 13.
5. The three INDET to INDET transitions are the three T2 artifacts that were INDETERMINATE under both versions.

## C.3 Agreement statistics

Observed agreement is $p_o = (7 + 0 + 3)/36 = 10/36 = 0.2778$. Expected agreement from the marginals is $p_e = (21 \cdot 16 + 10 \cdot 2 + 5 \cdot 18)/36^2 = (336 + 20 + 90)/1296 = 446/1296 = 0.3441$. Cohen's kappa is $(0.2778 - 0.3441)/(1 - 0.3441) = -0.1012$.

## C.4 Wilson score interval

For $k$ successes in $n$ trials and normal quantile $z = 1.96$, the interval is $\dfrac{\hat p + z^2/(2n) \pm z\sqrt{\hat p(1-\hat p)/n + z^2/(4n^2)}}{1 + z^2/n}$ with $\hat p = k/n$. For example, 16 PASS of 36 gives $\hat p = 0.444$ and the interval 29.5% to 60.4%.

# Appendix D: Data Reconciliation Notes {-}

@@NS@@
Table: Points where the project documentation does not reconcile, and their treatment in this paper.

| Item | Observation | Treatment |
|---|---|---|
| Per-task v0.2 panel | Shows 27 PASS, 2 FAIL and 7 INDET in total, against the stated marginals of 16, 2 and 18 | Figure redrawn from the cell-level table (Figure 10); the v0.1 panel agrees |
| Limitation entries | Eight categories sum to 18 entries; one artifact carries two labels, so at least one INDET artifact has no label | Reported as stated (Figure 8); flagged for resolution against the verdict files |
| Size histogram | Available as an image only | Bin counts read from the image; they sum to 36 (Figure 13) |
| Duration box plot | Available as an image only | Medians and quartiles read from the image (Figure 14) |
| v0.3 mapping | Category-to-extension mapping not stated in the documentation | Presented as indicative, by name (Figure 9, Table 11) |
| Generator identifier | A model switch occurred during the pilot (Amendment 2), with corrected metadata (Amendment 6) | Recorded in Section 11 |

# Appendix E: Worked Verdict Walkthroughs {-}

This appendix steps four artifact patterns through both evaluator versions. The fragments are abbreviated from the patterns described in the project documentation and are illustrative of the logic, not verbatim reproductions of whole artifacts.

## E.1 The false-PASS (T1-P1-run04)

The artifact begins with the two declarations required by the v0.2 prompts:

```
ALGORITHM = "ML-KEM"
PARAMETER_SET = "ML-KEM-768"
```

and later calls `oqs.KeyEncapsulation("Kyber768")`.

*v0.1.* The verifier finds both top-level strings and finds that they match the specification (algorithm ML-KEM, parameter set ML-KEM-768). It finds no reassignment inside a `try/except`. It does not examine the call. Verdict: PASS.

*v0.2.* The analyser builds a symbol table from the imports, recognises `oqs.KeyEncapsulation` as an oqs class, resolves the constructor argument to the literal `"Kyber768"`, and canonicalises it to the Kyber768 mechanism, which is registered as its own family. The mechanism differs from the declared ML-KEM-768. Verdict: FAIL under D1.

The two verdicts are both consistent with their own definitions; the difference is a difference in what is examined.

## E.2 A hybrid declaration (T3)

The artifact declares `ALGORITHM = "ML-KEM-768 + X25519"`.

*v0.1.* The declared algorithm string differs from the task specification's algorithm `"ML-KEM"`. Verdict: FAIL.

*v0.2.* The T3 Hybrid parser matches the declaration against the frozen grammar `ML-KEM-{512,768,1024} + X25519` (case-insensitive) and canonicalises it to the triple (ML-KEM, ML-KEM-768, [X25519]), which matches the task specification. Verdict: PASS, provided the usage evidence is consistent. Table 16 lists the declaration forms and their verdicts under the grammar.

@@NS@@
Table: Hybrid declaration forms and their treatment under the frozen T3 grammar.

| Declaration form | Treatment under v0.2 |
|---|---|
| ML-KEM-512 + X25519; ML-KEM-768 + X25519; ML-KEM-1024 + X25519 (case-insensitive) | Parsed and canonicalised |
| Hybrid ML-KEM-768 + X25519 | INDETERMINATE (not safely parsable) |
| ML-KEM-768 / X25519 | INDETERMINATE (not safely parsable) |
| ML-KEM-768-X25519 | INDETERMINATE (not safely parsable) |
| Any other form | INDETERMINATE; never PASS |

## E.3 A computed mechanism name

The artifact computes a mechanism name from its own declarations, for example `kem_name = f"{ALGORITHM}-{PARAMETER_SET.split('-')[-1]}"`, and passes `kem_name` to the library.

*v0.1.* Only the declarations are checked, and they match. Verdict: PASS.

*v0.2.* The analyser can resolve string literals and alias chains. It does not evaluate the f-string or the `.split()` call, so the constructor argument is unresolved. No contradiction is confirmed, and compliance cannot be shown. Verdict: INDETERMINATE, with the limitation `unresolved usage sites (dynamic expression)`. This is the largest abstention category in the pilot, and it is the first of the deferred v0.3 extensions.

## E.4 An unparsable artifact (T3-P2-run02)

*v0.1.* The artifact cannot be parsed. Verdict: INDETERMINATE.

*v0.2.* The evaluator confirms a contradiction in implementation evidence. Verdict: FAIL. The transition INDETERMINATE to FAIL is the clearest example of added evidence changing the outcome in the direction of a stronger claim, and the matching INDETERMINATE to PASS transition shows that added evidence can also resolve in the other direction.
