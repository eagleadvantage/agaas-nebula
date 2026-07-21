# 06 -- Loop Engineering: The Self-Healing System

Phase C. This is where the human stops being an operator and becomes a
director. A loop is any automation that runs without a human kicking it: a
scheduled job, a watcher, a daemon, a webhook handler. Loop engineering is the
craft of making loops that watch and repair themselves.

## The registry (nothing runs unmonitored)

Maintain ONE file that lists every scheduled job, daemon, and webhook: what it
is, how it is triggered, where it logs. **A job that is not in the registry is
a job nobody is watching.** Registering a new loop is part of shipping it, not
an afterthought.

## The health monitor

A single checker reads the registry and verifies each loop two ways:
- **Did it exit cleanly** on its last run?
- **Is its log fresh** relative to its schedule? (A daily job whose log is
  three days stale is dead, even if it "exited 0" last week.)

It posts only UNHEALTHY loops to a monitoring surface. **Silence means healthy,
not unmonitored** -- which is only true because the registry guarantees
coverage.

## The remediation ladder (self-heal, then escalate ONCE)

When the monitor finds a sick loop, triage it in three tiers:
1. **Suppress** -- known-benign noise (a job that is meant to be idle right now).
2. **Self-heal** -- reload it, kickstart it, clear the transient. Most launchd /
   cron failures are a reload away.
3. **Escalate ONCE, with a cooldown** -- if it cannot self-heal, tell a human
   exactly what is wrong and the exact command to fix it, then go quiet until
   fixed. Do not re-alarm every cycle; that trains the human to ignore alarms.

## Drifts: the catalog of false alarms

Half of "it's broken" is actually "I misunderstood the configuration." A
**drift** is a thing that looked broken but was working as designed. Keep a
catalog of them. Before you spend an hour debugging, check the drift catalog --
the same false conclusion should never cost an hour twice. Examples of the
genre: "hundreds of dirty files in the working tree" (that is expected churn,
not bypassed governance), "the rate limit means the integration is down" (no,
it is a daily cap, wait for the window). Writing the drift down is how the
system gets wiser instead of the human getting more tired.

## Circuit breakers (the brake on every loop)

Every loop that acts on the world needs a way to stop itself:
- **Rate limits and daily caps** -- honor them; a 429 is a signal to back off,
  not a crash to retry in a hot spin.
- **Idempotency** -- an action that runs twice must not double-execute. Use a
  lock so two runs never overlap; persist "already did this" state so a retry
  is a no-op.
- **A kill condition** -- if a loop is doing the same failing thing N times,
  it stops and escalates instead of running forever. A runaway loop with no
  brake is the single most expensive failure mode in an agentic system --
  it burns money or spams until someone notices.

## Delivery is not the same as a 200

A subtle killer: an action returns HTTP 200 but the real work behind it failed.
Verify the actual success signal, not the transport code. "The webhook returned
200" is not "the message was delivered." Check the body, check the downstream
state. A whole class of silent losses hides in the gap between "request
accepted" and "work done."

## The graduation test for Phase C

You are in a self-healing system when: a loop breaks at 2am, the monitor
catches it, self-heal fixes it, and you read about it over coffee -- or, if it
could not self-heal, you get ONE clear message with the exact fix, not a
firehose. If a broken loop still means you scramble, you are not in Phase C
yet.
