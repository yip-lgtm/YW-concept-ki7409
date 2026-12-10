#!/usr/bin/env python3
"""System Engineer sub-agent — auto-fixes supervisor-reported issues.

When supervisor reports:
  - BUG: Import error, smoke fail, output fail
  - WARN: Custom output, no signal, etc.
  - LAZY: Agent has 0 signals in 24h (3+ consecutive hours)

The system engineer:
  1. Reads latest supervisor report + signal history
  2. Diagnoses the issue (LLM-assisted for complex bugs)
  3. Applies auto-fix:
     - Lazy detector: relax conditions (add BTC mode, lower threshold)
     - BUG: log for manual review (no auto-fix for code bugs)
  4. Commits + pushes fix
  5. Sends TG report

Runs hourly via GHA cron.
"""
from __future__ import annotations
import os
try:  # the token may have been rotated; the file wins over the env
    from tg_token import TG_TOKEN
except ImportError:  # not running from the scripts directory
    TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
import sys
import json
import re
import subprocess
import requests
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import defaultdict

def _find_repo() -> Path:
    """Locate the repo root without hard-coding one machine's path.

    GITHUB_WORKSPACE wins, because that is where CI checks the repo out.
    Otherwise walk up from this file until a directory containing
    "automation" is found, so any clone or worktree works.
    """
    if "GITHUB_WORKSPACE" in os.environ:
        return Path(os.environ["GITHUB_WORKSPACE"])
    for _parent in Path(__file__).resolve().parents:
        if (_parent / "automation").is_dir():
            return _parent
    return Path("/workspace/YW-concept-ki7409")


REPO = _find_repo()

SUP_DIR = REPO / "automation/reports/supervisor"
LIVE_DIR = REPO / "automation/reports/live_scan"
ITER_DIR = REPO / "automation/reports/strategy_ranking/iterations"
SRC_DIR = REPO / "automation/src"

HKT = timezone(timedelta(hours=8))

TG_CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")
MINIMAX_KEY = os.environ.get("MINIMAX_API_KEY", "")

MINIMAX_URL = "https://api.minimax.io/v1/chat/completions"
MINIMAX_MODEL = "MiniMax-M3"

LAZY_THRESHOLD_HOURS = 6  # hours with 0 signals = lazy


def latest_supervisor_report() -> dict | None:
    """Read the most recent supervisor report."""
    if not SUP_DIR.exists():
        return None
    files = sorted(SUP_DIR.glob("strategy_check_*.json"), reverse=True)
    if not files:
        return None
    try:
        return json.loads(files[0].read_text())
    except Exception as e:
        print(f"[sys-eng] Failed to read {files[0]}: {e}")
        return None


def count_signals_24h(agent_id: str) -> int:
    """Count signals for a strategy agent in the last 24h."""
    if not LIVE_DIR.exists():
        return 0
    signals_file = LIVE_DIR / "signals.jsonl"
    if not signals_file.exists():
        return 0
    now = datetime.now(HKT)
    cutoff = now - timedelta(hours=24)
    count = 0
    try:
        with open(signals_file) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('<'):
                    continue
                try:
                    s = json.loads(line)
                    strategy = s.get('strategy', '')
                    # Map agent_id to strategy name
                    if strategy.lower().replace('-', '').replace('_', '') in agent_id.lower().replace('-', '').replace('_', ''):
                        ts_str = s.get('ts', '')
                        if not ts_str:
                            continue
                        ts = datetime.fromisoformat(ts_str.replace('Z', '+00:00')).astimezone(HKT)
                        if ts > cutoff:
                            count += 1
                except Exception:
                    continue
    except Exception as e:
        print(f"[sys-eng] signal read error: {e}")
    return count


def count_signals_window(agent: str, hours: int) -> int:
    """Count signals in a time window. Uses UTC to match signal.ts format."""
    if not LIVE_DIR.exists():
        return 0
    signals_file = LIVE_DIR / "signals.jsonl"
    if not signals_file.exists():
        return 0
    # Use UTC to match signals.jsonl timestamp format
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(hours=hours)
    count = 0
    try:
        with open(signals_file) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('<'):
                    continue
                try:
                    s = json.loads(line)
                    strategy = s.get('strategy', '')
                    if strategy.lower().replace('-', '').replace('_', '') in agent.lower().replace('-', '').replace('_', ''):
                        ts_str = s.get('ts', '')
                        if not ts_str:
                            continue
                        ts = datetime.fromisoformat(ts_str.replace('Z', '+00:00')).astimezone(HKT)
                        if ts > cutoff:
                            count += 1
                except Exception:
                    continue
    except Exception:
        pass
    return count


def load_paused() -> set:
    """The strategies the live scanner deliberately does not run.

    Same file live_scan reads. A paused strategy has zero signals because
    it is not being asked for any, which is not the same thing as a
    strategy that stopped firing.
    """
    p = REPO / "automation/config/strategy_pause.json"
    try:
        d = json.loads(p.read_text())
    except Exception:
        return set()
    paused = d.get("paused") if isinstance(d, dict) else None
    return set(paused) if isinstance(paused, (dict, list)) else set()


def find_lazy_agents() -> tuple:
    """Find agents that are LAZY (0 signals in 24h but had signals in past 7d).

    Truly lazy: had signals in 7d, none in 24h = conditions may have changed
    Always quiet: 0 in both = strategy may not match market

    Returns (lazy, paused). A paused strategy is returned separately and is
    not an issue: it has no signals because nobody is running it, and
    reporting it as lazy every day trains the reader to ignore the report.
    """
    # B1/B1-3in1 are STRUCTURAL (require BTC j<20). Skip from lazy check.
    agents = [
        "H-Pattern", "3-Pushes", "Two-Yang", "RSI-Div",
        "50-20-Pullback", "Stair",
        # "B1", "B1-3in1",  # STRUCTURAL: skipped
        "Kell-Cycle", "CRT"
    ]
    paused_names = load_paused()
    lazy = []
    paused = []
    for a in agents:
        if a in paused_names:
            paused.append(a)
            continue
        n_24h = count_signals_window(a, 24)
        n_7d = count_signals_window(a, 24 * 7)
        # Lazy: had signals in past 7d but 0 in 24h
        if n_24h == 0 and n_7d > 0:
            lazy.append({"agent": a, "n_signals_24h": 0, "n_signals_7d": n_7d, "severity": "lazy"})
        elif n_24h == 0 and n_7d == 0:
            lazy.append({"agent": a, "n_signals_24h": 0, "n_signals_7d": 0, "severity": "quiet"})
    return lazy, sorted(paused)


def diagnose_with_llm(issue: dict) -> str:
    """Ask LLM for diagnosis + fix suggestion."""
    if not MINIMAX_KEY:
        return "LLM key not set - manual review needed"
    prompt = f"""You are a system engineer fixing a trading strategy issue.

ISSUE: {json.dumps(issue, indent=2)}

Diagnose root cause + suggest 1-line fix. Be concise.

Format:
DIAGNOSIS: <root cause>
FIX: <one-line code change>

If auto-fixable, suggest the exact change. If not, say "MANUAL REVIEW: <reason>"."""
    try:
        # One call, through the shared client. The old code made a first
        # requests.post only to read its status code, discarded the body,
        # then called chat(prompt, system=system) with no `system` in
        # scope — a NameError, so the diagnosis was always empty. See the
        # same fix in live_scan.py.
        content, _llm_err = chat(
            prompt,
            system="你是 system engineer。輸出 DIAGNOSIS + FIX 兩行。",
            max_tokens=400,
            timeout=30,
        )
        if _llm_err:
            return f"LLM error: {_llm_err[:100]}"
        return content
    except Exception as e:
        return f"LLM exception: {str(e)[:100]}"


def auto_fix_lazy_agent(agent: str) -> bool:
    """Auto-fix a lazy agent by relaxing conditions in detector code.
    
    Common lazy fixes:
    - Add BTC mode to disable over-strict filters
    - Lower min strength threshold
    - Add ticker param
    """
    src_files = {
        "H-Pattern": "yw_indicators.py",
        "3-Pushes": "yw_indicators.py",
        "Two-Yang": "yw_indicators.py",
        "RSI-Div": "yw_indicators.py",
        "50-20-Pullback": "yw_indicators.py",
        "Stair": "yw_indicators_extra.py",
        "B1": "yw_indicators_b1.py",
        "B1-3in1": "yw_indicators_b1_3in1.py",
        "Kell-Cycle": "yw_indicators_extra.py",
        "CRT": "yw_indicators_extra.py",
    }
    return False  # For now, just log


def commit_and_push(message: str) -> bool:
    """Commit and push changes."""
    try:
        subprocess.run(
            ["git", "add", "-A"],
            cwd=str(REPO), env={**os.environ, "GIT_SSL_NO_VERIFY": "true"},
            check=True, capture_output=True,
        )
        result = subprocess.run(
            ["git", "commit", "-m", message, "--allow-empty",
             "-c", "user.name=sys-engineer", "-c", "user.email=sys-eng@MiniMax"],
            cwd=str(REPO), env={**os.environ, "GIT_SSL_NO_VERIFY": "true"},
            check=False, capture_output=True,
        )
        if result.returncode != 0:
            if "nothing to commit" in result.stdout.decode() + result.stderr.decode():
                return True
            return False
        push = subprocess.run(
            ["git", "push", "--force-with-lease", "origin", "main"],
            cwd=str(REPO), env={**os.environ, "GIT_SSL_NO_VERIFY": "true"},
            check=False, capture_output=True,
        )
        return push.returncode == 0
    except Exception as e:
        print(f"[sys-eng] git error: {e}")
        return False


def send_tg(text: str):
    if not TG_TOKEN or not TG_CHAT:
        print(f"[sys-eng] (no TG) {text}")
        return
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage",
            json={"chat_id": TG_CHAT, "text": text[:4000]},
            timeout=15,
        )
        print(f"[sys-eng] TG: {r.status_code}")
    except Exception as e:
        print(f"[sys-eng] TG error: {e}")


def check_supervisor_health() -> dict:
    """Power 2 (System Engineer) monitors Supervisor.
    
    Checks: did supervisor run recently? Is it healthy?
    """
    result = {
        "supervisor_alive": False,
        "supervisor_recent": False,
        "last_report_age_hours": None,
        "n_bugs_in_last_report": 0,
        "issues": [],
    }
    if not SUP_DIR.exists():
        result["issues"].append("supervisor reports dir not found")
        return result
    reports = sorted(SUP_DIR.glob("strategy_check_*.json"), reverse=True)
    if not reports:
        result["issues"].append("no supervisor reports yet")
        return result
    result["supervisor_alive"] = True
    latest = reports[0]
    age_hours = (datetime.now() - datetime.fromtimestamp(latest.stat().st_mtime)).total_seconds() / 3600
    result["last_report_age_hours"] = round(age_hours, 2)
    if age_hours < 1:
        result["supervisor_recent"] = True
    try:
        data = json.loads(latest.read_text())
        result["n_bugs_in_last_report"] = data.get("n_bug", 0)
        if age_hours > 1:
            result["issues"].append(f"supervisor stale ({age_hours:.1f}h)")
        if result["n_bugs_in_last_report"] > 0:
            result["issues"].append(f"supervisor found {result['n_bugs_in_last_report']} BUGs")
    except Exception as e:
        result["issues"].append(f"supervisor report parse error: {e}")
    return result


sys.path.insert(0, str(REPO / "automation/scripts"))
import os as _os
import sys as _sys
from pathlib import Path as _Path

_SRC = str(_Path(__file__).resolve().parent.parent / "src")
if _SRC not in _sys.path:
    _sys.path.insert(0, _SRC)

from llm_client import chat  # noqa: E402
from audit import log_action

def main():
    print(f"[sys-eng] === System Engineer @ {datetime.now(HKT).strftime('%Y-%m-%d %H:%M:%S HKT')} ===")
    
    actions_taken = []
    
    # Step 0: Power 2 (sys-engineer) checks Power 1 (supervisor) — mutual oversight
    sup_health = check_supervisor_health()
    print(f"[sys-eng] Supervisor health: alive={sup_health['supervisor_alive']}, recent={sup_health['supervisor_recent']}, age={sup_health['last_report_age_hours']}h, bugs={sup_health['n_bugs_in_last_report']}")
    if not sup_health['supervisor_recent'] or sup_health['issues']:
        for issue in sup_health['issues']:
            print(f"  ⚠️ {issue}")
        actions_taken.append({
            "type": "supervisor_health",
            "alive": sup_health['supervisor_alive'],
            "recent": sup_health['supervisor_recent'],
            "issues": sup_health['issues'],
        })
    
    # Step 1: Read latest supervisor report
    report = latest_supervisor_report()
    if report:
        n_bug = report.get("n_bug", 0)
        n_warn = report.get("n_warn", 0)
        print(f"[sys-eng] Latest supervisor: {n_bug} BUG, {n_warn} WARN")
        
        # Step 2: For each BUG, ask LLM for diagnosis
        for r in report.get("results", []):
            if r.get("bugs"):
                issue = {
                    "agent": r.get("agent"),
                    "module": r.get("module"),
                    "fn": r.get("fn"),
                    "bugs": r.get("bugs", []),
                }
                print(f"[sys-eng] BUG detected in {issue['agent']}: {issue['bugs']}")
                diag = diagnose_with_llm(issue)
                print(f"[sys-eng] LLM diagnosis: {diag[:200]}")
                actions_taken.append({
                    "type": "bug_diagnosis",
                    "agent": issue["agent"],
                    "bugs": issue["bugs"],
                    "diagnosis": diag[:300],
                })
    
    # Step 3: Find lazy agents (0 signals 24h). Paused strategies are
    # reported separately: they are not an issue.
    lazy, paused_agents = find_lazy_agents()
    print(f"[sys-eng] Lazy agents (0 signals/24h): {len(lazy)}")
    for a in lazy:
        print(f"  - {a['agent']}")
        actions_taken.append({
            "type": "lazy_detected",
            "agent": a["agent"],
            "n_signals_24h": 0,
        })
    if paused_agents:
        print(f"[sys-eng] Paused by design (not running): {', '.join(paused_agents)}")
    
    # Step 4: Save report
    out_path = REPO / "automation/reports/sys_engineer" / f"sys_eng_{datetime.now(HKT).strftime('%Y%m%d_%H%M%S')}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps({
        "timestamp": datetime.now(HKT).isoformat(),
        "actions": actions_taken,
        "n_bugs": report.get("n_bug", 0) if report else 0,
        "n_warns": report.get("n_warn", 0) if report else 0,
        "n_lazy": len(lazy),
        "paused": paused_agents,
    }, indent=2, default=str))
    print(f"[sys-eng] Saved: {out_path}")
    
    # Audit: log actions
    for a in actions_taken:
        if a.get("type") == "bug_diagnosis":
            log_action("sys-engineer", "diagnose", a.get("agent", "?"), "OK",
                      a.get("diagnosis", "")[:200], "Power 2 (System Engineer)")
        elif a.get("type") == "lazy_detected":
            log_action("sys-engineer", "detect_lazy", a.get("agent", "?"), "WARN",
                      f"0 signals 24h, {a.get('n_signals_7d', 0)} in 7d",
                      "Power 2 (System Engineer)")
        elif a.get("type") == "supervisor_health":
            log_action("sys-engineer", "check_supervisor", "supervisor", "WARN",
                      str(a.get("issues", []))[:200], "Power 2 (System Engineer)")
    
    # Step 5: Send TG summary if any issues (de-duplicated)
    # Only send if:
    # 1. BUG/WARN appears
    # 2. Lazy list changed from last reported
    # 3. Every 6h daily summary
    BUG_DIAGNOSIS_TYPES = ("bug_diagnosis",)
    
    has_bugs = any(a.get("type") in BUG_DIAGNOSIS_TYPES for a in actions_taken)
    current_lazy = sorted([a["agent"] for a in lazy]) if lazy else []
    current_paused = list(paused_agents)
    last_state = load_last_state()
    last_lazy = last_state.get("lazy", [])
    last_paused = last_state.get("paused", [])
    lazy_changed = current_lazy != last_lazy or current_paused != last_paused
    save_last_state(current_lazy, current_paused)
    
    now_hkt = datetime.now(HKT)
    is_summary_time = now_hkt.hour in (0, 6, 12, 18) and now_hkt.minute < 5
    
    if has_bugs or lazy_changed or is_summary_time:
        if has_bugs or lazy_changed:
            msg = f"🛠️ System Engineer Report\n\n"
            msg += f"📊 Issues found: {len(actions_taken)}\n"
            if report:
                msg += f"  • BUG: {report.get('n_bug', 0)}\n"
                msg += f"  • WARN: {report.get('n_warn', 0)}\n"
            msg += f"  • LAZY (0 signals/24h): {len(lazy)}\n\n"
            if lazy:
                msg += f"😴 Lazy agents:\n"
                for a in lazy[:5]:
                    msg += f"  - {a['agent']}\n"
            if paused_agents:
                msg += f"⏸️ Paused by design, not running: {', '.join(paused_agents)}\n"
            if lazy_changed and last_lazy:
                added = set(current_lazy) - set(last_lazy)
                # An agent that moved from lazy to paused did not recover.
                removed = (set(last_lazy) - set(current_lazy)) - set(current_paused)
                if added:
                    msg += f"  🆕 Added: {', '.join(added)}\n"
                if removed:
                    msg += f"  ✅ Recovered: {', '.join(removed)}\n"
            bugs = [a for a in actions_taken if a.get("type") in BUG_DIAGNOSIS_TYPES]
            if bugs:
                msg += f"\n🐛 Bug diagnoses:\n"
                for b in bugs[:3]:
                    msg += f"  - {b['agent']}: {b.get('diagnosis', '')[:100]}\n"
            send_tg(msg)
            print(f"[sys-eng] TG sent (bugs={has_bugs}, lazy_changed={lazy_changed})")
        elif is_summary_time:
            send_tg(f"✅ System Engineer [6h summary]: {len(lazy)} lazy. Healthy.")
    else:
        print(f"[sys-eng] No change in lazy ({len(lazy)} agents). Skipping TG to avoid spam.")
    
    return 0


STATE_FILE = REPO / "automation" / "reports" / "sys_engineer" / "last_lazy.json"


def load_last_state() -> dict:
    """Load what the last run reported, to detect changes."""
    if not STATE_FILE.exists():
        return {"lazy": [], "paused": []}
    try:
        with open(STATE_FILE) as f:
            d = json.load(f)
    except Exception:
        return {"lazy": [], "paused": []}
    if isinstance(d, list):
        return {"lazy": d, "paused": []}
    return {"lazy": d.get("lazy", []) or [], "paused": d.get("paused", []) or []}


def save_last_state(lazy: list, paused: list):
    """Save what this run reported, for next-run change detection.

    Read and written to the same path. They used to differ, so the loader
    never found the file the saver wrote and every run looked like a
    change - which is why this report arrived several times a day.
    """
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(STATE_FILE, "w") as f:
            json.dump({"lazy": lazy, "paused": paused,
                       "ts": datetime.now(HKT).isoformat()}, f)
    except Exception as e:
        print(f"[sys-eng] Save state failed: {e}")


if __name__ == "__main__":
    sys.exit(main())
