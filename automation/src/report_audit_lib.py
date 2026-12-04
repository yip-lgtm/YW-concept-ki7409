"""Shared machinery for the report audit layer.

Three checks, all asking one question in different ways: does the number in
the report still match the data the report claims to come from?

  metrics-faithfulness    recompute from the trade logs, compare to the report
  strategy-fidelity       ask a model whether the detector implements the SOP
  workflow-completeness   did every step of the pipeline produce its output

The audit never blocks the pipeline. It writes a report, marks what does not
add up, and tells the user once. A trading system that stops running because
a report is stale is worse than a trading system with a stale report.

Two severities, and the difference matters:

  red    the recomputed value disagrees with the reported value. Something
         is wrong: a fabricated row, the wrong multiplier, a filter that no
         longer matches the code, or a report that was never regenerated.
  amber  the report carries numbers that cannot be checked against any data
         file. That is not a mismatch, but it is the same species of risk:
         a number nobody can reproduce.

The dollar result is always recomputed through contract_specs.trade_pnl_usd
rather than read from the trade's stored pnl_usd. The stored field is a
cache that is not comparable across the sizing changeover: trades closed
before that fix recorded the bare price difference, which was dollars only on
BTC-USD.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

from contract_specs import trade_pnl_usd

RED = "red"
AMBER = "amber"
OK = "ok"

TRADE_LOGS = {
    "live": "automation/reports/live_scan/trades.jsonl",
    "ocs": "automation/reports/ocs_btc_5m/trades.jsonl",
    "ttrades": "automation/reports/ttrades_btc/trades.jsonl",
}

# The OCS log carries no strategy field: that tracker writes one position
# for the only instrument it trades. The board names it for the log.
FORCE_NAME = {"ocs": "OCS-BTC-5m"}

HKT = timezone(timedelta(hours=8))


def find_repo() -> Path:
    """Locate the repo root without hard-coding one machine's path."""
    if "GITHUB_WORKSPACE" in os.environ:
        return Path(os.environ["GITHUB_WORKSPACE"])
    for parent in Path(__file__).resolve().parents:
        if (parent / "automation").is_dir():
            return parent
    return Path("/workspace/YW-concept-ki7409")


REPO = find_repo()


@dataclass
class Finding:
    """One thing the audit noticed."""
    family: str
    check: str
    severity: str
    subject: str
    expected: str = ""
    actual: str = ""
    detail: str = ""

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass
class Audit:
    """Collects findings and renders them."""
    findings: list = field(default_factory=list)

    def add(self, family, check, severity, subject, expected="", actual="", detail=""):
        f = Finding(family, check, severity, subject, expected, actual, detail)
        self.findings.append(f)
        return f

    def red(self, family, check, subject, expected="", actual="", detail=""):
        return self.add(family, check, RED, subject, expected, actual, detail)

    def amber(self, family, check, subject, expected="", actual="", detail=""):
        return self.add(family, check, AMBER, subject, expected, actual, detail)

    def ok(self, family, check, subject, expected="", actual="", detail=""):
        return self.add(family, check, OK, subject, expected, actual, detail)

    def counts(self) -> dict:
        out = {RED: 0, AMBER: 0, OK: 0}
        for f in self.findings:
            out[f.severity] = out.get(f.severity, 0) + 1
        return out

    def by_severity(self, severity) -> list:
        return [f for f in self.findings if f.severity == severity]

    def summary_line(self) -> str:
        c = self.counts()
        return "red=%d amber=%d ok=%d" % (c[RED], c[AMBER], c[OK])


# --------------------------------------------------------------------------
# loading trades
# --------------------------------------------------------------------------

def parse_ts(value):
    """Parse the several timestamp shapes the trade logs carry."""
    if not value:
        return None
    text = str(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def load_trades(sources=("live", "ocs", "ttrades")) -> list:
    """Every closed trade from the given logs, with its source attached."""
    out = []
    for source in sources:
        rel = TRADE_LOGS.get(source)
        if not rel:
            continue
        path = REPO / rel
        if not path.exists():
            continue
        try:
            lines = path.read_text(errors="ignore").splitlines()
        except Exception:
            continue
        for line in lines:
            line = line.strip()
            if not line or line[0] in "<=>":
                continue
            try:
                t = json.loads(line)
            except Exception:
                continue
            if not isinstance(t, dict):
                continue
            if t.get("status") != "closed":
                continue
            if not t.get("strategy") and source in FORCE_NAME:
                t["strategy"] = FORCE_NAME[source]
            t["_source"] = source
            out.append(t)
    return out


def in_window(trades, since=None, until=None) -> list:
    """Trades whose exit falls inside [since, until]."""
    out = []
    for t in trades:
        ts = parse_ts(t.get("exit_time") or t.get("entry_time"))
        if ts is None:
            continue
        if since and ts < since:
            continue
        if until and ts > until:
            continue
        out.append(t)
    return out


def group_by_strategy(trades) -> dict:
    """{strategy name: [trades]} - the shape the board groups by."""
    out = {}
    for t in trades:
        name = t.get("strategy")
        if not name:
            continue
        out.setdefault(name, []).append(t)
    return out


# --------------------------------------------------------------------------
# metrics
# --------------------------------------------------------------------------

def trade_metrics(trades) -> dict:
    """The board's numbers, computed from the trade log.

    PF is capped the way the board caps it: a window with no loss is a PF of
    10.0, not infinity, because infinity breaks every downstream sort.
    """
    rs = [float(t.get("R_multiple") or 0) for t in trades]
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r <= 0]
    n = len(rs)
    gross_win = sum(wins)
    gross_loss = abs(sum(losses))
    pf = gross_win / gross_loss if gross_loss > 0 else (10.0 if gross_win > 0 else 0.0)
    avg_win = (gross_win / len(wins)) if wins else 0.0
    avg_loss = (abs(sum(losses)) / len(losses)) if losses else 0.0
    rr = avg_win / avg_loss if avg_loss > 0 else (10.0 if avg_win > 0 else 0.0)
    return {
        "n_trades": n,
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": round(len(wins) / n, 4) if n else 0.0,
        "profit_factor": round(pf, 3),
        "rr_ratio": round(rr, 3),
        "avg_win_R": round(avg_win, 3),
        "avg_loss_R": round(avg_loss, 3),
        "total_R": round(sum(rs), 3),
        "total_pnl_usd": round(sum(trade_pnl_usd(t) for t in trades), 2),
    }


def legacy_trade_metrics(trades) -> dict:
    """The same numbers, computed the old way.

    Before the sizing fix, the published dollar figure was the stored
    pnl_usd field, which for trades closed before that fix held the bare
    price difference. Recomputing it this way tells the audit whether a
    mismatch is a wrong number or a number that was right under the old
    definition and is wrong under the current one.
    """
    rs = [float(t.get("R_multiple") or 0) for t in trades]
    wins = [r for r in rs if r > 0]
    losses = [r for r in rs if r <= 0]
    n = len(rs)
    gross_win = sum(wins)
    gross_loss = abs(sum(losses))
    pf = gross_win / gross_loss if gross_loss > 0 else (10.0 if gross_win > 0 else 0.0)
    return {
        "n_trades": n,
        "wins": len(wins),
        "losses": len(losses),
        "profit_factor": round(pf, 3),
        "total_R": round(sum(rs), 3),
        "total_pnl_usd": round(sum(float(t.get("pnl_usd") or 0) for t in trades), 2),
    }




# --------------------------------------------------------------------------
# matching a snapshot
# --------------------------------------------------------------------------

def _window_metrics(count, wins, losses, sum_r, gross_win, gross_loss, sum_pnl):
    pf = gross_win / gross_loss if gross_loss > 0 else (10.0 if gross_win > 0 else 0.0)
    avg_win = gross_win / wins if wins else 0.0
    avg_loss = gross_loss / losses if losses else 0.0
    rr = avg_win / avg_loss if avg_loss > 0 else (10.0 if avg_win > 0 else 0.0)
    return {
        "n_trades": count,
        "wins": wins,
        "losses": losses,
        "win_rate": round(wins / count, 4) if count else 0.0,
        "profit_factor": round(pf, 3),
        "rr_ratio": round(rr, 3),
        "avg_win_R": round(avg_win, 3),
        "avg_loss_R": round(avg_loss, 3),
        "total_R": round(sum_r, 3),
        "total_pnl_usd": round(sum_pnl, 2),
    }


def legacy_pnl(trade) -> float:
    """The dollar figure the way the board used to read it."""
    return float(trade.get("pnl_usd") or 0)


def match_prefix_window(trades, reported, since=None, fields=None,
                     tol=0.01, pnl_fn=None):
    """Match a published report against a prefix of the trade log.

    The logs are append-only, so a report that counted N closed trades saw
    the first N of them in file order - whatever has been appended since
    does not change what it saw. That makes a prefix, not a time window, the
    right thing to compare against.

    The window still matters on its left edge: the report counted the
    trades of the last N days, so the caller supplies the start of that
    window and this function looks for the prefix that reproduces the
    reported numbers.

    Returns (prefix_length, metrics) on a match, else (None, None).
    """
    rows = []
    for t in trades:
        ts = parse_ts(t.get("exit_time") or t.get("entry_time"))
        if ts is None:
            continue
        if since and ts < since:
            continue
        rows.append((ts, float(t.get("R_multiple") or 0),
                     (pnl_fn or trade_pnl_usd)(t)))
    sum_r = gross_win = gross_loss = sum_pnl = 0.0
    wins = 0
    # The empty prefix is a real answer: a strategy that was paused has a
    # row of zeroes on the board, and that row is correct.
    empty = _window_metrics(0, 0, 0, 0.0, 0.0, 0.0, 0.0)
    if not compare_metrics(empty, reported, tol=tol, fields=fields):
        return 0, empty
    for k, (_, r, pnl) in enumerate(rows, start=1):
        sum_r += r
        sum_pnl += pnl
        if r > 0:
            gross_win += r
            wins += 1
        else:
            gross_loss += abs(r)
        m = _window_metrics(k, wins, k - wins, sum_r, gross_win, gross_loss,
                            sum_pnl)
        if not compare_metrics(m, reported, tol=tol, fields=fields):
            return k, m
    return None, None


def match_window(trades, reported, window, fields, tol=0.01,
                 pnl_fn=None, anchors=()):
    """Find the moment whose trailing window reproduces the reported numbers.

    A report is a snapshot of a window that was still moving when it was
    written, so pinning the comparison to the report's own timestamp is
    wrong: trades that closed before that timestamp can still have been
    appended to the log afterwards, because the tracker writes closed
    trades on its own schedule rather than in real time.

    So the audit slides the window over the trades and looks for the one
    that reproduces the report. The candidate moments are every trade exit
    time, plus the anchors the caller supplies - the report's own
    timestamp and now. The anchors matter: a strategy that was paused for
    a month has no trade exit times near the report, and the only window
    that matches its row of zeroes is the one ending at the report.

    If no window reproduces the report, the numbers cannot be produced from
    the data at all, and that is worth a red finding.

    Returns the matching window end, or None.
    """
    rows = []
    for t in trades:
        ts = parse_ts(t.get("exit_time") or t.get("entry_time"))
        if ts is None:
            continue
        rows.append((ts, float(t.get("R_multiple") or 0),
                     (pnl_fn or trade_pnl_usd)(t)))
    rows.sort(key=lambda r: r[0])
    n = len(rows)

    # Prefix sums make every window O(1).
    pre_r = [0.0]
    pre_win = [0.0]
    pre_loss = [0.0]
    pre_pnl = [0.0]
    pre_nwin = [0]
    for _, r, pnl in rows:
        pre_r.append(pre_r[-1] + r)
        pre_pnl.append(pre_pnl[-1] + pnl)
        if r > 0:
            pre_win.append(pre_win[-1] + r)
            pre_loss.append(pre_loss[-1])
            pre_nwin.append(pre_nwin[-1] + 1)
        else:
            pre_win.append(pre_win[-1])
            pre_loss.append(pre_loss[-1] + abs(r))
            pre_nwin.append(pre_nwin[-1])

    def metrics_for(left, right):
        """left..right inclusive."""
        return _window_metrics(
            right - left + 1,
            pre_nwin[right + 1] - pre_nwin[left],
            (right + 1 - left) - (pre_nwin[right + 1] - pre_nwin[left]),
            pre_r[right + 1] - pre_r[left],
            pre_win[right + 1] - pre_win[left],
            pre_loss[right + 1] - pre_loss[left],
            pre_pnl[right + 1] - pre_pnl[left])

    def match_at(end):
        left = 0
        right = -1
        for i in range(n):
            if rows[i][0] <= end:
                right = i
            else:
                break
        lo = 0
        for i in range(right + 1):
            if rows[i][0] >= end - window:
                lo = i
                break
        else:
            lo = right + 1
        if right < 0 or lo > right:
            m = _window_metrics(0, 0, 0, 0.0, 0.0, 0.0, 0.0)
        else:
            m = metrics_for(lo, right)
        if not compare_metrics(m, reported, tol=tol, fields=fields):
            return end, m
        return None, None

    candidates = sorted(set([r[0] for r in rows] + [a for a in anchors if a]))
    for end in candidates:
        hit, m = match_at(end)
        if hit is not None:
            return hit, m
    return None, None


def match_prefix(rows, reported, fields, tol=0.01, pnl_fn=None):
    """Match the first N rows of a growing log against the report.

    The logs are append-only, so a report that counted N closed trades saw
    the first N of them in file order, whatever has been appended since.
    """
    try:
        n = int(reported.get("n_trades"))
    except (TypeError, ValueError):
        return None, None
    if n <= 0 or n > len(rows):
        return None, None
    subset = rows[:n]
    m = _window_metrics(
        len(subset),
        sum(1 for t in subset if float(t.get("R_multiple") or 0) > 0),
        sum(1 for t in subset if float(t.get("R_multiple") or 0) <= 0),
        sum(float(t.get("R_multiple") or 0) for t in subset),
        sum(float(t.get("R_multiple") or 0) for t in subset
            if float(t.get("R_multiple") or 0) > 0),
        sum(abs(float(t.get("R_multiple") or 0)) for t in subset
            if float(t.get("R_multiple") or 0) <= 0),
        sum((pnl_fn or trade_pnl_usd)(t) for t in subset))
    if compare_metrics(m, reported, tol=tol, fields=fields):
        return None, None
    return rows[:n][-1].get("exit_time"), m


def since_candidates(anchor, window, deltas=12, step_minutes=15):
    """The left edge of the window, with a little room after it.

    A workflow that ran a few minutes late moved the edge with it, so the
    audit tries the scheduled edge and the ones just after it before it
    concludes that nothing reproduces the report.
    """
    if anchor is None:
        return []
    out = []
    for i in range(deltas + 1):
        out.append(anchor - window + step_minutes * timedelta(minutes=i))
    return out

def close_enough(expected, actual, tol) -> bool:
    """Compare two numbers, allowing for the rounding each report does."""
    try:
        e = float(expected)
        a = float(actual)
    except (TypeError, ValueError):
        return False
    if e == a:
        return True
    scale = max(abs(e), abs(a), 1.0)
    return abs(e - a) <= tol * scale


def compare_metrics(expected, actual, tol=0.01, fields=None) -> list:
    """Return [(field, expected, actual)] for every metric that disagrees."""
    fields = fields or ("n_trades", "wins", "losses", "win_rate",
                        "profit_factor", "rr_ratio", "total_R",
                        "total_pnl_usd")
    bad = []
    for key in fields:
        if key not in expected or key not in actual:
            continue
        if key in ("n_trades", "wins", "losses"):
            if int(expected[key]) != int(actual[key]):
                bad.append((key, expected[key], actual[key]))
            continue
        if not close_enough(expected[key], actual[key], tol):
            bad.append((key, expected[key], actual[key]))
    return bad


# --------------------------------------------------------------------------
# output
# --------------------------------------------------------------------------

def _fmt(value) -> str:
    if isinstance(value, float):
        return "%.4g" % value
    return str(value)


def render_markdown(audit, title, subtitle="") -> str:
    counts = audit.counts()
    lines = ["# %s" % title, ""]
    if subtitle:
        lines += [subtitle, ""]
    lines += [
        "**%d red** - %d amber - %d ok" % (counts[RED], counts[AMBER], counts[OK]),
        "",
        "red = the recomputed value disagrees with the reported value.",
        "amber = a number with no data file to check it against.",
        "",
    ]
    for severity, heading in ((RED, "Red - does not add up"),
                              (AMBER, "Amber - cannot be verified")):
        items = audit.by_severity(severity)
        if not items:
            continue
        lines += ["## %s" % heading, ""]
        lines += ["| Family | Subject | Check | Expected | Reported |",
                  "|---|---|---|---|---|"]
        for f in items:
            lines.append("| %s | %s | %s | %s | %s |" % (
                f.family, f.subject, f.check,
                _fmt(f.expected), _fmt(f.actual)))
        lines.append("")
        for f in items:
            if f.detail:
                lines.append("- **%s** - %s" % (f.subject, f.detail))
        lines.append("")
    oks = audit.by_severity(OK)
    if oks:
        lines += ["## Verified", ""]
        for f in oks:
            lines.append("- %s: %s" % (f.subject, f.check))
        lines.append("")
    return "\n".join(lines)


def write_outputs(audit, out_dir, title, subtitle="", name="audit") -> tuple:
    """Write the JSON and the Markdown side by side. Returns the paths.

    The name keeps the three audits from overwriting each other: the
    metrics audit, the fidelity judge and the workflow check all live in
    the same directory and each owns its own files.
    """
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(HKT).strftime("%Y%m%d_%H%M%S")
    json_path = out_dir / ("%s_%s.json" % (name, stamp))
    md_path = out_dir / ("%s_%s.md" % (name, stamp))
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "generated_at_hkt": datetime.now(HKT).strftime("%Y-%m-%d %H:%M HKT"),
        "counts": audit.counts(),
        "findings": [f.as_dict() for f in audit.findings],
    }
    body = json.dumps(payload, indent=2, ensure_ascii=False)
    json_path.write_text(body)
    md_path.write_text(render_markdown(audit, title, subtitle))
    # A stable name too, so the workflow can commit something predictable.
    (out_dir / ("%s_latest.json" % name)).write_text(body)
    (out_dir / ("%s_latest.md" % name)).write_text(
        render_markdown(audit, title, subtitle))
    return json_path, md_path


def notify_telegram(audit, limit=12) -> bool:
    """Tell the user once, and only when there is something to say.

    Returns True when a message was sent. A missing bot token is not an
    error: the report on disk is the deliverable, the message is a courtesy.
    """
    counts = audit.counts()
    if not counts[RED] and not counts[AMBER]:
        return False
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat:
        return False
    try:
        import requests
    except ImportError:
        return False
    lines = ["\U0001f50d Report audit",
             "red=%d amber=%d" % (counts[RED], counts[AMBER]), ""]
    flagged = audit.by_severity(RED) + audit.by_severity(AMBER)
    for f in flagged[:limit]:
        lines.append("- [%s] %s - %s | expected %s vs reported %s" % (
            f.family, f.subject, f.check, _fmt(f.expected), _fmt(f.actual)))
    rest = len(flagged) - limit
    if rest > 0:
        lines.append("... and %d more" % rest)
    text = "\n".join(lines)[:4000]
    try:
        r = requests.post(
            "https://api.telegram.org/bot%s/sendMessage" % token,
            json={"chat_id": chat, "text": text,
                  "disable_web_page_preview": True},
            timeout=20,
        )
        return r.status_code == 200
    except Exception:
        return False
