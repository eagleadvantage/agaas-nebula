# Peekaboo Advanced Patterns (v2.1.0)

This document outlines the advanced patterns for using the Peekaboo Python tool suite.

## The Core Loop: Focus -> See -> Click -> Verify

```bash
# 1. Ensure the app is frontmost
python3 tools/peekaboo-focus.py --app Safari --launch-if-missing

# 2. Capture the screen and get the snapshot ID
python3 tools/peekaboo-see.py --app Safari --json > /tmp/snap.json
SNAP_ID=$(cat /tmp/snap.json | jq -r .snapshot_id)

# 3. Click an element and verify the state changed
python3 tools/peekaboo-click.py --on B1 --snapshot $SNAP_ID --verify

# 4. Clean up
rm /tmp/snap.json /tmp/peekaboo-*.png
```

## Pattern 1: Resolving Ambiguous Elements

When an element has no text (like an icon) or the text is ambiguous (multiple "Submit" buttons), use the LLM resolver.

```bash
# 1. Ask the LLM to find the element
python3 tools/peekaboo-resolve.py --query "the blue submit button in the top right corner" --app Safari --json > /tmp/resolve.json

# 2. Extract the ID and Snapshot
TARGET_ID=$(cat /tmp/resolve.json | jq -r .best_match.id)
SNAP_ID=$(cat /tmp/resolve.json | jq -r .snapshot_id)

# 3. Click it
python3 tools/peekaboo-click.py --on $TARGET_ID --snapshot $SNAP_ID --verify
```

## Pattern 2: Coordinate Fallback

If an ID-based click fails (e.g., the element is obscured or the ID is stale), `peekaboo-click.py` will automatically fall back to the element's coordinates from the snapshot.

```bash
# This will try to click B1. If that fails, it looks up B1's coordinates
# in the snapshot data and clicks those coordinates instead.
python3 tools/peekaboo-click.py --on B1 --snapshot $SNAP_ID
```

## Pattern 3: Form Fill (Visual-First)

```bash
# 1. Focus the app
python3 tools/peekaboo-focus.py --app Safari

# 2. Click the first text field
python3 tools/peekaboo-click.py --on T1

# 3. Type the value (using the raw peekaboo binary for typing)
peekaboo type "john.doe@example.com"

# 4. Press Tab to move to the next field
peekaboo press tab

# 5. Type the password
peekaboo type "hunter2"

# 6. Click Submit
python3 tools/peekaboo-click.py --text "Submit" --verify
```

## Pattern 4: Handling Stale Snapshots

If the screen changes significantly, your snapshot ID becomes stale. `peekaboo-click.py` handles this gracefully: if the click fails, it will automatically re-capture the screen to get fresh IDs and try again.

```bash
# Even if SNAP_ID is old, this will retry and re-capture if needed
python3 tools/peekaboo-click.py --on B1 --snapshot $SNAP_ID --retries 3
```

---
Part of: [[skills/peekaboo/SKILL.md]]
