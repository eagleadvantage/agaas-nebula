#!/usr/bin/env python3
"""
friction_scan.py - Scan workspace memory logs for recurring friction patterns
(timeouts, hangs, stuck states, errors) and produce a dated trend report.

Part of the `diagnose` skill. Run manually or via cron to catch friction
spikes before they accumulate into the kind of unactionable noise seen in
WATCHER observation reports (e.g. 558 'timeout' mentions with no drill-down).

Usage:
    python3 friction_scan.py [--memory-dir PATH] [--out-dir PATH] [--days N] [--threshold N]
"""
import argparse
import os
import re
import sys
from datetime import datetime, timedelta
from collections import defaultdict

FRICTION_PATTERNS = [
    "ERROR", "FAIL", "timeout", "blocked", "retry", "latency", "stuck", "hang",
]


def scan_file(path):
    counts = defaultdict(int)
    try:
        with open(path, "r", errors="ignore") as f:
            text = f.read()
    except OSError:
        return counts
    for pattern in FRICTION_PATTERNS:
        counts[pattern] = len(re.findall(pattern, text, re.IGNORECASE))
    return counts


def collect_recent_files(memory_dir, days):
    cutoff = datetime.now() - timedelta(days=days)
    files = []
    if not os.path.isdir(memory_dir):
        return files
    for root, _, names in os.walk(memory_dir):
        for name in names:
            if not name.endswith(".md"):
                continue
            full = os.path.join(root, name)
            try:
                mtime = datetime.fromtimestamp(os.path.getmtime(full))
            except OSError:
                continue
            if mtime >= cutoff:
                files.append((full, mtime))
    return sorted(files, key=lambda x: x[1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--memory-dir", default=os.path.expanduser(
        "~/.openclaw/workspace/memory"))
    parser.add_argument("--out-dir", default=os.path.expanduser(
        "~/.openclaw/workspace/reports"))
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--threshold", type=int, default=50,
                         help="Per-file mention count that triggers a flag")
    args = parser.parse_args()

    files = collect_recent_files(args.memory_dir, args.days)
    if not files:
        print(f"No memory files modified in the last {args.days} days under {args.memory_dir}")
        return 0

    totals = defaultdict(int)
    flagged = []

    for path, mtime in files:
        counts = scan_file(path)
        for k, v in counts.items():
            totals[k] += v
        if any(v >= args.threshold for v in counts.values()):
            flagged.append((path, counts))

    os.makedirs(args.out_dir, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")
    report_path = os.path.join(args.out_dir, f"friction-report-{today}.md")

    lines = [
        f"# Friction Report - {today}",
        "",
        f"Scanned {len(files)} memory files modified in the last {args.days} days.",
        "",
        "## Totals",
        "",
        "| Pattern | Count |",
        "|---|---|",
    ]
    for pattern in FRICTION_PATTERNS:
        lines.append(f"| {pattern} | {totals[pattern]} |")

    lines += ["", "## Flagged files (>= threshold in at least one pattern)", ""]
    if flagged:
        for path, counts in flagged:
            top = sorted(counts.items(), key=lambda x: -x[1])
            top_str = ", ".join(f"{k}={v}" for k, v in top if v > 0)
            lines.append(f"- `{path}`: {top_str}")
    else:
        lines.append("None.")

    lines += ["", "## Next Steps", "",
              "Review flagged files for root-cause patterns (e.g. repeated tool "
              "timeouts pointing to a specific integration). File a targeted "
              "fix proposal for the top offender rather than treating friction "
              "counts as generic noise."]

    with open(report_path, "w") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Wrote report: {report_path}")
    print(f"Flagged files: {len(flagged)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
