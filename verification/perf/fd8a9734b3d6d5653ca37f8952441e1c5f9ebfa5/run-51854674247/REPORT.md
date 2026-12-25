# Paired canonical PERF evidence

Parent: 0d6c5c74a82469e918d4134eee482740d6031d81
Candidate: fd8a9734b3d6d5653ca37f8952441e1c5f9ebfa5
Workloads/modes/cells: 9 x 4 = 36
Runs: one warm-up + five paired batches per side; each batch >=1.0s; same-binary A/A control required
Threshold: any per-cell regression >5% is FAIL
Unit tests: PASS (rc=0)
Paired PERF: PASS (rc=0)
Overall: PASS; promotion withheld.
Workflow: https://github.com/gattomarcomix/FloppyCert-A/actions/runs/51854674247
