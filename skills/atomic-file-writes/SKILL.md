---
name: atomic-file-writes
description: >-
  Write files atomically using tempfile + fsync + os.replace pattern. Use when
  writing JSON, state files, or ledgers where partial writes must be impossible.
  Prevents corruption from process crashes, power loss, or concurrent access.
version: 1.0.0
author: ASA
trigger-phrases:
  - "atomic file write"
  - "safe JSON writes"
  - "prevent corruption"
  - "tempfile pattern"
  - "fsync safety"
---

## What This Skill Owns Exclusively

[See metadata.owns for the authoritative list]


# Atomic File Writes

Canonical skill for safe file operations. All agents writing JSON, state files, or ledgers MUST use these patterns.

**Problem:** Standard file writes are NOT atomic. If a process crashes mid-write, you get a corrupted file. If two processes write concurrently, both may partially succeed, corrupting the result.

**Solution:** Write to a temporary file, fsync to disk, then atomically replace the target. Three atomic steps, zero corruption risk.

## Pattern: JSON Files

Use this for state files, ledgers, config caches, or any JSON that must survive process crashes:

```python
import json
import os
import tempfile
from pathlib import Path

def atomic_json_write(path: Path, data: dict) -> None:
    """Write JSON atomically: tempfile + fsync + replace."""
    # Create tempfile in the same directory (ensures same filesystem)
    tmpfd, tmppath = tempfile.mkstemp(dir=path.parent, prefix=".tmp.", suffix=".json")
    try:
        # Write + flush + fsync (ensure on-disk)
        with os.fdopen(tmpfd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        
        # Atomic replace (on POSIX systems, os.replace is atomic)
        os.replace(tmppath, path)
    except Exception:
        # Cleanup on error
        try:
            os.unlink(tmppath)
        except Exception:
            pass
        raise
```

**Why each step matters:**

1. **tempfile in same dir** -- Ensures temp and target are on the same filesystem (required for os.replace atomicity)
2. **json.dump to fd** -- Write via file descriptor
3. **f.flush()** -- Clear buffered writes from Python to OS
4. **os.fsync()** -- Force OS to write to disk (not just OS cache)
5. **os.replace()** -- Atomic rename (on POSIX, this is a single syscall)

## Pattern: Text Files

Same pattern, adapted for text:

```python
def atomic_text_write(path: Path, content: str) -> None:
    """Write text atomically."""
    tmpfd, tmppath = tempfile.mkstemp(dir=path.parent, prefix=".tmp.", suffix=".txt")
    try:
        with os.fdopen(tmpfd, "w", encoding="utf-8") as f:
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmppath, path)
    except Exception:
        try:
            os.unlink(tmppath)
        except Exception:
            pass
        raise
```

## Pattern: Lock-Protected Read-Modify-Write

When multiple processes might access the same file concurrently, use fcntl locks:

```python
import fcntl

def update_ledger(path: Path, update_fn) -> None:
    """Atomically read, modify, write with fcntl lock."""
    # Create lock file alongside target
    lock_path = Path(str(path) + ".lock")
    lock_fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o644)
    
    try:
        # Acquire exclusive lock (blocks if another process holds it)
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
        
        # Safe to read: we hold the lock
        with path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        # Modify in-place (caller's responsibility)
        update_fn(data)
        
        # Write atomically (while still holding lock)
        tmpfd, tmppath = tempfile.mkstemp(dir=path.parent, prefix=".tmp.", suffix=".json")
        try:
            with os.fdopen(tmpfd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmppath, path)
        except Exception:
            try:
                os.unlink(tmppath)
            except Exception:
                pass
            raise
    finally:
        # Release lock
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)
```

**Usage:**

```python
# Example: Add an entry to a ledger
def add_ledger_entry(ledger_path: Path, epic_id: str, entry: dict) -> None:
    def update(data):
        data.setdefault("entries", {})[epic_id] = entry
    
    update_ledger(ledger_path, update)
```

## Gotchas

**Gotcha #1: Tempfile in wrong directory**

Wrong: `tempfile.mkstemp()` defaults to `/tmp` (different filesystem)
```python
# WRONG: /tmp might be on different filesystem
tmpfd, tmppath = tempfile.mkstemp()  # Uses /tmp
```

Right: Always specify the target directory
```python
# RIGHT: Same filesystem as target
tmpfd, tmppath = tempfile.mkstemp(dir=path.parent)
```

**Gotcha #2: Missing fsync**

Without fsync, the write lives in OS cache but not on disk. A crash before the cache flushes loses the data:
```python
# WRONG: Only flush() → still in OS cache
f.write(content)
f.flush()  # Clears Python buffer, but not OS cache
os.replace(tmppath, path)  # Crash here = lost write

# RIGHT: fsync forces OS cache to disk
f.write(content)
f.flush()
os.fsync(f.fileno())  # Forces OS to disk
os.replace(tmppath, path)  # Now safe
```

**Gotcha #3: Not cleaning up tempfile on error**

If an exception occurs after tempfile creation but before replace, the temp file is orphaned:
```python
# WRONG: Temp files pile up
tmpfd, tmppath = tempfile.mkstemp(...)
with os.fdopen(tmpfd, "w") as f:
    f.write(...)
    f.flush()
# Exception here = tmppath abandoned

# RIGHT: Always cleanup
try:
    tmpfd, tmppath = tempfile.mkstemp(...)
    # ... write ...
    os.replace(tmppath, path)
except Exception:
    try:
        os.unlink(tmppath)  # Cleanup
    except Exception:
        pass
    raise
```

**Gotcha #4: Lock file not cleaned up after crash**

If a process dies while holding the lock, the lock file persists:
```python
# WRONG: Lock survives process crash
lock_path = Path(str(path) + ".lock")
lock_fd = os.open(str(lock_path), ...)
fcntl.flock(lock_fd, fcntl.LOCK_EX)
# Process crashes here = lock_fd never closed

# RIGHT: Use try/finally
lock_fd = os.open(str(lock_path), ...)
try:
    fcntl.flock(lock_fd, fcntl.LOCK_EX)
    # ... work ...
finally:
    fcntl.flock(lock_fd, fcntl.LOCK_UN)
    os.close(lock_fd)
```

## Implementation Reference

Real implementations in use:
- `skills/vibe-orchestrator/scripts/common.py` -- `_atomic_write_ledger()`, `update_ledger()`
- `agents/messenger/bin/common.py` -- `safe_json_write()`

## Validation

Before writing files in production:
1. Verify the file is in a writable directory
2. Verify the temp file will be on the same filesystem (usually true if in same directory)
3. Use try/except to cleanup temp files on error
4. Always fsync before replace
5. For concurrent access, use locks (fcntl.flock on POSIX, file locking on Windows)

## Known Gotchas

See references and operational notes for known limitations.

---

## See Also (Cross-References)

**Atomic file operations:**
- [[skills/json-safe-file-writing/SKILL.md]] -- file writing patterns
- [[AGENTS.md#N8N WORK DOCTRINE (Enhanced 2026-04-23)#State Write Verification (Bug #48)]] -- idempotent state writes
