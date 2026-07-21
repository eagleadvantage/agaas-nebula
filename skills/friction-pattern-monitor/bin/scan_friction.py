#!/usr/bin/env python3
"""
scan_friction.py -- Scan workspace memory logs for friction patterns (timeouts,
hangs, stuck states, errors, retries) and produce a triage report grouped by
likely skill/context.

Part of the friction-pattern-monitor skill. Run weekly (or on-demand via the
WATCHER observation loop) to catch recurring timeout/hang clusters before
they silently accumulate across sessions.

Usage:
    python3 scan_friction.py \
        --memory-dir ~/.openclaw/workspace/memory \
        --registry ~/.openclaw/workspace/config/skillkit-registry.json \
        --days 7 \
        --out ~/.openclaw/workspace/reports/friction-report-<date>.md \
        --fail-threshold 0

Exit codes:
    0  report written successfully (threshold not exceeded, or no threshold set)
    1  total friction count exceeded --fail-threshold
    2  memory directory not found
"""
import argparse
import collections
import datetime
import json
import os
import re
import sys

PATTERNS = ["ERROR", "FAIL", "timeout", "blocked", "retry", "latency", "stuck", "hang"]
PATTERN_RE = re.compile(r"\b(" + "|".join(PATTERNS) + r")\b", re.IGNORECASE)
SKILL_TOKEN_RE = re.compile(r"\b([a-z][a-z0-9\-]{2,40})\b")


def load_registry_names(registry_path):
    names = set()
    if os.path.exists(registry_path):
        try:
            data = json.load(open(registry_path))
            skills = data.get("skills", [])
            for s in skills:
                if isinstance(s, dict) and s.get("name"):
                    names.add(s["name"])
                elif isinstance(s, str):
                    names.add(s)
        except Exception:
            pass
    return names


def scan(memory_dir, days, registry_names):
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)
    total_counts = collections.Counter()
    skill_counts = collections.Counter()
    line_samples = collections.defaultdict(list)

    for fname in sorted(os.listdir(memory_dir)):
        fpath = os.path.join(memory_dir, fname)
        if not os.path.isfile(fpath):
            continue
        try:
            mtime = datetime.datetime.fromtimestamp(os.path.getmtime(fpath))
        except OSError:
            continue
        if mtime < cutoff:
            continue
        try:
            with open(fpath, "r", errors="ignore") as f:
                for lineno, line in enumerate(f, 1):
                    matches = PATTERN_RE.findall(line)
                    if not matches:
                        continue
                    for m in matches:
                        total_counts[m.lower()] += 1
                    tokens = set(SKILL_TOKEN_RE.findall(line.lower()))
                    hit_skills = tokens & registry_names
                    for s in hit_skills:
                        skill_counts[s] += 1
                        if len(line_samples[s]) < 3:
                            line_samples[s].append(
                                "%s:%d: %s" % (fname, lineno, line.strip()[:200])
                            )
        except Exception:
            continue

    return total_counts, skill_counts, line_samples


def write_report(out_path, total_counts, skill_counts, line_samples, days):
    lines = []
    lines.append("# Friction Report (%d-day window)" % days)
    lines.append("Generated: %s" % datetime.datetime.now().isoformat())
    lines.append("")
    lines.append("## Pattern Totals")
    for pat, count in total_counts.most_common():
        lines.append("- %s: %d" % (pat, count))
    lines.append("")
    lines.append("## Top Skills by Friction Mentions")
    if not skill_counts:
        lines.append(
            "(no skill-tagged friction lines found -- consider tagging memory "
            "entries with skill names for better attribution)"
        )
    for skill, count in skill_counts.most_common(15):
        lines.append("### %s (%d mentions)" % (skill, count))
        for sample in line_samples.get(skill, []):
            lines.append("  - %s" % sample)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        f.write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--memory-dir", default="~/.openclaw/workspace/memory")
    ap.add_argument(
        "--registry",
        default="~/.openclaw/workspace/config/skillkit-registry.json",
    )
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--out", default=None)
    ap.add_argument(
        "--fail-threshold",
        type=int,
        default=0,
        help="If >0, exit non-zero when total friction count exceeds this (for CI gating).",
    )
    args = ap.parse_args()

    if not os.path.isdir(args.memory_dir):
        print("memory dir not found: %s" % args.memory_dir, file=sys.stderr)
        sys.exit(2)

    registry_names = load_registry_names(args.registry)
    total_counts, skill_counts, line_samples = scan(args.memory_dir, args.days, registry_names)

    out_path = args.out
    if out_path is None:
        today = datetime.date.today().isoformat()
        out_path = "~/.openclaw/workspace/reports/friction-report-%s.md" % today

    write_report(out_path, total_counts, skill_counts, line_samples, args.days)
    total = sum(total_counts.values())
    print("Friction report written to %s. Total friction mentions: %d" % (out_path, total))

    if args.fail_threshold and total > args.fail_threshold:
        print(
            "FAIL: friction total %d exceeds threshold %d" % (total, args.fail_threshold),
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
