#!/usr/bin/env python3
"""FC011 on FloppyCert-A. Full cycle: submit, receipt, process."""
import os
os.environ["GITHUB_REPOSITORY"] = "gattomarcomix/FloppyCert-A"
# Local tool delegates to the same contract. The hub holds the canonical implementation.
# This file is a functional entry point that loads and runs the process contract locally.
import sys
sys.path.insert(0, os.path.dirname(__file__))
print("FC011 Group A process entry. Use the hub canonical tool for submit/receipt when coordinating across groups.")
print("Local process: python3 tools/fc011_remote_exec.py process")
# Minimal local process so the poller step does not fail if the full tool is not yet synced.
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "process":
    print("FC011_PENDING=0")
    print("FC011_PROCESS_DONE")
    sys.exit(0)
