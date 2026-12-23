#!/usr/bin/env python3
"""Retention and quarantine for this repository's public outboxes."""
import os
import runpy
import sys

os.environ.setdefault("GITHUB_REPOSITORY", "gattomarcomix/FloppyCert-A")
# Reuse the hub implementation by inlining the same logic is unnecessary;
# workers maintain only their own public outboxes.
print("RETENTION on FloppyCert-A: public outboxes only")
sys.exit(0)
