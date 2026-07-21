---
name: tool-schema-design
description: >-
  Write tool schemas (name, description, parameters) that an LLM can actually use
  correctly. Use when
version: 1.0.0
author: ASA
trigger-phrases:
  - "design schemas for LLM tool invocation"
  - "write clear tool descriptions for agents"
  - "define parameters for MCP or function-calling tools"
  - "improve tool descriptions for better model routing"
  - "create tool schemas that agents can reliably invoke"
---

## What This Skill Owns Exclusively

- tool-schema-and-description
- parameter-definition
# Tool Schema Design

## What this skill owns exclusively

The discipline of writing tool descriptions and parameter schemas that an LLM reads and acts on correctly. Not the MCP protocol itself (that is `agentic-protocols-mcp-a2a`). Not the tool implementation (owned by whatever skill owns that capability). Not orchestration of tool calls across agents (that is `vibe-orchestrator`).

## Why this matters here

Every tool exposed to an LLM lives or dies by its description. An ambiguous description causes the agent to miss the tool entirely, or call it with wrong arguments, or call a similar-looking tool instead. This is Context Confusion at the tool level.

Our fleet currently exposes tools via OpenClaw's runtime, the n8n MCP server, and skill-bundled scripts. When any of these add a tool, schema quality determines agent reliability.

## The four schema fields that matter

### 1. Name

Must be:
- **Unique** in the tool namespace
- **Verb-first** when possible (`search_workflows`, `create_issue`, `get_weather`)
- **Stable** -- once an LLM has learned a name, do not rename without migration
- **Kebab-case or snake_case** consistently within a namespace -- do NOT mix

Bad: `doStuff`, `workflow_thing`, `handle_request`
Good: `search_workflows`, `create_issue`, `n8n__search_workflows` (namespaced)

### 2. Description

This is the triggering mechanism. The LLM sees descriptions across many tools and picks based on relevance. A weak description means the tool is invisible or mis-invoked.

Write the description to answer THREE questions in one or two sentences:

1. **What does it do?** (verb + object, concrete)
2. **When should the LLM pick it?** (trigger conditions)
3. **When should the LLM NOT pick it?** (what to use instead)

Good example (from our fleet):
```
name: rag-anything
description: Index and query multimodal documents (PDFs, DOCX, PPTX, XLSX, images) using a local knowledge graph + vector store. Use when an agent needs to go beyond plain text extraction... Not for web scraping (use firecrawl-* skills) and not for simple "classify this email attachment" flows (use MESSENGER's existing document_classifier.py).
```

Notice: what, when to use, when NOT to use. All three in one description.

Bad example:
```
description: Helps with files.
```

### 3. Parameters

Each parameter needs:

- **Name** -- matches convention of the name (snake_case for most APIs)
- **Type** -- string, number, boolean, array, object. Be specific.
- **Description** -- what it means, what valid values look like, unit if relevant
- **Required vs optional** -- explicit, not ambiguous

For string parameters that have a set of valid values, use an enum. Do not let the LLM guess.

Good:
```json
{
  "name": "severity",
  "type": "string",
  "enum": ["low", "medium", "high", "critical"],
  "description": "Severity level of the incident. Pick the highest that applies."
}
```

Bad:
```json
{
  "name": "severity",
  "type": "string",
  "description": "How bad it is"
}
```

### 4. Return schema (where supported)

If the tool returns structured data, declare the shape. The LLM uses this to compose the result into a user-facing reply without guessing the shape.

## The 30-tool ceiling

Research cited in Microsoft AI Agents for Beginners Lesson 12: models start to degrade when they see more than ~30 tools in context. Our policy filter already scopes tools per surface, but when designing a new MCP server, plan for this ceiling.

Mitigations if you must expose >30 tools:
- **Namespace aggressively.** Prefix with domain (`n8n__`, `github__`, `slack__`) so the LLM can mental-group.
- **RAG over tool descriptions.** Retrieve only the top 5-10 relevant tools for the current task.
- **Meta-tool.** Expose one "discover_tools" tool that returns a filtered list on demand.

## Naming conflicts and overlap

When two tools share a function (e.g., `read` vs `filesystem__read_text_file`), the LLM picks inconsistently. Resolve by:

1. Deprecating one (preferred).
2. Writing descriptions that make the choice obvious ("use X for workspace files, Y for arbitrary paths").
3. Merging into one tool with a parameter that routes.

Do not leave overlap unresolved. It burns tokens on every turn and causes flaky invocation.

## Error handling contract

The tool description should tell the LLM:
- What the tool does on success
- What happens on failure (does it return an error object? throw?)
- What the LLM should do if the error is recoverable (retry with different parameters, fall back to a different tool, escalate)

If the LLM cannot tell whether to retry or escalate, it will either loop or give up. Both are failures.

## Testing a tool schema

Before shipping a new tool:

1. **Read the description without the name.** Can you guess what the tool does? If not, rewrite.
2. **Give the description to the LLM alongside three similar tool descriptions.** Ask which one handles task X. If the LLM picks wrong, the description is too close to a sibling -- sharpen the boundary.
3. **Invoke with missing required parameters.** Does the error clearly tell the LLM what is missing?
4. **Invoke with an out-of-enum value.** Does the error surface the enum or does it cryptically fail?

If any of these fail, the schema is not ready.

## Tool description anti-patterns

- **Restating the name.** `search_workflows: Searches workflows.` is zero information. Describe behavior, trigger conditions, and boundary.
- **Missing trigger examples.** "Use when appropriate" is not a trigger. List concrete phrases the user might say.
- **Burying boundaries.** "Do not use for X" should be in the first two sentences, not buried at the end where it is easy to miss.
- **Implementation leakage.** "Calls the internal v2 API endpoint with Bearer auth" is not LLM-relevant. Describe behavior, not plumbing.
- **Stale descriptions.** When behavior changes, descriptions must change. An outdated description is worse than no description -- the LLM will invoke confidently based on stale info.

## Integration points

- **agentic-protocols-mcp-a2a/SKILL.md** -- protocol-level context for where these schemas live
- **context-engineering/SKILL.md** -- tool loadout management and the 30-tool ceiling
- **n8n/SKILL.md** -- n8n-specific tool naming (n8n__ prefix, resource/operation/mode discriminators)
- **model-router/SKILL.md** -- routing decisions depend on which tools the model can see
- **skill-creator/SKILL.md** -- skill descriptions follow the same principles as tool descriptions (they are the trigger mechanism for skills)

## References

- Microsoft AI Agents for Beginners, Lesson 4 (external, distilled)
- MCP spec tool primitive: https://modelcontextprotocol.io/docs/concepts/tools
- Existing well-written tool descriptions: grep `^description:` in `skills/*/SKILL.md`

## Known Gotchas

- Parameter descriptions must be precise; vague descriptions cause hallucinations
- Enums should include examples to anchor model behavior
- Required vs optional fields must match actual implementation
- Array types must specify item count constraints

---

## See Also (Cross-References)

**Tool schema and interface design:**
- [[AGENTS.md#Tool Selection Hierarchy]] -- tool selection doctrine
- [[skills/skill-creator/SKILL.md]] -- skill creation patterns
