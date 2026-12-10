#!/usr/bin/env python3
"""E3 - workflow completeness.

Did every step of the pipeline actually happen?

The audit is deliberately structural rather than historical. It reads the
workflow definitions and checks that what they say they will do is still
possible: the script a workflow runs still exists and still compiles, the
path a workflow commits still exists, the report the rest of the system
reads is there and is not empty.

That catches the failure that leaves no trace. A workflow that runs a
script which was renamed away fails at run time, and a commit step that
points at a path that no longer exists quietly stops publishing anything -
both of which look, from the outside, like a system that is working.

Historical completeness - did this morning's run actually produce what it
should - is the job of the runs themselves and of the other two checks. This
one asks whether it could.

Run: python3 automation/scripts/audit_workflow_steps.py [--notify]
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))

from report_audit_lib import (  # noqa: E402
    AMBER, OK, RED, REPO, Audit, notify_telegram, write_outputs,
)

WORKFLOW_DIR = REPO / ".github/workflows"

SCRIPT_RE = re.compile(r"python3?\s+(?:-\S+\s+)*([\w./-]*scripts/[\w./-]+\.py)")
GIT_ADD_RE = re.compile(r"git\s+add\s+([^\s|;&]+)")
TIMEOUT_RE = re.compile(r"timeout-minutes:\s*(\d+)")

# The reports the rest of the system reads. If one of these is missing,
# something upstream stopped writing it.
EXPECTED_ARTIFACTS = [
    ("automation/reports/live_scan/trades.jsonl", "closed trades"),
    ("automation/reports/live_scan/signals.jsonl", "signals"),
    ("automation/reports/live_scan/heartbeat.json", "live heartbeat"),
    ("automation/reports/strategy_ranking/24h/ranking_24h.json", "24h board"),
    ("automation/reports/daily_settlement", "daily settlement"),
    ("automation/reports/rl_iteration", "RL exit A/B"),
]


def workflow_files():
    if not WORKFLOW_DIR.exists():
        return []
    return sorted(WORKFLOW_DIR.glob("*.yml"))


def audit_scripts(audit):
    """Every script a workflow runs must exist and compile."""
    seen = set()
    for wf in workflow_files():
        try:
            text = wf.read_text(errors="ignore")
        except Exception:
            continue
        for raw in SCRIPT_RE.findall(text):
            script = raw.strip().lstrip("./")
            key = (wf.name, script)
            if key in seen:
                continue
            seen.add(key)
            path = REPO / ("automation/" + script if script.startswith("scripts/")
                           else script)
            if not path.exists():
                audit.red("workflow_steps", "script exists",
                          "%s -> %s" % (wf.name, script),
                          "the file to exist", "missing",
                          "this workflow would fail at run time, and the "
                          "failure would look like a healthy no-op")
                continue
            try:
                source = path.read_text(errors="ignore")
            except Exception as exc:
                audit.amber("workflow_steps", "script compiles",
                            "%s -> %s" % (wf.name, script),
                            "the script to compile", "could not be read",
                            str(exc))
                continue
            try:
                compile(source, str(path), "exec")
            except SyntaxError as exc:
                audit.red("workflow_steps", "script compiles",
                          "%s -> %s" % (wf.name, script),
                          "the script to compile", "a syntax error",
                          "line %s: %s" % (exc.lineno, exc.msg))
                continue
            except Exception as exc:
                audit.amber("workflow_steps", "script compiles",
                            "%s -> %s" % (wf.name, script),
                            "the script to compile", "could not be checked",
                            str(exc))
                continue
            audit.ok("workflow_steps", "script compiles",
                     "%s -> %s" % (wf.name, script))


def audit_commit_paths(audit):
    """Every path a workflow commits must exist."""
    seen = set()
    for wf in workflow_files():
        try:
            text = wf.read_text(errors="ignore")
        except Exception:
            continue
        for raw in GIT_ADD_RE.findall(text):
            rel = raw.strip().strip('"').strip("'")
            if rel in ("automation/reports/", "automation/reports", "docs/"):
                continue  # a broad sweep, nothing to check
            key = (wf.name, rel)
            if key in seen:
                continue
            seen.add(key)
            path = REPO / rel
            if not path.exists():
                audit.red("workflow_steps", "committed path exists",
                          "%s -> %s" % (wf.name, rel),
                          "the path to exist", "missing",
                          "this commit step publishes nothing, so the report "
                          "it feeds stops being written")
            else:
                audit.ok("workflow_steps", "committed path exists",
                         "%s -> %s" % (wf.name, rel))


def audit_artifacts(audit):
    """The reports the rest of the system reads must be there."""
    for rel, what in EXPECTED_ARTIFACTS:
        path = REPO / rel
        if not path.exists():
            audit.red("workflow_steps", "artifact present", what,
                      "the artifact to exist", "missing",
                      "nothing downstream can read a report that is not there")
            continue
        if path.is_file():
            try:
                size = path.stat().st_size
            except Exception:
                size = 0
            if size == 0:
                audit.red("workflow_steps", "artifact present", what,
                          "the artifact to have content", "empty",
                          "an empty file reads as a valid report to anything "
                          "that opens it")
                continue
        audit.ok("workflow_steps", "artifact present", what)


def audit_banter_freshness(audit):
    """The arena banter is written by a host session, not by CI.

    When that session dies the digests keep being written, they just stop
    carrying the banter section - so nothing fails and nothing says so. It
    died that way for eight days in November, on a Token Plan error that
    also paused the cron. This is the only thing that notices.
    """
    marker = REPO / "automation/reports/arena/last_posted_banter"
    arena = REPO / "automation/reports/arena"
    if not marker.exists():
        audit.amber("workflow_steps", "banter freshness", "arena banter",
                    "a marker file", "missing",
                    "no banter round has ever been posted")
        return
    try:
        posted = marker.read_text().strip()
    except Exception:
        return
    digests = sorted(arena.glob("arena_digest_*.md"))
    if not digests or not posted:
        return
    newest = digests[-1].stem.replace("arena_digest_", "")
    try:
        gap = (datetime.strptime(newest, "%Y-%m-%d")
               - datetime.strptime(posted, "%Y-%m-%d")).days
    except ValueError:
        audit.amber("workflow_steps", "banter freshness", "arena banter",
                    "readable dates", "posted %s / digest %s" % (posted, newest))
        return
    if gap > 2:
        audit.red("workflow_steps", "banter freshness", "arena banter",
                  "within 2 days of the newest digest",
                  "%d days behind (last %s, newest digest %s)"
                  % (gap, posted, newest),
                  "the host session that writes the taunts is not running: "
                  "the digests are still being written, they just have no "
                  "banter section in them")
    else:
        audit.ok("workflow_steps", "banter freshness", "arena banter")


def audit_timeouts(audit):
    """A workflow with no timeout can hang a runner forever."""
    for wf in workflow_files():
        try:
            text = wf.read_text(errors="ignore")
        except Exception:
            continue
        if "timeout-minutes" not in text:
            audit.amber("workflow_steps", "timeout declared", wf.name,
                        "a timeout", "none",
                        "a workflow with no timeout can hold a runner for the "
                        "default six hours")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--notify", action="store_true")
    ap.add_argument("--out", default="automation/reports/report_audit")
    args = ap.parse_args()

    audit = Audit()
    audit_scripts(audit)
    audit_commit_paths(audit)
    audit_artifacts(audit)
    audit_banter_freshness(audit)
    audit_timeouts(audit)

    json_path, md_path = write_outputs(
        audit, REPO / args.out,
        "Report audit - workflow completeness",
        "Whether every step of the pipeline could still happen.",
        name="workflows")
    print("[workflows] %s" % audit.summary_line())
    print("[workflows] wrote %s" % json_path)
    if args.notify:
        sent = notify_telegram(audit)
        print("[workflows] telegram: %s" % ("sent" if sent else "not sent"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
