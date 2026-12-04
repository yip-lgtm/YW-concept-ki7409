#!/usr/bin/env python3
"""E2 - strategy fidelity.

Does the detector implement the SOP? Not the parts that sound implemented,
but the parts that are.

The AWS sample this was modelled on judges a model that extracted a
strategy from a paper against the paper itself. Here the paper is the SOP
in docs/ and the extraction is the detector in automation/src/, and the
same question is worth asking: the SOP says a strategy has two models and
a stop cap, the detector is four hundred lines of Python, and nothing in
between checks that the code does what the document says.

That gap has already cost something. Argon-Gold has fired zero times since
it went live, and there are two explanations that look identical from the
outside: the detector does not implement the SOP, or the gates are too
strict. A fidelity judgement separates them.

The judge is a model, so it is not proof. It is evidence, recorded with the
SOP and the detector it read, so that a wrong judgement can be spotted and
overruled by a human rather than buried.

Run: python3 automation/scripts/audit_strategy_fidelity.py [--all] [--notify]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))

from report_audit_lib import (  # noqa: E402
    AMBER, OK, RED, REPO, HKT, Audit, notify_telegram, write_outputs,
)

CONFIG = REPO / "automation/config/strategy_fidelity.json"
MAX_SOP_CHARS = 24000
MAX_CODE_CHARS = 48000

RUBRIC = """You are checking whether an implementation of a trading strategy
actually implements the specification it claims to follow.

Judge these four things and nothing else:

1. COVERAGE. Does the code implement every model, rule and entry condition
   the specification states? A strategy documented as having two models is
   not faithfully implemented if only one of them is in the code.
2. PARAMETERS. Are the concrete numbers in the code the numbers in the
   specification - indicator periods, thresholds, the stop distance cap,
   the take profit ratio? A different period or a wider stop is a
   divergence even if the shape is the same.
3. FLOW. Do the entry, stop, take profit and time filters in the code
   happen in the order and on the conditions the specification describes?
4. OVERRIDES. Does the code contain logic the specification does not
   describe, or logic that silently bypasses it?

Answer with JSON only, in exactly this shape:

{"verdict": "faithful" | "partial" | "divergent",
 "score": <0-100>,
 "missing_rules": ["<a rule in the spec with no code behind it>"],
 "divergences": ["<where the code contradicts the spec>"],
 "unexplained_logic": ["<code behaviour the spec does not describe>"],
 "notes": "<two sentences at most>"}

Use "faithful" only when the code implements the whole specification and
contradicts nothing. Use "partial" when the core is there but rules,
parameters or conditions are missing or wrong. Use "divergent" when the
code implements a different strategy from the one described.
"""


def _read(path: Path, limit: int) -> str:
    try:
        text = path.read_text(errors="ignore")
    except Exception as exc:
        return "<!-- could not read %s: %s -->" % (path, exc)
    if len(text) <= limit:
        return text
    return text[:limit] + "\n<!-- truncated at %d characters -->" % limit


def load_config() -> dict:
    try:
        return json.loads(CONFIG.read_text())
    except Exception:
        return {}


def judge(strategy: dict) -> dict:
    """Ask the model whether the detector implements the SOP."""
    sop_path = REPO / strategy["sop"]
    code_path = REPO / strategy["detector"]
    if not sop_path.exists() or not code_path.exists():
        return {
            "verdict": "unverifiable",
            "score": 0,
            "missing_rules": [],
            "divergences": [],
            "unexplained_logic": [],
            "notes": "the SOP or the detector is not in the repository",
            "error": "missing file",
        }
    prompt = (
        "SPECIFICATION (the SOP document)\n"
        "-----\n%s\n"
        "-----\nIMPLEMENTATION (the detector source)\n"
        "-----\n%s\n"
        "-----\nJudge the implementation against the specification."
        % (_read(sop_path, MAX_SOP_CHARS), _read(code_path, MAX_CODE_CHARS))
    )
    try:
        from llm_client import chat
    except Exception as exc:
        return {
            "verdict": "unverifiable", "score": 0,
            "missing_rules": [], "divergences": [],
            "unexplained_logic": [],
            "notes": "could not load the model client: %s" % exc,
            "error": "no client",
        }
    try:
        # The thinking is turned off on purpose. A judge that has to answer in
        # a fixed shape burns the whole token budget reasoning about a long
        # document and never emits the answer at all.
        answer = chat(prompt, system=RUBRIC, max_tokens=4000, temperature=0.0,
                      timeout=240, thinking="disabled")
    except Exception as exc:
        return {
            "verdict": "unverifiable", "score": 0,
            "missing_rules": [], "divergences": [],
            "unexplained_logic": [],
            "notes": "the model call failed: %s" % exc,
            "error": "call failed",
        }
    # The client answers with (content, error).
    if isinstance(answer, tuple):
        content, error = (answer + ("",))[:2] if len(answer) == 1 else answer
        if error:
            return {
                "verdict": "unverifiable", "score": 0,
                "missing_rules": [], "divergences": [],
                "unexplained_logic": [],
                "notes": str(error),
                "error": str(error),
            }
        answer = content
    return _parse(answer)


THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)


def _parse(answer) -> dict:
    text = answer if isinstance(answer, str) else str(answer)
    # The model thinks out loud before it answers. The thinking is not the
    # answer, and it is often the only reason a reply looks unparseable.
    text = THINK_RE.sub("", text)
    text = text.replace("</think>", "").strip()
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return {
            "verdict": "unverifiable", "score": 0,
            "missing_rules": [], "divergences": [], "unexplained_logic": [],
            "notes": "the model did not answer with JSON; it answered: %s"
                     % text[-300:],
            "error": "bad answer",
        }
    try:
        data = json.loads(text[start:end + 1])
    except Exception as exc:
        return {
            "verdict": "unverifiable", "score": 0,
            "missing_rules": [], "divergences": [], "unexplained_logic": [],
            "notes": "could not read the model's JSON: %s" % exc,
            "error": "bad json",
        }
    for key in ("missing_rules", "divergences", "unexplained_logic"):
        if not isinstance(data.get(key), list):
            data[key] = []
    return data


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true",
                    help="judge every strategy in the manifest, not just the "
                         "enabled ones")
    ap.add_argument("--notify", action="store_true")
    ap.add_argument("--out", default="automation/reports/report_audit")
    args = ap.parse_args()

    audit = Audit()
    config = load_config()
    strategies = config.get("strategies") or []
    if not args.all:
        strategies = [s for s in strategies if s.get("enabled")]
    if not strategies:
        audit.amber("strategy_fidelity", "strategies judged", "none", "",
                    "none enabled", "no strategy is enabled for judging")
    for strategy in strategies:
        print("[fidelity] judging %s" % strategy.get("id"))
        result = judge(strategy)
        verdict = result.get("verdict")
        subject = "%s (%s)" % (strategy.get("name") or strategy.get("id"),
                              strategy.get("id"))
        if verdict == "faithful":
            audit.ok("strategy_fidelity", "implements the SOP", subject)
            continue
        if verdict == "unverifiable":
            audit.amber("strategy_fidelity", "implements the SOP", subject,
                        "a judgement", verdict, result.get("notes", ""))
            continue
        missing = len(result.get("missing_rules") or [])
        divergences = len(result.get("divergences") or [])
        detail = "; ".join(
            (["missing: " + ", ".join(result["missing_rules"][:3])] if missing else [])
            + (["diverges: " + ", ".join(result["divergences"][:3])] if divergences else [])
        )
        severity = RED if verdict == "divergent" else AMBER
        audit.add("strategy_fidelity", "implements the SOP", severity, subject,
                  expected="the SOP implemented in code",
                  actual="%s (score %s)" % (verdict, result.get("score")),
                  detail=detail or result.get("notes", ""))

    json_path, md_path = write_outputs(
        audit, REPO / args.out,
        "Report audit - strategy fidelity",
        "Whether each detector implements the SOP it is documented against.",
        name="fidelity")
    print("[fidelity] %s" % audit.summary_line())
    print("[fidelity] wrote %s" % json_path)
    if args.notify:
        sent = notify_telegram(audit)
        print("[fidelity] telegram: %s" % ("sent" if sent else "not sent"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
