# tools/

Runnable helpers. The reasoning tools are the ones you will use most; each
supports `--help`.

| Tool | What it does |
|---|---|
| `first-principles/fp_check.py` | Build and check a first-principles derivation ledger (universe, premises tagged by evidence class, stepwise derivation). |
| `socratic-elenchus.py` | Interrogate a claim's hidden premises. `--claim "<claim>" --domain <code\|process\|argument>` |
| `fallacy-scan.py` | Scan an argument for logical fallacies. `--input <file>` |
| `cognitive-bias-check.py` | Audit a decision for cognitive biases. `--decision "<decision>"` |

These need only Python 3. They call no external services and hold no
credentials. Wire them into your agents via the Big-Decision Protocol
(see [[doctrine/05-reasoning-stack.md]]).

Add your own tools here as your system grows. Keep them small and single-
purpose; a tool that prints only the answer keeps your agent's context clean
(see [[doctrine/07-context-economy.md]]).
