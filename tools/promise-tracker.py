#!/usr/bin/env python3
"""
promise-tracker.py
Logs promises made by an agent and tracks delivery status.
Integrates with session-writer to surface undelivered promises on next boot.

Usage:
    # Log a new promise
    python3 promise-tracker.py log \
        --agent companion --channel D0B2A3782L9 \
        --promise "Deploy homework pet app to Vercel" \
        --eta "10 minutes"

    # Mark a promise as delivered
    python3 promise-tracker.py deliver \
        --agent companion --channel D0B2A3782L9 \
        --promise-id abc123

    # List all open promises for an agent+channel
    python3 promise-tracker.py list \
        --agent companion --channel D0B2A3782L9
"""
import argparse, json, sys, hashlib
from datetime import datetime, timezone
from pathlib import Path

STATE_DIR = Path(__file__).parent.parent / "session-state"
STATE_DIR.mkdir(parents=True, exist_ok=True)

def promise_file(agent, channel):
    return STATE_DIR / f"{agent}-{channel}-promises.json"

def load_promises(agent, channel):
    f = promise_file(agent, channel)
    if not f.exists():
        return []
    try:
        return json.loads(f.read_text())
    except Exception:
        return []

def save_promises(agent, channel, promises):
    promise_file(agent, channel).write_text(json.dumps(promises, indent=2))

def make_id(text):
    return hashlib.md5(text.encode()).hexdigest()[:8]

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd")

    log_p = sub.add_parser("log")
    log_p.add_argument("--agent", required=True)
    log_p.add_argument("--channel", required=True)
    log_p.add_argument("--promise", required=True)
    log_p.add_argument("--eta", default="")

    del_p = sub.add_parser("deliver")
    del_p.add_argument("--agent", required=True)
    del_p.add_argument("--channel", required=True)
    del_p.add_argument("--promise-id", required=True)

    list_p = sub.add_parser("list")
    list_p.add_argument("--agent", required=True)
    list_p.add_argument("--channel", required=True)
    list_p.add_argument("--open-only", action="store_true")

    args = p.parse_args()

    if args.cmd == "log":
        promises = load_promises(args.agent, args.channel)
        pid = make_id(args.promise + datetime.now().isoformat())
        entry = {
            "id": pid,
            "promise": args.promise,
            "eta": args.eta,
            "logged_at": datetime.now(timezone.utc).isoformat(),
            "delivered": False,
            "delivered_at": None,
        }
        promises.append(entry)
        save_promises(args.agent, args.channel, promises)
        print(json.dumps({"logged": True, "id": pid, "promise": args.promise}))

    elif args.cmd == "deliver":
        promises = load_promises(args.agent, args.channel)
        found = False
        for pr in promises:
            if pr["id"] == args.promise_id:
                pr["delivered"] = True
                pr["delivered_at"] = datetime.now(timezone.utc).isoformat()
                found = True
                break
        if found:
            save_promises(args.agent, args.channel, promises)
            print(json.dumps({"delivered": True, "id": args.promise_id}))
        else:
            print(json.dumps({"delivered": False, "error": "promise not found"}))
            sys.exit(1)

    elif args.cmd == "list":
        promises = load_promises(args.agent, args.channel)
        if args.open_only:
            promises = [p for p in promises if not p["delivered"]]
        print(json.dumps(promises, indent=2))

    else:
        p.print_help()
        sys.exit(1)

if __name__ == "__main__":
    main()
