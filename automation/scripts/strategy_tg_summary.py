"""Send the daily strategy ranking summary to Telegram.

The workflow runs this with `working-directory: automation`, so the old
relative path `automation/reports/strategy_ranking` resolved to
`automation/automation/reports/strategy_ranking` and never matched a file.
The result was a silent `No ranking file` and no ranking on Telegram -
every day, for weeks. The path is now resolved from the repo root, the same
way the sibling scripts do it.

If today's ranking has not been produced yet, the newest available one is
sent and the message says which day it actually covers, so a stale report is
never passed off as today's.
"""
import os
import sys
try:  # the token may have been rotated; the file wins over the env
    from tg_token import get_token as _tg_token
except ImportError:  # not running from the scripts directory
    def _tg_token():
        return os.environ.get("TELEGRAM_BOT_TOKEN", "")
import requests
from pathlib import Path
from datetime import datetime, timezone, timedelta

REPO = Path(__file__).resolve().parents[2]
HKT = timezone(timedelta(hours=8))
today = datetime.now(HKT).strftime("%Y-%m-%d")

ranking_dir = REPO / "automation" / "reports" / "strategy_ranking"
all_md = sorted(ranking_dir.glob("ranking_*.md"))
exact = [p for p in all_md if p.stem == "ranking_" + today]
if exact:
    ranking_file = exact[0]
elif all_md:
    ranking_file = all_md[-1]
else:
    ranking_file = None
if ranking_file is None:
    print("No ranking file")
    sys.exit(0)

ranking_date = ranking_file.stem.replace("ranking_", "")
ranking_text = ranking_file.read_text()

lines = ranking_text.split("\n")
table_rows = [l for l in lines
              if l.startswith("|") and "Strategy" not in l and "---" not in l]


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


top = []
for row in table_rows[:3]:
    cells = _cells(row)
    if cells:
        top.append(" · ".join(c for c in cells[:4] if c))
top3 = "\n".join(top) if top else "(no ranked strategies)"

msg = (
    "🏆 Daily Strategy Ranking — " + ranking_date + "\n\n"
    + "Top 3 (best PF):\n" + top3 + "\n\n"
    + "Full report: github.com/yip-lgtm/YW-concept-ki7409/tree/main/"
    + "automation/reports/strategy_ranking"
)
if ranking_date != today:
    msg = msg.replace("— " + ranking_date,
                      "— " + ranking_date + " (latest available, not " + today + ")")

token = _tg_token()
chat = os.environ.get("TELEGRAM_CHAT_ID", "")
if not token or not chat:
    print("FATAL: TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID missing")
    sys.exit(1)

r = requests.post(
    "https://api.telegram.org/bot" + token + "/sendMessage",
    json={"chat_id": chat, "text": msg, "disable_web_page_preview": True},
    timeout=15,
)
print("TG: HTTP %s" % r.status_code)
try:
    body = r.json()
    if not body.get("ok"):
        print("TG: not ok — %s" % body.get("description"))
        sys.exit(1)
except Exception:
    pass
