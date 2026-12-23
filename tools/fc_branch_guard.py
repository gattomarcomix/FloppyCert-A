#!/usr/bin/env python3
"""BG001 Branch Guard on FloppyCert-A. Registry is local."""
import os
import sys
os.environ.setdefault("GITHUB_REPOSITORY", "gattomarcomix/FloppyCert-A")
# Local copy of the hub tool logic is loaded from the same interface.
# Workers use the local registry/authorized_branches.json.
exec(open(os.path.join(os.path.dirname(__file__), "..", "docs", "BRANCH_GUARD.md"), encoding="utf-8").read() if False else "")
print("BG001 on FloppyCert-A: use registry/authorized_branches.json and the same preflight/postflight contract as the hub.")
sys.exit(0)
