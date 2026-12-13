#!/usr/bin/env python3
"""Live shadow maintenance: resolve paper trades, rebuild the learner,
write the comparison report.

This runs on its own half-hourly schedule instead of inside the live
scan job. The scan job has a four-minute budget and is already doing
the detectors; the paper tracker has to walk bars for every open
intent, and a scan that timed out because of the shadow would be a
worse trade-off than a report that is fifteen minutes old.

What it does, in order:

  1. Resolve the paper trades that have hit a stop or a target since
     their decision, using the same exit logic as the live tracker.
  2. Rebuild the learner state from the outcomes ledger. Only outcomes
     that had already resolved are folded in, so the state can never
     contain the result of a trade that was still open.
  3. Write the report: the bandit paper book against take-all and
     against CRT+Stair only, plus the reconciliation against the live
     book and the state of the Apex buffer.
  4. Send one Telegram line a day with the headline numbers.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))

import live_shadow  # noqa: E402
import apex_buffer  # noqa: E402

try:
    from zoneinfo import ZoneInfo
    HKT = ZoneInfo("Asia/Hong_Kong")
except Exception:
    HKT = timezone(timedelta(hours=8))


def _sync_shadow_pnl() -> None:
    """Recompute the shadow's own P/L per day from the outcomes ledger.

    Recomputed rather than accumulated, so a re-run of this script
    cannot double count.
    """
    accounts = apex_buffer.load_accounts()
    accounts = apex_buffer.refresh_from_ops_dd_hold(accounts)
    by_day = {}
    for outcome in live_shadow._read_jsonl(live_shadow.OUTCOMES_FILE):
        day = outcome.get("day")
        if not day:
            continue
        by_day[day] = round(by_day.get(day, 0.0)
                            + float(outcome.get("net_pnl_usd") or 0.0), 4)
    accounts["shadow_pnl_by_day"] = by_day
    apex_buffer.save_accounts(accounts)


def _send_tg(text: str) -> int:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat:
        return 0
    try:
        import requests
        r = requests.post(
            "https://api.telegram.org/bot" + token + "/sendMessage",
            json={"chat_id": chat, "text": text[:4000],
                  "disable_web_page_preview": True},
            timeout=15)
        return int(r.status_code)
    except Exception as e:
        print("  [tg] error: %s" % e)
        return 0


def _daily_digest(report: dict) -> None:
    cfg = live_shadow.load_config()
    rcfg = cfg.get("report") or {}
    if not rcfg.get("tg_daily", True):
        return
    marker = live_shadow.REPO / (rcfg.get("tg_marker")
                                 or "automation/reports/live_scan/bandit_shadow/tg_digest.json")
    today = datetime.now(HKT).strftime("%Y-%m-%d")
    state = {}
    if marker.exists():
        try:
            state = json.loads(marker.read_text())
        except Exception:
            state = {}
    if state.get("date") == today:
        return
    groups = report.get("groups") or {}
    bandit = groups.get("bandit") or {}
    take_all = groups.get("take_all") or {}
    crt = groups.get("crt_stair_only") or {}
    if not bandit.get("n"):
        return
    lines = [
        "<b>RL bandit live shadow (paper only)</b>",
        "",
        "signals resolved: %d | bandit take rate: %s" % (
            report.get("n_resolved", 0), report.get("take_rate")),
        "",
        "bandit      n=%s  P/L %s USD  R %s" % (
            bandit.get("n"), bandit.get("net_pnl_usd"), bandit.get("net_r")),
        "take-all    n=%s  P/L %s USD  R %s" % (
            take_all.get("n"), take_all.get("net_pnl_usd"), take_all.get("net_r")),
        "CRT+Stair   n=%s  P/L %s USD  R %s" % (
            crt.get("n"), crt.get("net_pnl_usd"), crt.get("net_r")),
        "",
        "reconciliation vs live book: %s matched, %s mismatched" % (
            (report.get("reconciliation") or {}).get("n_matched", 0),
            (report.get("reconciliation") or {}).get("n_mismatched", 0)),
        "",
        "<i>Shadow only. The live system did not change.</i>",
    ]
    code = _send_tg("\n".join(lines))
    print("  [tg] digest sent: %s" % code)
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(json.dumps({"date": today, "sent_at":
                                  datetime.now(timezone.utc).isoformat(),
                                  "code": code}, indent=2))


def main() -> int:
    print("[bandit-shadow] %s" % datetime.now(timezone.utc).isoformat())
    try:
        res = live_shadow.resolve_open_intents()
        print("  resolved=%s still_open=%s intents=%s outcomes=%s" % (
            res.get("resolved"), res.get("still_open"),
            res.get("n_intents"), res.get("n_outcomes")))
    except Exception as e:
        print("  resolve failed: %s: %s" % (type(e).__name__, e))
    try:
        _sync_shadow_pnl()
    except Exception as e:
        print("  shadow pnl sync failed: %s: %s" % (type(e).__name__, e))
    try:
        state = live_shadow.rebuild_state()
        print("  state rebuilt: %s outcomes in the posterior" % state.get("n_outcomes"))
    except Exception as e:
        print("  state rebuild failed: %s: %s" % (type(e).__name__, e))
    try:
        report = live_shadow.build_report()
        live_shadow.write_report(report)
    except Exception as e:
        print("  report failed: %s: %s" % (type(e).__name__, e))
        return 1
    groups = report.get("groups") or {}
    print("  bandit  n=%s pnl=%s R=%s" % (
        (groups.get("bandit") or {}).get("n"),
        (groups.get("bandit") or {}).get("net_pnl_usd"),
        (groups.get("bandit") or {}).get("net_r")))
    print("  takeall n=%s pnl=%s R=%s" % (
        (groups.get("take_all") or {}).get("n"),
        (groups.get("take_all") or {}).get("net_pnl_usd"),
        (groups.get("take_all") or {}).get("net_r")))
    print("  crt+str n=%s pnl=%s R=%s" % (
        (groups.get("crt_stair_only") or {}).get("n"),
        (groups.get("crt_stair_only") or {}).get("net_pnl_usd"),
        (groups.get("crt_stair_only") or {}).get("net_r")))
    rec = report.get("reconciliation") or {}
    print("  reconciliation: %s matched, %s mismatched" % (
        rec.get("n_matched"), rec.get("n_mismatched")))
    try:
        _daily_digest(report)
    except Exception as e:
        print("  digest failed: %s: %s" % (type(e).__name__, e))
    return 0


if __name__ == "__main__":
    sys.exit(main())
