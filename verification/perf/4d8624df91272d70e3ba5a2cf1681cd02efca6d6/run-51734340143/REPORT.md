# Paired canonical PERF evidence

Parent: adb639aca5dd7a60649852456ff8ab2019f57ffb
Candidate: 4d8624df91272d70e3ba5a2cf1681cd02efca6d6
Workloads/modes/cells: 9 x 4 = 36
Runs: one warm-up + five paired batches per side; each batch >=1.0s; same-binary A/A control required
Threshold: any per-cell regression >5% is FAIL
Unit tests: PASS (rc=0)
Paired PERF: FAIL (rc=1)
Overall: FAIL; promotion withheld.
Workflow: https://github.com/gattomarcomix/FloppyCert-A/actions/runs/51734340143
