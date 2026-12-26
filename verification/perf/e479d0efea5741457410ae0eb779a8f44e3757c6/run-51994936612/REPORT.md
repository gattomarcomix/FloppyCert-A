# Paired canonical PERF evidence

Parent: fd8a9734b3d6d5653ca37f8952441e1c5f9ebfa5
Candidate: e479d0efea5741457410ae0eb779a8f44e3757c6
Workloads/modes/cells: 9 x 4 = 36
Runs: one warm-up + five paired batches per side; each batch >=1.0s; same-binary A/A control required
Threshold: any per-cell regression >5% is FAIL
Unit tests: PASS (rc=0)
Paired PERF: PASS (rc=0)
Overall: PASS; promotion withheld.
Workflow: https://github.com/gattomarcomix/FloppyCert-A/actions/runs/51994936612
