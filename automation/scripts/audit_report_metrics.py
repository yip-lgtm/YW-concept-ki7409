#!/usr/bin/env python3
"""E1 - metrics faithfulness.

Recompute every published number from the trade logs and compare it with
the number on the page. A report that says "CRT: 195 trades, PF 1.30,
$3,487" is only worth something if those three numbers can be produced again
from the trades the system actually made.

How a report is matched against the data

The trade logs are append-only. A report that counted N closed trades saw
the first N of them in file order; whatever has been written since does not
change what it saw. So the comparison is against a prefix of the log, not
against a time window of today's data.

The window still matters on its left edge: the board counts the trades of
the last N days, so the caller supplies where that window started and the
audit looks for the prefix that reproduces the reported numbers. A workflow
that ran a few minutes late moved the edge with it, so a few edges either
side of the scheduled one are tried before the audit concludes that nothing
reproduces the report.

Where the report sums the stored pnl_usd rather than recomputing it, the
audit says so, because that is a different kind of wrong: the number was
right under the old definition and is wrong under the current one.

Run: python3 automation/scripts/audit_report_metrics.py [--notify]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))

from report_audit_lib import (  # noqa: E402
    AMBER, OK, RED, REPO, HKT, Audit, compare_metrics, group_by_strategy,
    legacy_pnl, load_trades, match_prefix, match_prefix_window,
    notify_telegram, parse_ts, since_candidates, write_outputs,
)

ROW_FIELDS = ("n_trades", "wins", "losses", "win_rate", "profit_factor",
              "total_R", "total_pnl_usd")


def _strategy_filters() -> dict:
    """Read the id -> (name, ticker) mapping out of strategy_ranking.py.

    Parsed from the source rather than imported: importing that script
    writes ranking files as a side effect, and an audit that rewrites what
    it audits is worse than no audit.
    """
    src = REPO / "automation/scripts/strategy_ranking.py"
    try:
        text = src.read_text()
    except Exception:
        return {}
    start = text.find("STRATEGY_FILTERS")
    if start < 0:
        return {}
    end = text.find("\n}", start)
    block = text[start:end if end > 0 else len(text)]
    out = {}
    pattern = re.compile(r'"([a-z0-9\-_]+)"\s*:\s*\("([^"]+)"\s*,\s*(None|"[^"]*")\)')
    for key, name, ticker in pattern.findall(block):
        out[key] = (name, None if ticker == "None" else ticker.strip('"'))
    return out


def _cron_slot(date_str):
    """00:00 HKT on the report's date, which is 16:00 UTC the day before."""
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
    except (TypeError, ValueError):
        return None
    return (d - timedelta(days=1)).replace(hour=16, minute=0, second=0,
                                          tzinfo=timezone.utc)


def _check_row(audit, family, subject, trades, sincs, reported, fields,
               percent_win_rate=False, anchored=True):
    """Match one published row against the trades, and record the outcome."""
    expected = dict(reported)
    if percent_win_rate:
        expected["win_rate"] = (expected.get("win_rate") or 0) / 100.0
    for since in sincs:
        hit, _ = match_prefix_window(trades, expected, since=since,
                                     fields=fields)
        if hit is not None:
            audit.ok(family, "row metrics", subject)
            return True
    # Did it match under the old dollar definition instead?
    for since in sincs:
        hit, _ = match_prefix_window(trades, expected, since=since,
                                     fields=fields, pnl_fn=legacy_pnl)
        if hit is not None:
            audit.red(family, "row metrics", subject,
                      "the canonical dollar result", "the stored pnl_usd figure",
                      "the report sums the stored pnl_usd field. Trades closed "
                      "before the sizing fix recorded the bare price difference "
                      "there, which was dollars only on BTC-USD, so the "
                      "published dollar figure is not the dollar result.")
            return False
    shown = ", ".join("%s=%s" % (f, reported[f]) for f in fields if f in reported)
    if not anchored:
        audit.amber(family, "row metrics", subject,
                    "a window reproducing %s" % shown,
                    "no prefix reproduces this row",
                    "the report has no reliable generation time, so this "
                    "number cannot be checked either way")
        return False
    audit.red(family, "row metrics", subject,
              "a prefix reproducing %s" % shown,
              "no prefix of the trade log reproduces this row",
              "the numbers cannot be produced from the trade log at all")
    return False


# --------------------------------------------------------------------------
# ranking_24h
# --------------------------------------------------------------------------

def audit_ranking_24h(audit, trades):
    path = REPO / "automation/reports/strategy_ranking/24h/ranking_24h.json"
    if not path.exists():
        audit.amber("ranking_24h", "report exists", "ranking_24h.json", "",
                    "missing", "the 24h board has not been generated")
        return
    report = json.loads(path.read_text())
    hours = int(report.get("window_hours") or 24)
    by_name = group_by_strategy(trades)
    anchor = parse_ts(report.get("hkt_timestamp"))
    sincs = since_candidates(anchor, timedelta(hours=hours))
    for row in report.get("ranking", []):
        name = row.get("strategy")
        # This board pools every ticker of a strategy into one row and
        # prints the ticker of the first trade it saw.
        rows = by_name.get(name, [])
        reported = {
            "n_trades": row.get("n_trades"),
            "wins": row.get("n_wins"),
            "losses": row.get("n_losses"),
            "win_rate": row.get("win_rate") or 0,
            "profit_factor": row.get("profit_factor"),
            "total_R": row.get("total_R"),
            "total_pnl_usd": row.get("total_pnl_usd"),
        }
        _check_row(audit, "ranking_24h", "%s %s" % (name, row.get("ticker")),
                   rows, sincs, reported, ROW_FIELDS, percent_win_rate=True,
                   anchored=bool(sincs))


# --------------------------------------------------------------------------
# ranking_<date>.json
# --------------------------------------------------------------------------

def audit_ranking_daily(audit, trades):
    folder = REPO / "automation/reports/strategy_ranking"
    if not folder.exists():
        return
    files = [f for f in sorted(folder.glob("ranking_2*.json"))
             if not f.name.startswith(("ranking_24h", "ranking_7d", "ranking_today"))]
    if not files:
        audit.amber("ranking_daily", "report exists", "ranking_<date>.json", "",
                    "missing", "no daily ranking board on disk")
        return
    path = files[-1]
    report = json.loads(path.read_text())
    days = int(report.get("days") or 20)
    filters = _strategy_filters()
    if not filters:
        audit.amber("ranking_daily", "strategy mapping", path.name, "",
                    "unknown", "could not read STRATEGY_FILTERS",
                    "without the id to strategy mapping the rows cannot be "
                    "recomputed")
        return
    by_name = group_by_strategy(trades)
    sincs = since_candidates(_cron_slot(report.get("date")), timedelta(days=days))
    for row in report.get("ranking", []):
        meta = row.get("strategy") or {}
        sid = meta.get("id")
        if sid not in filters:
            audit.amber("ranking_daily", "strategy mapping",
                        "%s (%s)" % (meta.get("name"), sid), "",
                        "unknown", "no filter mapping for this id")
            continue
        name, ticker = filters[sid]
        rows = by_name.get(name, [])
        if ticker:
            rows = [t for t in rows if t.get("ticker") == ticker]
        reported = {
            "n_trades": row.get("n_trades"),
            "wins": row.get("wins"),
            "losses": row.get("losses"),
            "win_rate": row.get("win_rate"),
            "profit_factor": row.get("profit_factor"),
            "rr_ratio": row.get("rr_ratio"),
            "total_R": row.get("total_R"),
            "total_pnl_usd": row.get("total_pnl_usd"),
        }
        _check_row(audit, "ranking_daily", "%s (%s)" % (meta.get("name"), sid),
                   rows, sincs, reported, ROW_FIELDS + ("rr_ratio",),
                   anchored=bool(sincs))


# --------------------------------------------------------------------------
# rl_iteration
# --------------------------------------------------------------------------

def audit_rl_iteration(audit, trades):
    folder = REPO / "automation/reports/rl_iteration"
    if not folder.exists():
        return
    files = sorted(folder.glob("ab_*.json"))
    if not files:
        return
    path = files[-1]
    report = json.loads(path.read_text())
    # The A/B report reads the live log only.
    live = [t for t in trades if t.get("_source") == "live" and t.get("exit_arm")]
    for arm in ("rl", "control"):
        block = report.get(arm) or {}
        if not int(block.get("n") or 0):
            continue
        rows = [t for t in live
                if (t.get("exit_arm") or "").lower() == arm]
        reported = {
            "n_trades": block.get("n"),
            "wins": block.get("wins"),
            "win_rate": (block.get("wr") or 0) / 100.0,
            "profit_factor": block.get("pf"),
            "total_R": block.get("total_r"),
            "total_pnl_usd": block.get("pnl"),
        }
        fields = ("n_trades", "wins", "win_rate", "profit_factor", "total_R",
                  "total_pnl_usd")
        hit, _ = match_prefix(rows, reported, fields)
        if hit is not None:
            audit.ok("rl_iteration", "arm metrics", "%s arm" % arm)
            continue
        legacy_hit, _ = match_prefix(rows, reported, fields, pnl_fn=legacy_pnl)
        if legacy_hit is not None:
            audit.red("rl_iteration", "arm metrics", "%s arm" % arm,
                      "the canonical dollar result", "the stored pnl_usd figure",
                      "the report sums the stored pnl_usd field, which for "
                      "trades closed before the sizing fix was the bare price "
                      "difference rather than dollars")
            continue
        audit.red("rl_iteration", "arm metrics", "%s arm" % arm,
                  "the first %s armed trades" % reported["n_trades"],
                  "no prefix of the armed trades reproduces these numbers",
                  "this arm decides whether the RL exit policy stays on")


# --------------------------------------------------------------------------
# weight_optimization
# --------------------------------------------------------------------------

def audit_weight_optimization(audit, trades):
    folder = REPO / "automation/reports/weight_optimization"
    if not folder.exists():
        return
    files = sorted(folder.glob("weight_*.json"))
    if not files:
        return
    path = files[-1]
    report = json.loads(path.read_text())
    days = int(report.get("window_days") or 14)
    by_name = group_by_strategy(trades)
    sincs = since_candidates(_cron_slot(report.get("date")), timedelta(days=days))
    for cand in report.get("candidates", []):
        name = cand.get("strategy")
        m = cand.get("metrics") or {}
        if not name or not m:
            continue
        rows = by_name.get(name, [])
        reported = {
            "n_trades": m.get("n"),
            "win_rate": m.get("wr"),
            "profit_factor": m.get("pf"),
            "total_R": m.get("total_r"),
            "total_pnl_usd": m.get("pnl"),
        }
        fields = ("n_trades", "win_rate", "profit_factor", "total_R",
                  "total_pnl_usd")
        _check_row(audit, "weight_optimization", name, rows, sincs, reported,
                   fields, anchored=False)


# --------------------------------------------------------------------------
# provenance
# --------------------------------------------------------------------------

def audit_backtest_provenance(audit):
    """Numbers that no data file can reproduce.

    The ranking board's backtest columns were a literal table typed into
    strategy_ranking.py in August. They are not derived from any trade log,
    so no recomputation can confirm them - which is the point: a number
    nobody can reproduce is a number nobody should read as evidence.
    """
    src = REPO / "automation/scripts/strategy_ranking.py"
    if not src.exists():
        return
    text = src.read_text()
    if "historical = {" not in text:
        return
    start = text.find("historical = {")
    end = text.find("\n    }", start)
    block = text[start:end if end > 0 else len(text)]
    for sid, body in re.findall(r'"([a-z0-9\-]+)":\s*\{([^}]*)\}', block):
        m = re.search(r'"n_trades":\s*([0-9]+)', body)
        audit.amber("backtest_provenance", "derivable from a data file", sid,
                    "no source", "%s trades" % (m.group(1) if m else "?"),
                    "the backtest row is a literal in strategy_ranking.py, not "
                    "a result computed from any trade log")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--notify", action="store_true",
                    help="send a Telegram message when something is flagged")
    ap.add_argument("--out", default="automation/reports/report_audit")
    args = ap.parse_args()

    audit = Audit()
    trades = load_trades()
    print("[audit] %d closed trades loaded" % len(trades))

    audit_ranking_24h(audit, trades)
    audit_ranking_daily(audit, trades)
    audit_rl_iteration(audit, trades)
    audit_weight_optimization(audit, trades)
    audit_backtest_provenance(audit)

    json_path, md_path = write_outputs(
        audit, REPO / args.out,
        "Report audit - metrics faithfulness",
        "Every published number recomputed from the trade logs and compared "
        "with the number on the page.", name="metrics")
    print("[audit] %s" % audit.summary_line())
    print("[audit] wrote %s" % json_path)
    print("[audit] wrote %s" % md_path)

    if args.notify:
        sent = notify_telegram(audit)
        print("[audit] telegram: %s" % ("sent" if sent else "not sent"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
