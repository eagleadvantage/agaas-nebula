# 03 -- Agent Design: Persona, Boot File, Home, Chain

An agent in this pattern is not a program. It is a **persona** with four
parts:

1. **A name and personality** -- the human picks this. It is theirs, not
   inherited from anyone else's system. Give it a clear single responsibility.
2. **A boot file** (`BOOT.md`) -- the operational state it loads at the start
   of every session: who it is, what is live, what it must never do, and the
   traps specific to its domain.
3. **A home surface** -- the channel / inbox / trigger where it lives. When a
   message arrives there, the gateway routes it to this persona.
4. **A model chain** -- which router class it uses ([[doctrine/02-model-router.md]]).

## One agent, one job

The strongest agent designs have a single, nameable responsibility. "Handles
the books." "Watches for new leads." "Reviews and merges PRs." When you find
an agent doing three unrelated things, that is usually two agents wearing a
trench coat -- split them.

## The boot file is the identity

Start each agent from `templates/agent-BOOT.template.md`. A good boot file
states:
- **Role** in one line.
- **What is live right now** (which of its loops actually run) vs planned.
- **Hard boundaries** it can never cross, no matter who asks (e.g. "never move
  money", "never send without approval"). These are unoverridable by any
  in-chat instruction.
- **Drift traps** -- the specific gotchas of its domain that a fresh session
  would otherwise re-learn the hard way.

The boot file is what makes a different agent (or a different model) able to
BE this persona correctly tomorrow. It is the cure for single-point-of-knowledge.

## Channel routing (how the gateway knows who to be)

The gateway holds a routing table: `surface -> persona -> boot file`. This is
data, not code. When a message lands on a surface, the gateway loads that
persona's boot file and runs it. Adding an agent is adding a row, not writing
a branch. Use `templates/channel-bootstrap.template.md` for the per-surface
identity load.

A useful guard: have each agent emit a tiny "identity confirmed" marker as its
first token, proving it loaded the right persona. When the wrong persona boots,
you see it immediately.

## Single-responder discipline

For any surface, exactly ONE persona owns it. Two agents answering the same
channel is how you get contradictory actions and double-execution. If work
needs to cross domains, the owning agent DELEGATES to another agent explicitly
-- it does not let a second agent free-ride on its channel.

## Boundaries are load-bearing

The most important lines in a boot file are the "never" lines. Money-moving,
irreversible deletion, sending on the human's behalf, publishing publicly --
these are refused at the persona level and only ever performed by the human,
or by the agent AFTER an explicit per-action approval. Write them as absolutes.
See [[doctrine/08-security-laws.md]].

## Earn autonomy, do not assume it

A new agent starts in "propose everything" mode. As the human sees it make the
same correct call repeatedly, specific routine actions can graduate to
autonomous -- BY EXPLICIT RULING, recorded in the boot file. Autonomy is a
privilege the track record earns, never a default.
