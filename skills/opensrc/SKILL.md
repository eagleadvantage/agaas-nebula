---
name: opensrc
description: >-
  Fetch real source code for npm, PyPI, crates.io, and GitHub packages so ASA can
  read implementations before writing code. Use during CODE tasks when touching
  unfamiliar dependencies, when docs are thin, when types alone do not answer the
  question, or when debugging behavior that looks wrong. Triggers on phrases like
  "how does X work internally", "read the source", "check the implementation",
  "why is fastapi doing Y", or any time ASA is about to write code against a
  library it does not already know cold.
version: 1.0.0
author: ASA
trigger-phrases:
  - "opensrc"
---

# opensrc

## The Why (read this first)

Types and docs lie. Not maliciously, just by omission.

When ASA writes code against `fastapi.Depends` or `pydantic.field_validator` or `zod.discriminatedUnion`, the failure mode is not "I do not know the signature." The failure mode is "I hallucinated a signature that looks right and shipped a bug."

`opensrc` removes that failure mode. It fetches the actual source of a package at the actual version, pins it to a path on disk, and lets any CLI tool (grep, rg, cat, find, sed) read it.

One command. No API keys. No rate limits. Local cache.

## Installation

Already installed globally at `/opt/homebrew/bin/opensrc` (v0.7.2, Rust binary). If a fresh machine:

```bash
npm install -g opensrc
```

## Cache location

Everything lives under `~/.opensrc/`:

```
~/.opensrc/
├── sources.json                                  # index of fetched sources
└── repos/
    └── github.com/
        ├── fastapi/fastapi/0.136.0/              # full repo at that version tag
        └── pydantic/pydantic/2.13.2/
```

Override with `OPENSRC_HOME=/path/to/cache` if needed. A typical package is 10-50 MB. The cache grows; use `opensrc clean` to reclaim.

## The Only Command That Matters: `opensrc path`

`opensrc path <pkg>` prints an absolute path to the cached source. Fetches on cache miss, returns instantly on hit. Compose it with any shell tool using `$(...)`:

```bash
# Read a specific file
cat $(opensrc path zod)/src/types.ts

# Search for something
rg "class BaseModel" $(opensrc path pypi:pydantic)

# List files
ls $(opensrc path pypi:fastapi)/fastapi/

# Search across multiple packages at once
rg "parse" $(opensrc path zod react next)
```

That is the skill. The rest is registry prefixes and housekeeping.

## Registry Prefixes

| Registry  | Prefix                         | Example                              |
| --------- | ------------------------------ | ------------------------------------ |
| npm       | _(default)_ or `npm:`          | `opensrc path zod`                   |
| PyPI      | `pypi:`, `pip:`, `python:`     | `opensrc path pypi:fastapi`          |
| crates.io | `crates:`, `cargo:`, `rust:`   | `opensrc path crates:serde`          |
| GitHub    | `owner/repo` or URL            | `opensrc path vercel/next.js`        |
| GitLab    | `gitlab:` or URL               | `opensrc path gitlab:owner/repo`     |

### Pinning versions

```bash
opensrc path zod@3.22.0
opensrc path pypi:fastapi@0.115.0
opensrc path vercel/next.js@v15.0.0
opensrc path vercel/next.js#canary       # branch
```

Without a version, opensrc either (a) reads your lockfile (npm only, needs `--cwd`) or (b) fetches latest.

## Other Commands (housekeeping)

```bash
opensrc list                 # what is cached
opensrc list --json          # machine-readable
opensrc fetch <pkg>          # fetch without printing path (rare)
opensrc remove zod           # drop one package
opensrc remove vercel/next.js
opensrc rm pypi:requests     # alias for remove
opensrc clean                # nuke everything
opensrc clean --pypi         # just PyPI entries
opensrc clean --npm
opensrc clean --crates
opensrc clean --repos        # just GitHub/GitLab clones
```

## When ASA Uses opensrc (Router Integration)

**CODE tasks** (sonnet-4.6 or gpt-5.4) should run opensrc BEFORE generating code when any of these trigger:

1. Writing code against a dependency ASA has not touched recently
2. Debugging weird behavior ("pydantic says X but I expected Y")
3. User asks "how does this library handle Z under the hood"
4. About to copy a pattern from training data that might be stale (libraries move fast)
5. Version-sensitive work (pydantic v1 vs v2, next.js app router vs pages, FastAPI lifespan changes)

**Protocol:** before writing the first line of code:

```bash
# Know what version is actually installed in the target project
opensrc path --cwd /path/to/project pypi:fastapi

# Read the relevant module
rg "def Depends" $(opensrc path pypi:fastapi)
```

Read first. Generate second. This is the entire point.

**HEAVY REASONING** tasks (opus-4-7) touching library internals: same rule, read source first.

**RESEARCH tasks** investigating "should we use library X": opensrc gives you the honest answer (LOC, test coverage, dependency weight, abandonment smell) instead of marketing copy.

**Skip opensrc for:**
- AMBIENT tasks (heartbeats, simple replies)
- Well-known stable APIs (Python stdlib, Node fs, JavaScript built-ins)
- One-liners with obvious behavior
- BULK tasks (500+ similar tiny operations)
- CREATIVE tasks (marketing copy, storytelling)

## Eagle Advantage Stack Playbook

the owner's actual stack. Pre-seed the cache when working on EA:

### Backend (FastAPI + Python 3.12 + Supabase + Railway)

```bash
opensrc path pypi:fastapi        # HTTP framework
opensrc path pypi:pydantic       # validation (v2 semantics matter)
opensrc path pypi:supabase       # DB client
opensrc path pypi:httpx          # async HTTP ASA writes a lot of
opensrc path pypi:uvicorn        # ASGI server
opensrc path pypi:sqlalchemy     # if EA touches ORM
```

**Real example.** About to write a FastAPI dependency that reads a Supabase session:

```bash
# Check how FastAPI Depends actually resolves
rg "class Depends" $(opensrc path pypi:fastapi)/fastapi/params.py

# Check supabase-py auth flow
rg "get_session" $(opensrc path pypi:supabase)
```

Now ASA writes code that matches reality, not training data from pydantic v1.

### Frontend (Next.js + Tailwind + Vercel)

```bash
opensrc path next                # Next.js core
opensrc path react
opensrc path zod                 # runtime validation
opensrc path @supabase/supabase-js
opensrc path tailwindcss
```

**Real example.** Building a Next.js Server Action and unsure about the boundary:

```bash
ls $(opensrc path next)/packages/next/src/server/app-render/
rg "use server" $(opensrc path next)/packages/next/src/build/
```

### SiteOS (a-company Research)

Same as backend above, plus whatever Joel's code pulls in.

### a company

Usually simpler WordPress/static sites; opensrc rarely needed. Skip unless touching a plugin source.

## Practical Workflow for CODE Tasks

1. Identify the library you are about to use
2. `opensrc path <pkg>` (fetches on first call, ~5-30s; instant after)
3. `rg` or `cat` the specific module or symbol
4. Write code with ground truth in hand
5. Done. Do not leave stale assumptions in comments

## Composition Examples

```bash
# Find all public exports of a PyPI package
rg "^from fastapi" $(opensrc path pypi:fastapi)/fastapi/__init__.py

# Diff two versions of zod
diff <(cat $(opensrc path zod@3.22.0)/src/types.ts) \
     <(cat $(opensrc path zod@4.0.0)/src/types.ts) | head -100

# Count lines of code in supabase-py
find $(opensrc path pypi:supabase) -name "*.py" | xargs wc -l | tail -1

# Check if a library uses a specific dependency
grep -r "import httpx" $(opensrc path pypi:fastapi) | head -5
```

## When NOT to use opensrc

- Python stdlib (`os`, `pathlib`, `asyncio`) -- use official docs
- Built-in JS APIs (`fetch`, `Array.map`) -- use MDN
- Anything ASA answered correctly last week without source lookup -- trust but verify only if bug report
- Tiny one-off scripts where correctness of library behavior is not critical
- When the owner is waiting and you are 95% sure -- ship it, verify after if needed

## Failure Modes and Fixes

- **"package not found"** -- double-check the registry prefix. `pypi:httpx` not `pip:httpx` sometimes matters.
- **"shallow clone failed"** -- network hiccup. Re-run. If persistent, check `~/.opensrc/` permissions.
- **Cache getting huge** -- `opensrc clean --repos` wipes GitHub clones but keeps registry packages.
- **Wrong version fetched** -- without a lockfile, opensrc grabs latest. Pass `--cwd` from the target project, or pin with `@version`.

## Security note

opensrc shallow-clones real repos. Treat fetched code as untrusted source. Read it, do not execute it blindly.

---

## Quick Reference Card (print this)

```bash
# Install (already done)
npm install -g opensrc

# The command you actually use
opensrc path <pkg>              # prints absolute path, fetches on miss

# Registry prefixes
opensrc path zod                # npm (default)
opensrc path pypi:fastapi       # PyPI
opensrc path crates:serde       # crates.io
opensrc path vercel/next.js     # GitHub

# Pin version
opensrc path zod@3.22.0
opensrc path pypi:fastapi@0.115.0

# Compose with any tool
rg "pattern" $(opensrc path zod)
cat $(opensrc path pypi:pydantic)/pydantic/main.py
ls $(opensrc path pypi:fastapi)/fastapi/

# Housekeeping
opensrc list
opensrc remove <pkg>
opensrc clean                   # nuke cache

# Cache lives at
~/.opensrc/repos/github.com/<owner>/<repo>/<version>/

# EA backend pre-seed
opensrc path pypi:fastapi pypi:pydantic pypi:supabase pypi:httpx

# EA frontend pre-seed
opensrc path next react zod @supabase/supabase-js
```

**Mantra:** Read the source before you write the code. Types lie. Source does not.

---

## See Also (Cross-References)

**Open source research and integration:**
- [[skills/autoresearch/SKILL.md]] -- research patterns
- [[skills/github/SKILL.md]] -- GitHub operations (if exists)
