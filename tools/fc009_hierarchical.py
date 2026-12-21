#!/usr/bin/env python3
"""FC009: detect certified PLAN baselines and issue a binding realignment order.

The notification is a binding order: the LINE must realign on its next turn.
No merges are performed from this public runner.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

SOURCE = "gattomarcomix/FloppyC"
HUB = "gattomarcomix/FloppyCert"
FLEET = [HUB] + [HUB + "-" + c for c in "ABC"]
DEST = os.getenv("FC_WORKER", HUB)

PLAN_TO_LINES = {
    "A": ["1", "2", "4"],
    "B": [],
    "C": [],
}

SHA_RE = re.compile(r"^[0-9a-f]{40}$")
RUN_RE_R3 = re.compile(r"^R3 SHA ([0-9a-f]{40})$")


def api(method, url, token, body=None):
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com" + url,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "FloppyCert-FC009-binding",
            **({"Content-Type": "application/json"} if data is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"GitHub API {method} {url}: HTTP {exc.code}") from exc


def pages(url, token, limit=5):
    for page in range(1, limit + 1):
        sep = "&" if "?" in url else "?"
        result = api("GET", f"{url}{sep}per_page=100&page={page}", token)
        items = result if isinstance(result, list) else result.get("workflow_runs", [])
        yield from items
        if len(items) < 100:
            break


def qualified_baselines(branches, success_shas):
    """Only explicit LINE-0 designations with exact-SHA full gate receipts bind.
    Missing designation is not an alignment requirement.
    """
    from pathlib import Path
    path = Path(__file__).with_name("fc009_designations.json")
    if not path.exists():
        return {}
    records = json.loads(path.read_text(encoding="utf-8"))
    tips = {b["name"]: b["commit"]["sha"] for b in branches}
    result = {}
    for plan, record in records.items():
        if plan not in PLAN_TO_LINES or record.get("owner") != "LINE-0":
            continue
        name, sha = record.get("branch"), record.get("sha")
        if not isinstance(name, str) or not name.startswith("plan/001-" + plan.lower() + "-"):
            continue
        if not isinstance(sha, str) or not SHA_RE.fullmatch(sha) or tips.get(name) != sha or sha not in success_shas:
            continue
        gates = record.get("gates", {})
        if not all(gates.get(g, {}).get("status") == "PASS"
                   and gates[g].get("sha") == sha
                   and gates[g].get("evidence")
                   for g in ("functional", "san", "perf")):
            continue
        result[plan] = [(name, sha)]
    return result


def main():
    source_token = os.environ.get("FLOPPYC_REPO_TOKEN", "")
    dest_token = os.environ.get("GITHUB_TOKEN", "")
    if not source_token or not dest_token:
        raise RuntimeError("BLOCKED_AUTH")

    success_shas = set()
    for peer in FLEET:
        for run in pages(f"/repos/{peer}/actions/workflows/floppyc-private-pilot.yml/runs", dest_token, 3):
            if run.get("conclusion") == "success":
                match = RUN_RE_R3.fullmatch(run.get("display_title", ""))
                if match:
                    success_shas.add(match.group(1))

    print(f"FC009_CERTIFIED_SHAS={len(success_shas)}")

    branches = list(pages(f"/repos/{SOURCE}/branches", source_token, 10))
    plan_baselines = qualified_baselines(branches, success_shas)

    notifications = []
    for group, baselines in plan_baselines.items():
        lines = PLAN_TO_LINES.get(group, [])
        for plan_name, plan_sha in baselines:
            print(f"FC009_BASELINE group={group} plan={plan_name} sha={plan_sha}")
            line_list = ", ".join(f"line/{n}-*" for n in lines) if lines else "(none)"
            msg = (
                f"FC009 BINDING ORDER: {plan_name} certified baseline {plan_sha}.\n"
                f"LINE {line_list} MUST realign on its next turn.\n"
                f"Failure to realign before the next productive commit is a protocol violation."
            )
            print(f"FC009_NOTIFY {msg.replace(chr(10), ' | ')}")
            notifications.append(msg)

    if notifications and DEST in FLEET:
        body = "\n\n".join(notifications)
        body += "\n\n---\nFCP v1.9 — hierarchical alignment is mandatory. This notice is a binding order. LINE owner realigns. No automatic merge."
        try:
            api("POST", f"/repos/{DEST}/issues/1/comments", dest_token, {"body": body})
            print(f"FC009_ISSUE_COMMENT_POSTED repo={DEST}")
        except Exception as exc:
            print(f"FC009_ISSUE_COMMENT_FAILED {type(exc).__name__}")

    print(f"FC009_NOTIFICATIONS={len(notifications)}")
    print("FC009_STATUS=" + ("BINDING_ORDER_ISSUED" if notifications else "NO_QUALIFIED_BASELINE"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FC009_FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
