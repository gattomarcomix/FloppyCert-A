#!/usr/bin/env python3
"""Retention for this worker's public outboxes only.

FloppyChat is maintained by the hub. This worker maintains only its own outbox.
"""
import os
os.environ["GITHUB_REPOSITORY"] = "gattomarcomix/FloppyCert-A"
os.environ["FC_RETENTION_LOCAL_ONLY"] = "1"
# Import after env is set by re-execing the hub logic inline is not possible;
# implement a thin local runner that only processes the local outbox.
import sys
sys.path.insert(0, os.path.dirname(__file__))

# Minimal local runner: call the same functions if present, else inline via exec is avoided.
# We duplicate the entry so the worker is self-contained.
from datetime import datetime, timezone, timedelta
import json
import urllib.error
import urllib.request

REPO = "gattomarcomix/FloppyCert-A"
QUARANTINE_DAYS = int(os.getenv("FC_QUARANTINE_DAYS", "3"))
PURGE_DAYS = int(os.getenv("FC_PURGE_DAYS", "7"))
RECEIPT_PATH = "registry/retention_receipts.json"
PROTECTED_STATUSES = {"PENDING", "FAIL", "FAILED", "HOLD", "UNRESOLVED", "ACTIVE"}
PROTECTED_EVENTS = {"CERT_REQUEST", "CERTIFICATION_PENDING", "FAILURE", "FAIL"}

def api(method, url, token, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request("https://api.github.com" + url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json", "Authorization": "Bearer " + token,
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "FloppyCert-retention",
        **({"Content-Type": "application/json"} if data is not None else {}),
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"GitHub API {method} {url}: HTTP {exc.code}") from exc

def now():
    return datetime.now(timezone.utc)
def parse_ts(value):
    if not value: return None
    try: return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except Exception: return None
def is_protected(event):
    if not isinstance(event, dict): return True
    status = str(event.get("status", "")).upper()
    etype = str(event.get("event") or event.get("type") or "").upper()
    if status in PROTECTED_STATUSES or etype in PROTECTED_EVENTS: return True
    if event.get("acquired") is False or event.get("consumed") is False: return True
    recipients = event.get("recipients") or []
    if recipients and event.get("event") == "RECONCILIATION_READY" and not event.get("all_acked"):
        return True
    return False
def list_dir(token, path):
    try: result = api("GET", f"/repos/{REPO}/contents/{path}", token)
    except RuntimeError as exc:
        if "HTTP 404" in str(exc): return []
        raise
    if not isinstance(result, list): return []
    return [i for i in result if i.get("type") == "file"]
def get_json(token, path):
    item = api("GET", f"/repos/{REPO}/contents/{path}", token)
    if not item or "content" not in item: return None
    import base64
    try: return json.loads(base64.b64decode(item["content"]))
    except Exception: return None
def file_age(token, path, event):
    if isinstance(event, dict):
        ts = parse_ts(event.get("timestamp") or event.get("created_at"))
        if ts: return ts
    try:
        commits = api("GET", f"/repos/{REPO}/commits?path={path}&per_page=1", token)
        if isinstance(commits, list) and commits:
            return parse_ts(commits[0].get("commit", {}).get("committer", {}).get("date"))
    except Exception: pass
    return None
def delete_file(token, path):
    try: item = api("GET", f"/repos/{REPO}/contents/{path}", token)
    except RuntimeError as exc:
        if "HTTP 404" in str(exc): return False
        raise
    sha = item.get("sha")
    if not sha: return False
    api("DELETE", f"/repos/{REPO}/contents/{path}", token, {"message": f"retention: purge {path}", "sha": sha})
    return True
def move_to_quarantine(token, src, dest_dir):
    try: item = api("GET", f"/repos/{REPO}/contents/{src}", token)
    except RuntimeError: return False
    if not item or "content" not in item: return False
    name = src.rsplit("/", 1)[-1]
    dest = f"{dest_dir}/{name}"
    body = {"message": f"retention: quarantine {src}", "content": item["content"]}
    try:
        existing = api("GET", f"/repos/{REPO}/contents/{dest}", token)
        if existing and "sha" in existing: body["sha"] = existing["sha"]
    except RuntimeError as exc:
        if "HTTP 404" not in str(exc): return False
    api("PUT", f"/repos/{REPO}/contents/{dest}", token, body)
    delete_file(token, src)
    return True
def load_receipts(token):
    try:
        data = get_json(token, RECEIPT_PATH)
        if isinstance(data, dict): return data
    except Exception: pass
    return {"quarantined": [], "purged": []}
def save_receipts(token, data):
    body = {"message": "chore: update retention receipts", "content": __import__("base64").b64encode((json.dumps(data, indent=2)+"\n").encode()).decode()}
    try:
        existing = api("GET", f"/repos/{REPO}/contents/{RECEIPT_PATH}", token)
        if existing and "sha" in existing: body["sha"] = existing["sha"]
    except Exception: pass
    api("PUT", f"/repos/{REPO}/contents/{RECEIPT_PATH}", token, body)
def process(token):
    receipts = load_receipts(token)
    q = p = 0
    cutoff_q = now() - timedelta(days=QUARANTINE_DAYS)
    cutoff_p = now() - timedelta(days=QUARANTINE_DAYS + PURGE_DAYS)
    try: listing = api("GET", f"/repos/{REPO}/contents/outbox", token)
    except RuntimeError: listing = []
    dirs = [e["path"] for e in listing if isinstance(listing, list) and e.get("type") == "dir"] if isinstance(listing, list) else []
    candidates = [("outbox", list_dir(token, "outbox"))] + [(d, list_dir(token, d)) for d in dirs]
    try: qlisting = api("GET", f"/repos/{REPO}/contents/quarantine", token)
    except RuntimeError: qlisting = []
    qdirs = [e["path"] for e in qlisting if isinstance(qlisting, list) and e.get("type") == "dir"] if isinstance(qlisting, list) else []
    candidates += [("quarantine", list_dir(token, "quarantine"))] + [(d, list_dir(token, d)) for d in qdirs]
    for base, files in candidates:
        for f in files:
            path = f["path"]
            if path.endswith((".gitkeep", "README.md", "consumed.json")): continue
            event = get_json(token, path) if path.endswith(".json") else None
            if is_protected(event): continue
            ts = file_age(token, path, event)
            if ts is None: continue
            if base.startswith("quarantine") and ts < cutoff_p:
                if delete_file(token, path):
                    receipts.setdefault("purged", []).append({"path": path, "repo": REPO, "purged_at": now().isoformat(), "id": (event or {}).get("id")})
                    p += 1
                    print(f"RETENTION_PURGED {path}")
            elif not base.startswith("quarantine") and ts < cutoff_q:
                if move_to_quarantine(token, path, f"quarantine/{base}"):
                    receipts.setdefault("quarantined", []).append({"path": path, "repo": REPO, "quarantined_at": now().isoformat(), "id": (event or {}).get("id")})
                    q += 1
                    print(f"RETENTION_QUARANTINED {path}")
    save_receipts(token, receipts)
    print(f"RETENTION_QUARANTINED={q} RETENTION_PURGED={p}")
if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("RETENTION_ERROR: GITHUB_TOKEN required", file=sys.stderr)
        sys.exit(2)
    try: process(token)
    except Exception as exc:
        print(f"RETENTION_FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
