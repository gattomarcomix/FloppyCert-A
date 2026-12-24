# PERF Measurement Methodology

Adopted direction from PLAN 002.C (2026-12-22). The 5% regression threshold remains unchanged.

## Problem

On CI-C049 the six failing cells showed relative median absolute deviation (MAD) between 5.8% and 36.9%. At that dispersion a 5% threshold cannot reliably distinguish a real regression from measurement noise.

## Required controls

1. **Aggregate duration** — each cell batch must accumulate at least 1.0 second of measured work.
2. **Equal iterations** — baseline and candidate must run exactly the same number of iterations.
3. **Raw samples retained** — all individual timings (or at least the full set used for median/MAD) must be stored as an artifact.
4. **A/A control** — before declaring a FAIL, an A/A run on the identical binary must show relative MAD (or equivalent noise metric) ≤ 5% on the same cell. If A/A exceeds the threshold the measurement is classified as unreliable, not as a product regression.

## Classification

| Result | Meaning |
|--------|---------|
| A/A noise ≤ 5% and candidate vs baseline > 5% | Real regression (PERF FAIL) |
| A/A noise > 5% | Measurement unreliable — do not treat as product defect |
| Candidate vs baseline ≤ 5% | PERF PASS |

## Implementation notes

- Workflows that produce PERF results must emit the raw samples artifact and an A/A summary.
- The blocks registry (`registry/blocks.json`) records the measurement reliability requirement under `PERF-MEASUREMENT-RELIABILITY` and tightened release conditions on existing PERF blocks.
- Threshold remains exactly 5%.

## References

- CI-C049 MAD range 5.8–36.9%
- Blocks registry generation 2
