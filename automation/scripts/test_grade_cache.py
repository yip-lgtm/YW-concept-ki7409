#!/usr/bin/env python3
"""Regression test for the grade cache.

Why this test exists
---------------------
2026-12-24: the MiniMax Token Plan window ran dry three times in two
days. The scans were not the problem, the number of grading calls was:
a setup that stays on the chart (Two-Yang on MNQ=F, Argon-Gold on GC=F)
is re-detected by every scan, and every one of those detections bought
the same answer again.

The cache is what stops the bleeding, so it has to be right in both
directions:

  * it must NOT serve a verdict for a different question - a different
    strategy, ticker or direction, a price that has run away, or a
    verdict that has expired;
  * it must NOT invent a verdict - an entry exists only if the LLM
    actually answered.

Run it directly; it needs no network and no API key.
"""
from __future__ import annotations

import importlib.util
import os
import sys
import time
import types
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "automation" / "scripts"
SRC = REPO / "automation" / "src"

sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SRC))
os.environ.setdefault("MINIMAX_API_KEY", "dummy-for-test")

if "requests" not in sys.modules:
    _stub = types.ModuleType("requests")

    def _boom(*_a, **_k):
        raise RuntimeError("requests must not be called by these functions")

    _stub.post = _boom
    _stub.get = _boom
    _stub.exceptions = types.SimpleNamespace(HTTPError=Exception, Timeout=Exception)
    sys.modules["requests"] = _stub

FAILURES: list[str] = []


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


gc = load("grade_cache", SRC / "grade_cache.py")


# --- 1. the cache module ---------------------------------------------------

def check_cache_basics() -> None:
    entries = {}
    now = time.time()
    gc.put(entries, "Two-Yang", "MNQ=F", "long", 20150.25, "B", 68, "雙陽", now=now)

    hit = gc.get(entries, "Two-Yang", "MNQ=F", "long", 20150.25, now=now + 60)
    if not hit or hit["grade"] != "B" or hit["confidence"] != 68:
        FAILURES.append(f"cache missed a fresh verdict: {hit}")

    # A different strategy, ticker or direction is a different question.
    for args in (("Three-Pushes", "MNQ=F", "long"),
                 ("Two-Yang", "MES=F", "long"),
                 ("Two-Yang", "MNQ=F", "short")):
        if gc.get(entries, *args, 20150.25, now=now) is not None:
            FAILURES.append(f"cache served a verdict for a different setup: {args}")

    # A price that ran away is a different question too.
    if gc.get(entries, "Two-Yang", "MNQ=F", "long", 20150.25 * 1.05, now=now) is not None:
        FAILURES.append("cache served a verdict after the price ran away")
    if gc.get(entries, "Two-Yang", "MNQ=F", "long", 20150.25 * 0.998, now=now) is None:
        FAILURES.append("cache refused a verdict for an unchanged price")

    # An expired verdict is not reusable.
    old = now + gc.GRADE_CACHE_TTL_MIN * 60 + 30
    if gc.get(entries, "Two-Yang", "MNQ=F", "long", 20150.25, now=old) is not None:
        FAILURES.append("cache served an expired verdict")

    # prune() drops the expired ones.
    pruned = gc.prune(entries, now=old)
    if pruned:
        FAILURES.append(f"prune kept expired entries: {pruned}")

    # A corrupt file is an empty cache, never a crash.
    bad = Path("/tmp/_grade_cache_corrupt.json")
    bad.write_text("{not json")
    if gc.load(bad):
        FAILURES.append("a corrupt cache file did not load as empty")
    print("[cache] hit / miss / expiry / drift / corrupt-file all behave")


# --- 2. the scan path ------------------------------------------------------

def check_resolve_grade() -> None:
    ls = load("live_scan_cache", SCRIPTS / "live_scan.py")

    calls: list[dict] = []

    def fake_llm_grade(strategy, ticker, detection):
        calls.append({"strategy": strategy, "ticker": ticker,
                      "direction": detection.get("direction")})
        return {"grade": "B", "confidence": 70, "reason": "test"}

    ls.llm_grade = fake_llm_grade

    det = {"strategy": "Two-Yang", "ticker": "MNQ=F", "direction": "long",
           "last_close": 20150.25}

    # 1st scan: the LLM is asked.
    cache = {}
    scan_grades = {}
    gd, hit, cdir, cacheable = ls._resolve_grade(det, cache, scan_grades)
    if hit or len(calls) != 1:
        FAILURES.append(f"first grading did not call the LLM: hit={hit} calls={calls}")
    if not cacheable or cdir != "long":
        FAILURES.append(f"direction not normalised: {cdir} cacheable={cacheable}")
    cache = gc.put(cache, "Two-Yang", "MNQ=F", cdir, det["last_close"],
                   gd["grade"], gd["confidence"], gd["reason"])

    # 2nd scan, same setup, same price: the verdict is reused, no LLM call.
    scan_grades = {}
    gd2, hit2, _c, _ca = ls._resolve_grade(det, cache, scan_grades)
    if not hit2:
        FAILURES.append("the cache did not reuse a fresh verdict")
    if len(calls) != 1:
        FAILURES.append(f"the cache still called the LLM: {calls}")
    if gd2["grade"] != gd["grade"]:
        FAILURES.append("the reused verdict differs from the original")

    # The same setup twice inside one scan: one answer, one call.
    scan_grades = {}
    ls._resolve_grade(det, cache, scan_grades)
    ls._resolve_grade(det, cache, scan_grades)
    if len(calls) != 1:
        FAILURES.append(f"a duplicated candidate in one scan called the LLM: {calls}")

    # A different direction must not reuse the long verdict.
    short_det = dict(det, direction="short")
    scan_grades = {}
    _gd, hit3, _c, _ca = ls._resolve_grade(short_det, cache, scan_grades)
    if hit3:
        FAILURES.append("the cache reused a long verdict for a short setup")
    if len(calls) != 2:
        FAILURES.append(f"the flipped direction did not call the LLM: {calls}")

    # A price that moved must not reuse the verdict.
    moved = dict(det, last_close=det["last_close"] * 1.06)
    scan_grades = {}
    _gd, hit4, _c, _ca = ls._resolve_grade(moved, cache, scan_grades)
    if hit4:
        FAILURES.append("the cache reused a verdict for a price that moved")

    # An unknown direction is never cached: the key would be
    # "strategy|ticker|unknown" and could serve a different setup.
    unknown = dict(det, direction="")
    scan_grades = {}
    _gd, hit5, cdir5, cacheable5 = ls._resolve_grade(unknown, cache, scan_grades)
    if cacheable5:
        FAILURES.append("an unknown direction was marked cacheable")
    if hit5:
        FAILURES.append("an unknown direction reused a verdict")
    print("[scan] first call / reuse / in-scan dupe / flip / drift / unknown direction")


def main() -> int:
    check_cache_basics()
    check_resolve_grade()
    if FAILURES:
        print("\nFAILED:")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("\nOK: grade cache behaves")
    return 0


if __name__ == "__main__":
    sys.exit(main())
