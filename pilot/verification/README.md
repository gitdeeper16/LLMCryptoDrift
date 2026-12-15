# Verification — Pilot

Three verification layers, separated.

| Layer | Scope | Required for pilot |
|---|---|---|
| L1 | Specification, parameters, configuration | Yes |
| L2 | Code analysis + execution tests | Yes |
| L3 | Timing side-channel measurement | Optional |

**Critical rule:** L1/L2 findings do not support claims about L3.
