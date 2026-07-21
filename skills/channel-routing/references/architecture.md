# The Three-Layer Architecture

Channel routing is governed by three layers:

### 1. The Source of Truth (`config/routing.json`)
All channel routing data lives in `config/routing.json`. This is a structured JSON file validated by a schema.
- **NEVER hand-edit `BOOTSTRAP.md` routing rows.** `BOOTSTRAP.md` is a generated view.
- Use the `tools/routing_edit.py` CLI for all routing changes.
- Run `tools/validate_bootstrap.py` before committing any routing change.

### 2. The Boot Sequence (`CHANNEL_BOOTSTRAP.md`)
When `routing.json` maps a channel to a specific agent, it points to a `CHANNEL_BOOTSTRAP.md` file. This file is the authoritative startup contract for that channel.
- It MUST enforce the **Lazy Loading Doctrine**: Load ONLY `SOUL.md` and `USER.md` at boot.
- It MUST include a "Skills to Pull On-Demand" table using the **Two-Layer Architecture (Option C)**.

### 3. The Canary Line
The first response in any routed channel MUST begin with the canary line:
`[identity:AGENT|channel:ID|boot:OK]`
This proves the routing check ran and the correct identity was adopted.
