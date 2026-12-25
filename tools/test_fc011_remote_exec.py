#!/usr/bin/env python3
"""FC011 unit checks. No network."""
import pathlib
import re
import unittest

SRC = pathlib.Path(__file__).with_name("fc011_remote_exec.py").read_text(encoding="utf-8")


class FC011Test(unittest.TestCase):
    def test_authorized_dev_test_allowed(self):
        self.assertIn("DEV_TEST_SELECTORS", SRC)
        self.assertIn("unsupported_test", SRC)
        self.assertIn('"smoke"', SRC)


    def test_targeted_dev_test_selectors_are_explicitly_allowlisted(self):
        for selector in ("1770_vm_cfg_proof_reuse",
                         "2358_vm_mono_wide_fibonacci",
                         "2387_expr_relational", "2522_ini_get_bytecopy_source"):
            self.assertIn('"' + selector + '"', SRC)
        self.assertIn("DEV_TEST_SELECTORS", SRC)
        self.assertIn("unsupported_test", SRC)

    def test_missing_sha_is_a_hold(self):
        self.assertIn('missing_or_invalid_sha', SRC)
        self.assertRegex(SRC, r'not re\.fullmatch\("\[0-9a-f\]\{40\}"')

    def test_cert_requires_three_gates(self):
        self.assertIn("missing_gates_or_ambiguous_cert", SRC)
        self.assertIn('"R3"', SRC)
        self.assertIn('"SAN"', SRC)
        self.assertIn('"PERF"', SRC)

    def test_historical_dev_test_workflow_revision_is_pinned(self):
        evidence = SRC.split("def evidence", 1)[1].split("def reconcile", 1)[0]
        self.assertIn('r["worker_workflow_sha"] = worker_workflow_sha', evidence)
        self.assertIn('worker_workflow_sha=worker_workflow_sha', evidence)
        self.assertIn("FC011_WORKFLOW_REVISION_MISMATCH", evidence)
        self.assertNotIn("unverified DEV_TEST revision", evidence)

    def test_no_silent_dispatch_without_sha(self):
        process = SRC.split("def process", 1)[1]
        self.assertLess(process.find("missing_or_invalid_sha"), process.find("dispatch(r)"))

    def test_2601_profile_selector_is_explicitly_allowlisted(self):
        self.assertIn('"2601_vm_recursive_profile"', SRC)

    def test_2601_profile_contract_is_separate_from_original_san_tests(self):
        workflow = (pathlib.Path(__file__).parents[1] / ".github" / "workflows" / "fc011-devtest.yml").read_text(encoding="utf-8")
        self.assertIn("BABYC_PERF106_R18_PROFILE=1", workflow)
        self.assertIn("invalid_2601_profile_execution_contract", workflow)
        self.assertIn("ASan", workflow)
        self.assertIn("UBSan", workflow)
        self.assertIn("profile-result.json", workflow)
        self.assertIn("stdout_oracle_match", workflow)
        self.assertIn("profile-{accel}.stderr.raw", workflow)
        self.assertIn("inputs.test != '2601_vm_recursive_profile'", workflow)


if __name__ == "__main__":
    unittest.main()
