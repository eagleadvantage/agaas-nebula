# 00 -- Philosophy: Vibe to Order to Loops

The whole method in one arc. Everything else in `doctrine/` serves this.

## The problem this solves

Most people who "build with AI" get stuck at the vibe stage: a clever
one-off that works once in a chat and never again. The gap between *a cool
demo* and *a system that runs your life or business while you sleep* is not
more model intelligence. It is **governance and loops** -- the boring
scaffolding that turns a hunch into infrastructure.

This repo is that scaffolding, distilled.

## The three phases

### 1. Vibe -> AgaaS
Start with the smallest real thing. One agent, one job, one trigger, one place
it reports. Resist the urge to design the cathedral. You are proving the idea
breathes, not building the empire. The failure mode here is over-engineering
before you have a single working loop.

### 2. Let there be order
Once something runs, chaos is the enemy of scale. Impose structure:
- **A pipeline for every durable change** so nothing is edited live by hand.
- **A written identity for every agent** so behavior is inspectable, not
  emergent.
- **A registry for every running thing** so nothing operates unmonitored.
- **Reasoning discipline** so decisions are checkable, not vibes.
The failure mode here is letting the system grow faster than its governance --
you wake up with twenty half-documented automations and no idea which is
lying to you.

### 3. Loop engineering
The final form: the system watches itself, heals what it can, and escalates
what it cannot -- once, clearly, to a human. Your job shifts from *operator*
to *director*. You approve and steer; you do not firefight. The failure mode
here is the runaway: a loop with no circuit breaker that burns money or spams
until someone notices. Every loop gets a brake.

## The values underneath

- **Simplicity first.** The smallest change that solves the actual problem.
  Fifty lines beat two hundred. No knobs nobody asked for.
- **Truth over polish.** A failing test reported honestly is worth more than a
  confident lie. Label hypotheses as hypotheses.
- **No single point of knowledge.** Every settled decision is written down so
  any agent -- or any human -- can pick it up cold. You are building an
  institution, not a dependency on one clever assistant.
- **The human is sovereign.** The system proposes; the human disposes on
  anything that matters. Autonomy is earned surface by surface, never assumed.
- **Grounded in tooling, not just prose.** A skill or a rule that lives only
  as words is a suggestion an agent can drift from. Wherever a principle CAN
  be enforced by a script, a gate, or a check, it MUST be -- the prose then
  points at the enforcer instead of standing alone. "Compute don't dump" has
  a digest tool; "reason before deciding" has the reasoning ledger; "never
  ship a leaked secret" has a secret scanner; a skill's post-ship rules have
  a validator. Prose that cannot yet be tool-backed is a candidate for a tool,
  not a resting state. This is the difference between doctrine that holds and
  doctrine that erodes.

## How to know which phase you are in

Ask: *does the thing run at all yet?* No -> Phase 1. *Does it run but only
because I babysit its plumbing?* -> Phase 2. *Does it run, and tell me when it
is sick, and fix its own small problems?* -> Phase 3. State the phase out loud
so you and the human share the same map.
