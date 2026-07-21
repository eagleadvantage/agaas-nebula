#!/usr/bin/env bash
# query_vault.sh -- Query the Obsidian vault via local Ollama
#
# Usage:
#   ./query_vault.sh "What are my key memories from yesterday?"
#   ./query_vault.sh "Summarize SER strategy" gemma4:26b
#
# How it works:
#   1. Extract keywords from the query
#   2. Grep the vault for .md files matching those keywords
#   3. Pull top matches (bounded by size) as context
#   4. POST query + context to Ollama /api/chat
#   5. Return the model's answer to stdout
#
# Designed to be called by ASA or from the terminal.

set -eo pipefail

# --- Config ---
VAULT_ROOT="${VAULT_ROOT:-~/.openclaw/workspace}"
OLLAMA_URL="${OLLAMA_URL:-http://localhost:11434}"
MODEL="${2:-gemma4:26b}"
MAX_FILES="${MAX_FILES:-10}"
MAX_CHARS_PER_FILE="${MAX_CHARS_PER_FILE:-4000}"
MAX_TOTAL_CHARS="${MAX_TOTAL_CHARS:-40000}"

# --- Validate input ---
if [ $# -lt 1 ] || [ -z "${1:-}" ]; then
  echo "Usage: $0 \"<your question>\" [model]" >&2
  echo "Example: $0 \"What are my key memories from yesterday?\"" >&2
  exit 1
fi

QUERY="$1"

# --- Dependency check ---
for cmd in curl jq grep find awk; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Error: required command '$cmd' not found in PATH." >&2
    exit 1
  fi
done

# --- Verify Ollama is reachable ---
if ! curl -sf "${OLLAMA_URL}/api/tags" >/dev/null; then
  echo "Error: Ollama not reachable at ${OLLAMA_URL}" >&2
  echo "Start it with: ollama serve" >&2
  exit 2
fi

# --- Stop words (common English + query fillers) ---
STOP_WORDS_FILE=$(mktemp)
trap 'rm -f "$STOP_WORDS_FILE" "$RANKED_FILE" 2>/dev/null || true' EXIT

cat > "$STOP_WORDS_FILE" <<'EOF'
the
a
an
and
or
but
is
are
was
were
been
being
have
has
had
do
does
did
will
would
could
should
may
might
must
can
what
when
where
why
how
which
who
whom
whose
that
this
these
those
of
in
on
at
to
for
with
by
from
as
about
into
out
up
down
off
over
under
again
further
then
once
here
there
all
any
both
each
few
more
most
other
some
such
no
nor
not
only
own
same
so
than
too
very
just
now
my
me
you
your
we
our
they
their
them
he
she
it
EOF

# --- Extract keywords from query ---
KEYWORDS=$(echo "$QUERY" \
  | tr '[:upper:]' '[:lower:]' \
  | tr -c '[:alnum:]' ' ' \
  | tr -s ' ' '\n' \
  | awk 'length($0) > 2' \
  | grep -vxFf "$STOP_WORDS_FILE" \
  | sort -u)

if [ -z "$KEYWORDS" ]; then
  KEYWORDS=$(echo "$QUERY" | tr -c '[:alnum:]' ' ' | tr -s ' ' '\n' | sort -u)
fi

# Build alternation regex: word1|word2|word3
PATTERN=$(echo "$KEYWORDS" | paste -sd '|' -)

# --- Rank candidate files by keyword hit count ---
RANKED_FILE=$(mktemp)

if [ -n "$PATTERN" ]; then
  find "$VAULT_ROOT" \
    -type f \
    -name "*.md" \
    -not -path "*/.obsidian/*" \
    -not -path "*/.git/*" \
    -not -path "*/node_modules/*" \
    -not -path "*/scripts/*" \
    2>/dev/null \
    | while IFS= read -r f; do
        count=$(grep -ciE "($PATTERN)" "$f" 2>/dev/null | head -n1 || true)
        count=${count:-0}
        if [ "$count" -gt 0 ] 2>/dev/null; then
          printf "%s\t%s\n" "$count" "$f" || true
        fi
        true
      done \
    | sort -rn -k1,1 \
    | head -n "$MAX_FILES" > "$RANKED_FILE"
fi

# Fallback: if no keyword matches, grab most recently modified .md files
if [ ! -s "$RANKED_FILE" ]; then
  find "$VAULT_ROOT" \
    -type f \
    -name "*.md" \
    -not -path "*/.obsidian/*" \
    -not -path "*/.git/*" \
    2>/dev/null \
    -exec stat -f "%m %N" {} \; \
    | sort -rn \
    | head -n 6 \
    | awk '{ $1=""; sub(/^ /,""); print "1\t"$0 }' > "$RANKED_FILE"
fi

# --- Build bounded context block ---
CONTEXT=""
TOTAL=0

while IFS=$'\t' read -r score path; do
  [ -z "$path" ] && continue
  [ ! -f "$path" ] && continue
  rel="${path#$VAULT_ROOT/}"
  chunk=$(head -c "$MAX_CHARS_PER_FILE" "$path" 2>/dev/null || true)
  [ -z "$chunk" ] && continue
  block=$'\n\n=== FILE: '"$rel"$' ===\n'"$chunk"
  blen=${#block}
  newtotal=$((TOTAL + blen))
  if [ "$newtotal" -gt "$MAX_TOTAL_CHARS" ]; then
    break
  fi
  CONTEXT="${CONTEXT}${block}"
  TOTAL=$newtotal
done < "$RANKED_FILE"

if [ -z "$CONTEXT" ]; then
  echo "No relevant notes found in vault for query: $QUERY" >&2
  exit 3
fi

# --- System and user prompts ---
SYSTEM_PROMPT="You are ASA, a thinking partner with access to a private Obsidian vault. Answer the user's question using ONLY the provided vault context. Quote file names when citing. Be concise, direct, and specific. If the context does not contain the answer, say so plainly and suggest which file might be relevant. No em-dashes. Use double hyphens -- instead."

USER_PROMPT="Question: ${QUERY}

Vault context (top matches from ${VAULT_ROOT}):
${CONTEXT}"

# --- POST to Ollama ---
PAYLOAD=$(jq -n \
  --arg model "$MODEL" \
  --arg sys "$SYSTEM_PROMPT" \
  --arg user "$USER_PROMPT" \
  '{
    model: $model,
    stream: false,
    messages: [
      { role: "system", content: $sys },
      { role: "user",   content: $user }
    ],
    options: { temperature: 0.3, num_ctx: 16384 }
  }')

RESPONSE=$(printf '%s' "$PAYLOAD" | curl -sf -X POST "${OLLAMA_URL}/api/chat" \
  -H "Content-Type: application/json" \
  --data-binary @-)

if [ -z "$RESPONSE" ]; then
  echo "Error: empty response from Ollama (model=$MODEL)." >&2
  exit 4
fi

echo "$RESPONSE" | jq -r '.message.content // .error // "No content in response."'
