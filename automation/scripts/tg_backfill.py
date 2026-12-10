#!/usr/bin/env python3
"""Backfill historical Telegram signals into a chat — one digest per day.

The live pipeline posts one Telegram message per fired signal, and every
one of those went to a single chat. When the destination changes, the new
chat starts with no history. This replays the archive from signals.jsonl
as one daily digest per day — a readable migration instead of ~5,000
individual pings.

Only rows that were really delivered are replayed: gate_blocked is absent
and tg_code == 200.

Run it from a CI job: the bot token lives in the TELEGRAM_BOT_TOKEN
secret, not in the sandbox (the sandbox copy of the old bot token was
leaked and now returns 401).

Env: TG_TOKEN (required), TG_CHAT (invite link | @username | numeric id;
falls back to TELEGRAM_CHAT_ID), TG_FROM, TG_TO, TG_LIMIT_DAYS, TG_DRY_RUN.
"""
from __future__ import annotations

import html
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SIGNALS = REPO / "automation" / "reports" / "live_scan" / "signals.jsonl"
API = "https://api.telegram.org"

GRADE_EMOJI = {"A": "🟢", "B": "🟡", "C": "🔴"}
MAX_TEXT = 3800          # stay clear of the 4096 limit
THROTTLE_SEC = 3.5      # ~17 msg/min, under Telegram's per-chat limit


def tg(method: str, token: str, **params):
    # JSON body, not form-encoded. An invite link contains a '+' and a '/',
    # and form encoding made Telegram read the target as "Not Found" even
    # though the link was perfectly valid.
    data = json.dumps(params).encode()
    req = urllib.request.Request(
        f"{API}/bot{token}/{method}", data=data,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        try:
            return json.load(exc)
        except Exception:
            return {"ok": False, "description": f"HTTP {exc.code}"}
    except Exception as exc:
        return {"ok": False, "description": f"{type(exc).__name__}: {exc}"}


def resolve_chat(token: str, chat: str):
    """chat may be an invite link, @username or a numeric id.

    An invite link makes the bot join the chat first; the numeric id that
    comes back is what later sends use.
    """
    if not chat.startswith("http"):
        return chat, chat
    res = tg("joinChat", token=token, chat_id=chat)
    if res.get("ok"):
        c = res["result"]
        label = c.get("title") or c.get("username") or c.get("type")
        return str(c["id"]), f"{label} (id {c['id']}, type {c.get('type')})"
    return None, f"joinChat failed: {res.get('description')}"


def send(token: str, chat_id: str, text: str, retries: int = 6):
    params = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": "true",
    }
    for _ in range(retries):
        res = tg("sendMessage", token=token, **params)
        if res.get("ok"):
            return True, res["result"].get("message_id")
        desc = str(res.get("description", ""))
        if "Too Many Requests" in desc or "retry after" in desc.lower():
            wait = 15
            try:
                wait = int(res.get("parameters", {}).get("retry_after", 15))
            except Exception:
                pass
            print(f"    rate limited, sleeping {wait}s", flush=True)
            time.sleep(wait + 3)
            continue
        print(f"    sendMessage failed: {desc}", flush=True)
        time.sleep(4)
    return False, None


def load_signals():
    rows = []
    if not SIGNALS.exists():
        return rows
    with SIGNALS.open() as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get("gate_blocked"):
                continue
            if r.get("tg_code") != 200:
                continue
            rows.append(r)
    return rows


def digest_lines(day: str, rows):
    out = [f"<b>📅 {day} — {len(rows)} signals</b> <i>(歷史補發)</i>"]
    for r in rows:
        grade = str(r.get("grade") or "?").upper()
        emoji = GRADE_EMOJI.get(grade, "⚪")
        hhmm = str(r.get("ts") or "")[11:16]
        parts = [
            f"{emoji} <b>{html.escape(grade)}</b>",
            html.escape(str(r.get("strategy") or "?")),
            html.escape(str(r.get("ticker") or "?")),
            html.escape(str(r.get("direction") or "?")),
        ]
        conf = r.get("confidence")
        if conf is not None:
            parts.append(f"conf {conf}")
        if hhmm:
            parts.append(hhmm)
        line = " · ".join(p for p in parts if p)
        reason = " ".join(str(r.get("reason") or "").split())[:40]
        if reason:
            line += f" — {html.escape(reason)}"
        out.append(line)
    return out


def build(day: str, rows):
    """Return a list of message bodies for one day (split on length)."""
    lines = digest_lines(day, rows)
    chunks = [[]]
    size = 0
    for ln in lines:
        if size + len(ln) > MAX_TEXT and chunks[-1]:
            chunks.append([])
            size = 0
        chunks[-1].append(ln)
        size += len(ln) + 1
    return ["\n".join(c) for c in chunks]


def main() -> int:
    token = os.environ.get("TG_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        print("FATAL: TG_TOKEN / TELEGRAM_BOT_TOKEN missing", file=sys.stderr)
        return 1
    raw_chat = (os.environ.get("TG_CHAT") or os.environ.get("TELEGRAM_CHAT_ID") or "").strip()
    if not raw_chat:
        print("FATAL: no target chat (TG_CHAT / TELEGRAM_CHAT_ID)", file=sys.stderr)
        return 1
    if str(os.environ.get("TG_PROBE") or "").lower() in ("1", "true", "yes"):
        me = tg("getMe", token=token)
        print("getMe:", json.dumps(me)[:300], flush=True)
        wh = tg("getWebhookInfo", token=token)
        print("getWebhookInfo:", json.dumps(wh)[:400], flush=True)
        up = tg("getUpdates", token=token, offset="-50", limit="50", timeout="0")
        print("getUpdates ok:", up.get("ok"), "count:", len(up.get("result", [])), flush=True)
        for u in up.get("result", []):
            ch = u.get("chat") or (u.get("my_chat_member") or {}).get("chat") or {}
            print("  update", u.get("update_id"), "type", u.get("type"),
                  "chat", ch.get("id"), ch.get("type"), ch.get("title"), flush=True)
        print("RAW:", json.dumps(up.get("result", []), ensure_ascii=False)[:3000], flush=True)
        return 0
    d_from = (os.environ.get("TG_FROM") or "").strip()
    d_to = (os.environ.get("TG_TO") or "").strip()
    try:
        limit = int(os.environ.get("TG_LIMIT_DAYS") or 0)
    except ValueError:
        limit = 0
    dry = str(os.environ.get("TG_DRY_RUN") or "").lower() in ("1", "true", "yes")

    chat_id, label = resolve_chat(token, raw_chat)
    if chat_id is None:
        print(f"FATAL: {label}", file=sys.stderr)
        return 1
    print(f"target chat: {label} (id {chat_id})", flush=True)

    rows = load_signals()
    days = OrderedDict()
    for r in rows:
        day = str(r.get("ts") or "")[:10]
        if not day:
            continue
        if d_from and day < d_from:
            continue
        if d_to and day > d_to:
            continue
        days.setdefault(day, []).append(r)
    day_list = list(days.keys())
    if limit and len(day_list) > limit:
        day_list = day_list[:limit]
    first = day_list[0] if day_list else '-'
    last = day_list[-1] if day_list else '-'
    print(f"signals: {len(rows)} total | days to send: {len(day_list)} (from {first} to {last})", flush=True)

    if dry:
        for day in day_list:
            for body in build(day, days[day]):
                print("-----")
                print(body)
        print("dry run: nothing sent")
        return 0

    sent = failed = 0
    for i, day in enumerate(day_list, 1):
        for body in build(day, days[day]):
            ok, mid = send(token, chat_id, body)
            if ok:
                sent += 1
                print(f"[{i}/{len(day_list)}] {day} sent (message_id {mid})", flush=True)
            else:
                failed += 1
                print(f"[{i}/{len(day_list)}] {day} FAILED", flush=True)
            time.sleep(THROTTLE_SEC)
    print(f"done: sent={sent} failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())