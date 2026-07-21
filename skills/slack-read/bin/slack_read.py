#!/usr/bin/env python3
"""
slack_read.py -- a self-contained, READ-ONLY Slack client for fleet agents.

Any agent (OpenClaw or Paperclip persona) can shell out to this to pull the
context it needs from Slack: list channels, read a channel's recent history,
read a thread, or search. It is deliberately read-only -- there is NO post/send
path here, so an agent can gather context without any risk of writing.

Token resolution (so it works no matter how the agent's shell was started):
  1. $SLACK_BOT_TOKEN in the environment, else
  2. SLACK_BOT_TOKEN= line in ~/.openclaw/workspace/.env
The token is never printed.

Usage:
  slack_read.py list [--match TEXT]
  slack_read.py history --channel <name|ID> [--hours N] [--limit N]
  slack_read.py thread  --channel <name|ID> --ts <message_ts>
  slack_read.py search  --query "<text>" [--count N]

Channel may be a name (with or without '#') or a raw ID (C...). Names are
resolved against the channels the bot is a member of. Output is plain text
(human/agent readable); pass --json for machine-readable output.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

API = "https://slack.com/api/"
TIMEOUT = 15
WORKSPACE_ENV = os.path.expanduser("~/.openclaw/workspace/.env")


def _token() -> str:
    tok = os.environ.get("SLACK_BOT_TOKEN", "").strip()
    if tok:
        return tok
    try:
        with open(WORKSPACE_ENV) as fh:
            for line in fh:
                if line.startswith("SLACK_BOT_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    except OSError:
        pass
    return ""


def _get(method: str, tok: str, **params) -> dict:
    url = API + method + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _clean(text: str) -> str:
    text = re.sub(r"<@[A-Z0-9]+>", "@user", text or "")
    text = re.sub(r"<#[A-Z0-9]+\|([^>]+)>", r"#\1", text)
    text = re.sub(r"<(https?://[^|>]+)(\|[^>]+)?>", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def _all_channels(tok: str) -> list[dict]:
    out, cursor = [], ""
    for _ in range(8):
        r = _get("conversations.list", tok, types="public_channel,private_channel",
                 limit=200, cursor=cursor, exclude_archived="true")
        if not r.get("ok"):
            raise RuntimeError(r.get("error", "conversations.list failed"))
        out.extend(r.get("channels", []))
        cursor = r.get("response_metadata", {}).get("next_cursor", "")
        if not cursor:
            break
    return out


def _resolve(tok: str, channel: str) -> str:
    channel = channel.strip().lstrip("#")
    if re.fullmatch(r"[CGD][A-Z0-9]{6,}", channel):
        return channel  # already an ID
    for c in _all_channels(tok):
        if c.get("name") == channel:
            return c["id"]
    raise RuntimeError(f"channel '{channel}' not found (is the bot a member?)")


def _age(ts: float, now: float) -> str:
    h = (now - ts) / 3600.0
    return f"{h:.0f}h" if h < 48 else f"{h/24:.0f}d"


def cmd_list(tok, args):
    chans = _all_channels(tok)
    if args.match:
        chans = [c for c in chans if args.match.lower() in c.get("name", "").lower()]
    chans.sort(key=lambda c: c.get("name", ""))
    if args.json:
        print(json.dumps([{"name": c["name"], "id": c["id"]} for c in chans], indent=2))
        return 0
    print(f"{len(chans)} channel(s) the bot can read:")
    for c in chans:
        print(f"  #{c['name']:<28} {c['id']}")
    return 0


def cmd_history(tok, args):
    cid = _resolve(tok, args.channel)
    now = time.time()
    r = _get("conversations.history", tok, channel=cid, limit=args.limit,
             oldest=f"{now - args.hours * 3600:.0f}")
    if not r.get("ok"):
        raise RuntimeError(r.get("error", "history failed"))
    msgs = list(reversed(r.get("messages", [])))
    if args.json:
        print(json.dumps(msgs, indent=2))
        return 0
    print(f"#{args.channel} -- {len(msgs)} message(s), last {args.hours}h:")
    for m in msgs:
        ts = float(m.get("ts", now))
        thr = f" [thread: {m['reply_count']} replies, ts={m['ts']}]" if m.get("reply_count") else ""
        print(f"  [{_age(ts, now)} ago]{thr} {_clean(m.get('text', ''))[:400]}")
    return 0


def cmd_thread(tok, args):
    cid = _resolve(tok, args.channel)
    r = _get("conversations.replies", tok, channel=cid, ts=args.ts, limit=100)
    if not r.get("ok"):
        raise RuntimeError(r.get("error", "replies failed"))
    msgs = r.get("messages", [])
    if args.json:
        print(json.dumps(msgs, indent=2))
        return 0
    print(f"thread {args.ts} in #{args.channel} -- {len(msgs)} message(s):")
    for i, m in enumerate(msgs):
        tag = "  (parent) " if i == 0 else "  -> "
        print(f"{tag}{_clean(m.get('text', ''))[:400]}")
    return 0


def cmd_search(tok, args):
    # search.messages needs a user token on some workspaces; fall back cleanly.
    r = _get("search.messages", tok, query=args.query, count=args.count)
    if not r.get("ok"):
        raise RuntimeError(r.get("error", "search failed") +
                           " (search may require a user token; try history on a specific channel)")
    matches = r.get("messages", {}).get("matches", [])
    if args.json:
        print(json.dumps(matches, indent=2))
        return 0
    print(f"'{args.query}' -- {len(matches)} match(es):")
    for m in matches:
        ch = m.get("channel", {}).get("name", "?")
        print(f"  #{ch}: {_clean(m.get('text', ''))[:300]}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description="Read-only Slack client for fleet agents.")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    sub = p.add_subparsers(dest="cmd", required=True)
    pl = sub.add_parser("list"); pl.add_argument("--match", default="")
    ph = sub.add_parser("history")
    ph.add_argument("--channel", required=True); ph.add_argument("--hours", type=int, default=48)
    ph.add_argument("--limit", type=int, default=100)
    pt = sub.add_parser("thread")
    pt.add_argument("--channel", required=True); pt.add_argument("--ts", required=True)
    ps = sub.add_parser("search")
    ps.add_argument("--query", required=True); ps.add_argument("--count", type=int, default=20)
    args = p.parse_args()

    tok = _token()
    if not tok:
        print("ERROR: no SLACK_BOT_TOKEN in env or workspace .env", file=sys.stderr)
        return 2
    try:
        return {"list": cmd_list, "history": cmd_history,
                "thread": cmd_thread, "search": cmd_search}[args.cmd](tok, args)
    except Exception as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
