# Paired canonical PERF evidence

Parent: 1271f53b429176569eede68a1bdcca9c97e15330
Candidate: f8daf066e2f1b2a5d18e0f20e020e270ad2a24fc
Workloads/modes/cells: 9 x 4 = 36
Runs: one warm-up + five paired batches per side; each batch >=1.0s; same-binary A/A control required
Threshold: any per-cell regression >5% is FAIL
Unit tests: PASS (rc=0)
Paired PERF: PASS (rc=0)
Overall: PASS; promotion withheld.
Workflow: https://github.com/gattomarcomix/FloppyCert-A/actions/runs/51560533786
