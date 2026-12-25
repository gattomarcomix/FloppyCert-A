#!/usr/bin/env python3
"""Contract tests for the FC011 DEV_TEST workflow selectors and evidence behavior."""
from pathlib import Path
import unittest
from test_fc011_remote_exec import expanded_workflow

SOURCE = expanded_workflow((Path(__file__).parents[1] / ".github" / "workflows" / "fc011-devtest.yml").read_text())


class FC011WorkflowTests(unittest.TestCase):
    def test_exact_targeted_selectors_are_explicit(self):
        for selector in ("1770_vm_cfg_proof_reuse", "2358_vm_mono_wide_fibonacci",
                         "2387_expr_relational", "2522_ini_get_bytecopy_source"):
            self.assertIn(selector, SOURCE)

    def test_targeted_cases_keep_sixty_second_timeout_and_requested_modes(self):
        self.assertIn('ex.get("timeout_seconds") != 60', SOURCE)
        self.assertIn('not set(tests).issubset(allowed_tests)', SOURCE)
        self.assertIn('",".join(item.split("_", 1)[0] for item in tests)', SOURCE)
        self.assertIn('--timeout "$TIMEOUT_SECONDS"', SOURCE)
        self.assertIn('mode, accels, san, timeout = "BYTECODE", ["0", "1"], True, 60', SOURCE)

    def test_1770_runtime_runs_even_if_static_checker_fails(self):
        self.assertIn('static_rc=0', SOURCE)
        self.assertIn('export STATIC_RC="$static_rc"', SOURCE)
        self.assertIn('static_returncode', SOURCE)
        self.assertIn('for accel in ${ACCELS//,/ }; do', SOURCE)

    def test_2601_profile_captures_both_vm_and_accelerated_recursive_paths(self):
        self.assertIn("BABYC_PERF106_R18_PROFILE=1 BABYC_PERF106_R23_PROFILE=1", SOURCE)
        self.assertIn("perf106-r23-vm", SOURCE)
        self.assertIn("perf106-r23-light", SOURCE)
        self.assertIn("perf106-r23-recursive", SOURCE)
        self.assertIn("perf106-r23-scalar", SOURCE)
        self.assertIn("perf106-r23-expr", SOURCE)
        self.assertIn("perf106-r23-carrier", SOURCE)


if __name__ == "__main__":
    unittest.main()
