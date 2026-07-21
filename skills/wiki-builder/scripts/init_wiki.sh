#!/usr/bin/env bash
# init_wiki.sh — Wiki Builder scaffold script for ASA OpenClaw workspace
# Usage: bash init_wiki.sh <wiki-name> --title "<Title>" --flavor <flavor>
# Flavors: research | paper | domain | product | person | organization | project

set -euo pipefail

WIKI_BASE="${HOME}/.openclaw/workspace/wiki"
WIKI_NAME=""
WIKI_TITLE=""
WIKI_FLAVOR="domain"

# Parse args
while [[ $# -gt 0 ]]; do
  case "$1" in
    --title) WIKI_TITLE="$2"; shift 2 ;;
    --flavor) WIKI_FLAVOR="$2"; shift 2 ;;
    -*) echo "Unknown flag: $1"; exit 1 ;;
    *) WIKI_NAME="$1"; shift ;;
  esac
done

if [[ -z "$WIKI_NAME" ]]; then
  echo "Error: wiki name required"
  echo "Usage: bash init_wiki.sh <wiki-name> --title '<Title>' --flavor <flavor>"
  exit 1
fi

WIKI_TITLE="${WIKI_TITLE:-${WIKI_NAME}}"
WIKI_DIR="${WIKI_BASE}/${WIKI_NAME}"

if [[ -d "$WIKI_DIR" ]]; then
  echo "Wiki already exists: $WIKI_DIR"
  exit 0
fi

mkdir -p "${WIKI_DIR}/prompts"

# Flavor-specific subdirectories
case "$WIKI_FLAVOR" in
  research)    SUBDIRS="concepts papers findings open-questions" ;;
  paper)       SUBDIRS="summary methodology results critique" ;;
  domain)      SUBDIRS="overview entities processes glossary" ;;
  product)     SUBDIRS="features architecture roadmap decisions" ;;
  person)      SUBDIRS="background work relationships insights" ;;
  organization) SUBDIRS="overview people products strategy" ;;
  project)     SUBDIRS="goals decisions progress retrospectives" ;;
  *)           SUBDIRS="overview notes references" ;;
esac

for dir in $SUBDIRS; do
  mkdir -p "${WIKI_DIR}/${dir}"
  DIR_TITLE=$(echo "$dir" | awk '{print toupper(substr($0,1,1)) substr($0,2)}')
  echo "# ${DIR_TITLE}" > "${WIKI_DIR}/${dir}/README.md"
done

# wiki.config.md
cat > "${WIKI_DIR}/wiki.config.md" << EOF
# Wiki Config: ${WIKI_TITLE}

## Metadata
- **Name:** ${WIKI_NAME}
- **Title:** ${WIKI_TITLE}
- **Flavor:** ${WIKI_FLAVOR}
- **Owner:** (set to owning agent, e.g., WATCHER)
- **Created:** $(date +%Y-%m-%d)
- **Last Updated:** $(date +%Y-%m-%d)

## Purpose
(Describe what this wiki is for and what knowledge it captures)

## Scope
(What is in scope? What is explicitly out of scope?)

## Update Cadence
(How often should this wiki be updated? Who is responsible?)

## Key Sources
(List primary sources for this wiki's content)
EOF

# Prompts
cat > "${WIKI_DIR}/prompts/compile-page.md" << 'EOF'
# Compile Page Prompt

You are compiling a wiki page for: {{WIKI_TITLE}}
Topic: {{PAGE_TOPIC}}
Target section: {{SECTION}}

Instructions:
1. Review all notes and findings in the relevant section directory
2. Synthesize into a coherent, well-structured page
3. Include citations for all factual claims
4. Flag open questions in the `open-questions/` section
5. Output as clean Markdown, ready to save as `{{SECTION}}/{{PAGE_TOPIC}}.md`
EOF

cat > "${WIKI_DIR}/prompts/file-answer.md" << 'EOF'
# File Answer Prompt

You have a finding or answer to file in: {{WIKI_TITLE}}
Finding: {{FINDING}}
Source: {{SOURCE}}

Instructions:
1. Determine the correct section for this finding
2. Check if an existing page covers this topic
3. If yes: append to the existing page with a dated entry
4. If no: create a new page in the appropriate section
5. Always include: date, source, and confidence level
EOF

cat > "${WIKI_DIR}/prompts/lint-structure.md" << 'EOF'
# Lint Structure Prompt

You are auditing the wiki: {{WIKI_TITLE}}
Wiki directory: {{WIKI_DIR}}

Instructions:
1. List all sections and their page counts
2. Identify sections that are empty or sparse (< 2 pages)
3. Identify pages that are stubs (< 100 words)
4. Identify open questions that have been answered but not filed
5. Suggest 3 high-priority pages to create next
6. Output a structured audit report
EOF

echo ""
echo "✅ Wiki scaffolded: ${WIKI_DIR}"
echo "   Flavor: ${WIKI_FLAVOR}"
echo "   Sections: ${SUBDIRS}"
echo ""
echo "Next steps:"
echo "  1. Edit ${WIKI_DIR}/wiki.config.md with domain-specific metadata"
echo "  2. Use local-deep-research to generate content"
echo "  3. File findings using prompts/file-answer.md"
echo "  4. Compile pages using prompts/compile-page.md"
