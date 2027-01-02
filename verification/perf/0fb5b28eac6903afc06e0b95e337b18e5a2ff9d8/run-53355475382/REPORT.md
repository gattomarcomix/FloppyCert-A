# Paired canonical PERF evidence

Parent: 14ecc5d6f5f7af0d948b45073a2635166901709f
Candidate: 0fb5b28eac6903afc06e0b95e337b18e5a2ff9d8
Workloads/modes/cells: 9 x 4 = 36
Runs: one warm-up + five paired batches per side; each batch >=1.0s; same-binary A/A control required
Threshold: any per-cell regression >5% is FAIL
Unit tests: PASS (rc=0)
Paired PERF: PASS (rc=0)
Overall: PASS; promotion withheld.
Workflow: https://github.com/gattomarcomix/FloppyCert-A/actions/runs/53355475382
