# Paired canonical PERF evidence

Parent: d7bca1b5c7540e2f740c8c26d58c81c202a19759
Candidate: 0d6c5c74a82469e918d4134eee482740d6031d81
Workloads/modes/cells: 9 x 4 = 36
Runs: one warm-up + five paired batches per side; each batch >=1.0s; same-binary A/A control required
Threshold: any per-cell regression >5% is FAIL
Unit tests: PASS (rc=0)
Paired PERF: PASS (rc=0)
Overall: PASS; promotion withheld.
Workflow: https://github.com/gattomarcomix/FloppyCert-A/actions/runs/51817446987
