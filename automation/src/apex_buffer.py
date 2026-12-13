"""Apex account buffer, and the reward shaped by it.

What "buffer" means here
------------------------
The Apex account runs on a daily loss limit: the daily settlement
writes automation/state/ops_dd_hold.json with the account's day P/L,
the limit, and a hold flag once the limit is breached. The room left
before that limit is the buffer:

    buffer = day_pnl - dd_limit_usd        (dd_limit is negative)

With the book's limit of -$100, a flat day leaves $100 of room and a
-$150 day has already breached it. The buffer is what the account can
still lose today, and it is the resource the reward has to protect:
a trader that keeps taking full-size trades into a thin buffer walks
the account into the hold, and the hold stops every entry until the
next session.

Three constraints are shaped into the reward
--------------------------------------------
buffer penalty
    A trade that risks more than the account can absorb is penalised in
    proportion to the shortfall. Taking a $100 trade into a $40 buffer
    costs more than taking it into a $400 buffer.

allocation action
    The action carries how many accounts the trade goes into. Spreading
    one trade over several accounts divides the risk per account, so
    more accounts can absorb it. The reward pays for allocations that
    leave every account's buffer intact and charges for the ones that
    do not. With a single account in the book the choice is binary
    (skip, or this account); the mechanism is already in place for the
    second account.

50% consistency penalty
    The best single day may not be more than half of the total profit,
    which is the standard prop-firm consistency rule. The penalty is
    charged when the day's P/L series, after the trade, breaks that
    rule: a trade that piles the book's profit onto one already-dominant
    day earns less than the same trade on a flat day.

All three penalties are expressed in R (1R = the $100 risk budget), so
they are directly comparable with the base reward, which is net R.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
    HKT = ZoneInfo("Asia/Hong_Kong")
except Exception:  # pragma: no cover
    HKT = timezone(timedelta(hours=8))


def _repo_root() -> Path:
    if "GITHUB_WORKSPACE" in os.environ:
        return Path(os.environ["GITHUB_WORKSPACE"])
    for parent in Path(__file__).resolve().parents:
        if (parent / "automation").is_dir():
            return parent
    return Path("/workspace/YW-concept-ki7409")


REPO = _repo_root()
SHADOW_DIR = REPO / "automation" / "rl_bandit_shadow" / "live"
ACCOUNTS_FILE = SHADOW_DIR / "apex_accounts.json"
DD_HOLD_FILE = REPO / "automation" / "state" / "ops_dd_hold.json"
SETTLEMENT_DIR = REPO / "automation" / "reports" / "daily_settlement"
LIVE_TRADES = REPO / "automation" / "reports" / "live_scan" / "trades.jsonl"

# How long a computed live P/L snapshot is reused inside one process.
_PNL_CACHE_TTL_SEC = 60
_pnl_cache = {"at": 0.0, "data": {}}


def hkt_today() -> str:
    return datetime.now(HKT).strftime("%Y-%m-%d")


def _read_json(path: Path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return None


def _write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, default=str))


# ---------------------------------------------------------------- accounts
def load_accounts() -> dict:
    data = _read_json(ACCOUNTS_FILE)
    if not isinstance(data, dict):
        data = {}
    data.setdefault("accounts", [])
    data.setdefault("settlement_pnl_by_day", {})
    data.setdefault("shadow_pnl_by_day", {})
    return data


def save_accounts(data: dict) -> None:
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    _write_json(ACCOUNTS_FILE, data)


def refresh_from_ops_dd_hold(accounts: dict) -> dict:
    """Merge the settlement's authoritative DD state into the accounts.

    The settlement is the only writer of the Apex daily loss state, so
    its numbers win. The shadow only adds what it learns during the
    day.
    """
    hold = _read_json(DD_HOLD_FILE)
    if not isinstance(hold, dict):
        return accounts
    acc_id = hold.get("account") or "PAAPEX…091"
    limit = hold.get("dd_limit_usd")
    day_pnl = hold.get("day_pnl")
    date = hold.get("date")
    found = None
    for a in accounts["accounts"]:
        if a.get("id") == acc_id:
            found = a
            break
    if found is None:
        found = {"id": acc_id}
        accounts["accounts"].append(found)
    if limit is not None:
        found["dd_limit_usd"] = float(limit)
    if day_pnl is not None:
        found["day_pnl"] = float(day_pnl)
    if date:
        found["date"] = date
    found["hold"] = bool(hold.get("dd_hold") or hold.get("no_new_entries"))
    found["source"] = "ops_dd_hold"
    found["reason"] = hold.get("reason")
    return accounts


# ------------------------------------------------------- day P/L series
def settlement_pnl_by_day() -> dict:
    """Realised book P/L per HKT day, from the daily settlement reports."""
    out = {}
    if not SETTLEMENT_DIR.exists():
        return out
    for path in sorted(SETTLEMENT_DIR.glob("*_settlement.json")):
        data = _read_json(path)
        if not isinstance(data, dict):
            continue
        day = data.get("date_hkt")
        if not day:
            continue
        # The account's day P/L wins over the allowlisted subset: the
        # consistency rule is about the whole book, not about the
        # allowlist. Only when the settlement has no day P/L does the
        # allowlist figure stand in.
        equity = data.get("equity") or {}
        pnl = equity.get("day_pnl")
        if pnl is None:
            pnl = data.get("day_pnl")
        if pnl is None:
            pnl = (data.get("fills") or {}).get("pnl_allowlisted_usd")
        if pnl is None:
            continue
        out[str(day)] = float(pnl)
    return out


def live_pnl_by_day() -> dict:
    """The live book's realised P/L per HKT day, recomputed canonically.

    Stored pnl_usd is a cache, not a source of truth: the audit layer
    established that it is only comparable after the sizing fix, so the
    dollars are recomputed from the R multiple and the contract
    multiplier.
    """
    import time
    now = time.time()
    if now - _pnl_cache["at"] < _PNL_CACHE_TTL_SEC:
        return _pnl_cache["data"]
    out = {}
    if LIVE_TRADES.exists():
        try:
            from contract_specs import trade_pnl_usd
        except Exception:
            trade_pnl_usd = None
        for line in LIVE_TRADES.read_text(errors="ignore").splitlines():
            line = line.strip()
            if not line or line[0] in "<=>":
                continue
            try:
                trade = json.loads(line)
            except Exception:
                continue
            ts = trade.get("exit_time") or trade.get("entry_time")
            if not ts:
                continue
            try:
                dt = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
            except Exception:
                continue
            day = dt.astimezone(HKT).strftime("%Y-%m-%d")
            if trade_pnl_usd is not None:
                try:
                    pnl = float(trade_pnl_usd(trade))
                except Exception:
                    pnl = float(trade.get("pnl_usd", 0.0) or 0.0)
            else:
                pnl = float(trade.get("pnl_usd", 0.0) or 0.0)
            out[day] = out.get(day, 0.0) + pnl
    _pnl_cache["at"] = now
    _pnl_cache["data"] = out
    return out


def day_pnl_series(accounts: dict, include_shadow: bool = False) -> dict:
    """The book's realised P/L per HKT day.

    One series, not a sum of two: the settlement's day P/L and the
    live book's realised P/L are two views of the same money, and
    adding them would double count every closed trade. A settled day's
    number comes from the settlement (it is the account's own figure);
    an unsettled day comes from the live book. The shadow's paper P/L
    is a subset of the live book, so it is never added here.
    """
    series = {day: float(pnl) for day, pnl in live_pnl_by_day().items()}
    for day, pnl in settlement_pnl_by_day().items():
        series[day] = float(pnl)
    if include_shadow:
        for day, pnl in (accounts.get("shadow_pnl_by_day") or {}).items():
            series.setdefault(day, 0.0)
    return series


def best_day_share(series: dict) -> float:
    """The best day's share of total profit (0 when there is no profit)."""
    if not series:
        return 0.0
    total = sum(float(v) for v in series.values())
    if total <= 0:
        return 0.0
    best = max(float(v) for v in series.values())
    return max(0.0, best / total)


# ------------------------------------------------------------- allocation
def account_states(accounts: dict, today: str | None = None) -> list:
    """Per-account buffer as of now.

    buffer_usd is the room left before the daily loss limit: positive
    means the account can still lose that much today. The account's own
    settlement P/L counts when it belongs to today; the live book's
    intraday P/L is added on top of it.
    """
    today = today or hkt_today()
    live_by_day = live_pnl_by_day()
    live_today = float(live_by_day.get(today, 0.0))
    out = []
    for acc in accounts.get("accounts") or []:
        base = float(acc.get("day_pnl", 0.0) or 0.0) if acc.get("date") == today else 0.0
        limit = float(acc.get("dd_limit_usd", -100.0) or -100.0)
        day_pnl = base + live_today
        raw = day_pnl - limit
        out.append({
            "id": acc.get("id", "?"),
            "dd_limit_usd": limit,
            "day_pnl": round(day_pnl, 2),
            "buffer_raw_usd": round(raw, 2),
            "buffer_usd": round(max(raw, 0.0), 2),
            "hold": bool(acc.get("hold")) and acc.get("date") == today,
            "date": acc.get("date"),
            "source": acc.get("source", "unknown"),
        })
    return out


def choose_allocation(states: list, risk_usd: float, max_accounts: int = 3) -> list:
    """Which accounts would carry this trade.

    The account with the most buffer takes it first: the point of the
    action is to protect the account with the least buffer. Accounts on
    a DD hold are not eligible at all.
    """
    usable = [a for a in states if not a.get("hold")]
    usable.sort(key=lambda a: (-float(a.get("buffer_usd", 0.0)), str(a.get("id"))))
    best = []
    for cand in range(1, min(int(max_accounts), len(usable)) + 1):
        per = float(risk_usd) / cand
        if all(float(a.get("buffer_usd", 0.0)) >= per for a in usable[:cand]):
            best = [a["id"] for a in usable[:cand]]
    if not best:
        # Even one account cannot absorb the trade: skip it.
        return []
    return best


def shape_reward(net_r: float, pnl_usd: float, risk_usd: float,
                 allocation: list, states: list, series_after: dict,
                 cfg: dict | None = None) -> dict:
    """The reward the learner sees: net R minus the Apex penalties.

    Returns the reward and the terms that produced it, so the report
    can show why a trade earned what it earned.
    """
    cfg = cfg or {}
    rcfg = cfg.get("reward") or {}
    w_buffer = float(rcfg.get("buffer_penalty_w", 0.35))
    w_consistency = float(rcfg.get("consistency_penalty_w", 0.25))
    w_alloc = float(rcfg.get("allocation_bonus_w", 0.10))
    cap = float(rcfg.get("consistency_cap", 0.5))
    risk_usd = float(risk_usd or 100.0)

    by_id = {a.get("id"): a for a in states}
    buffer_penalty = 0.0
    allocation_bonus = 0.0
    detail = []

    if allocation:
        per_risk = risk_usd / len(allocation)
        for acc_id in allocation:
            acc = by_id.get(acc_id) or {}
            before = float(acc.get("buffer_usd", 0.0))
            shortfall = max(0.0, per_risk - before)
            if shortfall > 0:
                buffer_penalty += shortfall / risk_usd
            detail.append({"account": acc_id, "buffer_before": round(before, 2),
                           "risk_assigned": round(per_risk, 2),
                           "buffer_after": round(before - per_risk, 2),
                           "shortfall": round(shortfall, 2)})
        # The allocation bonus pays for leaving every allocated account
        # with buffer left.
        min_before = min(float((by_id.get(a) or {}).get("buffer_usd", 0.0))
                         for a in allocation)
        min_after = min(float((by_id.get(a) or {}).get("buffer_usd", 0.0)) - per_risk
                        for a in allocation)
        if min_before > 0:
            allocation_bonus = w_alloc * max(0.0, min(min_after / min_before, 1.0))
        else:
            allocation_bonus = 0.0
    else:
        per_risk = 0.0

    share = best_day_share(series_after)
    consistency_penalty = w_consistency * max(0.0, share - cap)

    reward = (float(net_r) - w_buffer * buffer_penalty
              - consistency_penalty + allocation_bonus)
    return {
        "reward": round(reward, 6),
        "base_r": round(float(net_r), 6),
        "buffer_penalty": round(w_buffer * buffer_penalty, 6),
        "consistency_penalty": round(consistency_penalty, 6),
        "allocation_bonus": round(allocation_bonus, 6),
        "best_day_share": round(share, 4),
        "n_accounts": len(allocation),
        "allocation_detail": detail,
    }


def record_shadow_pnl(accounts: dict, day: str, pnl_usd: float) -> None:
    by_day = accounts.setdefault("shadow_pnl_by_day", {})
    by_day[day] = round(float(by_day.get(day, 0.0)) + float(pnl_usd), 4)
