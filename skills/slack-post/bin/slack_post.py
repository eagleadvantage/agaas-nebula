#!/usr/bin/env python3
"""
slack_post.py -- governed Slack POST for fleet agents (incl. Paperclip personas).

Companion to slack-read (which is read-only). This is the WRITE path, and it is
deliberately routed through the existing n8n webhook `asa-tool-post-to-slack`
(NOT a raw bot-token chat.postMessage) so every agent post is auditable and
consistent with the PR-announcement doctrine. There is one sanctioned pipe;
this tool is how a persona reaches it.

Use it for: agent status updates, escalations, "done"/handoff notes, and any
place a workspace skill or workflow already calls for a Slack post. The PR
ANNOUNCEMENT hard gate still applies (announce PRs in #projects) -- this tool is
the mechanism personas use to satisfy it.

Endpoint resolution (first that is set):
  $N8N_BASE_URL, $N8N_INSTANCE_URL, else http://localhost:5678, then the public
  host https://<YOUR_N8N_HOST> as a fallback if the first is unreachable.

Usage:
  slack_post.py --channel <name> --message "<text>"
  echo "<text>" | slack_post.py --channel <name>          # message from stdin

Channels are passed by NAME (e.g. dispatch, projects, watcher); the webhook
resolves the name to an ID. Guardrails: refuses empty messages and refuses to
send anything that looks like a secret (token/key patterns).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

WEBHOOK_PATH = "/webhook/asa-tool-post-to-slack"
PUBLIC_FALLBACK = "https://<YOUR_N8N_HOST>"
TIMEOUT = 15
MAX_LEN = 8000

# Refuse to post anything that looks like a live credential (defense in depth --
# agent posts must never leak secrets into Slack).
SECRET_RE = re.compile(
    r"xox[baprs]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|"
    r"AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----")


def _bases() -> list[str]:
    ordered = []
    for var in ("N8N_BASE_URL", "N8N_INSTANCE_URL"):
        v = os.environ.get(var, "").strip().rstrip("/")
        if v and v not in ordered:
            ordered.append(v)
    for default in ("http://localhost:5678", PUBLIC_FALLBACK):
        if default not in ordered:
            ordered.append(default)
    return ordered


def post(channel: str, message: str) -> tuple[bool, str]:
    payload = json.dumps({"channel": channel, "message": message}).encode("utf-8")
    last_err = ""
    for base in _bases():
        url = base + WEBHOOK_PATH
        req = urllib.request.Request(url, data=payload,
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                body = resp.read().decode("utf-8", "replace")
                try:
                    data = json.loads(body)
                    if data.get("status") == "sent":
                        return True, f"sent to #{data.get('channel', channel)} via {base}"
                    return False, f"webhook returned: {body[:200]}"
                except json.JSONDecodeError:
                    # 200 with non-JSON body -> treat as success but note it
                    return True, f"posted via {base} (non-JSON ack: {body[:80]})"
        except urllib.error.HTTPError as e:
            last_err = f"HTTP {e.code} at {base}: {e.read().decode('utf-8','replace')[:150]}"
        except Exception as e:
            last_err = f"{type(e).__name__} at {base}: {e}"
    return False, last_err or "no n8n endpoint reachable"


def main() -> int:
    p = argparse.ArgumentParser(description="Governed Slack post via the asa-tool-post-to-slack webhook.")
    p.add_argument("--channel", required=True, help="channel NAME (e.g. dispatch, projects, watcher)")
    p.add_argument("--message", default=None, help="message text (omit to read from stdin)")
    args = p.parse_args()

    message = args.message if args.message is not None else sys.stdin.read()
    message = (message or "").strip()
    if not message:
        print("ERROR: empty message (nothing to post)", file=sys.stderr)
        return 2
    if len(message) > MAX_LEN:
        print(f"ERROR: message too long ({len(message)} > {MAX_LEN} chars)", file=sys.stderr)
        return 2
    if SECRET_RE.search(message):
        print("ERROR: refusing to post -- message appears to contain a secret/credential", file=sys.stderr)
        return 3

    ok, detail = post(args.channel.lstrip("#"), message)
    print(("OK: " if ok else "FAILED: ") + detail, file=sys.stderr if not ok else sys.stdout)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
