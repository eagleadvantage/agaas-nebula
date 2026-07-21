#!/bin/bash
# Example: Use TurboQuant for a long-context research task
# This is how a workflow would invoke TurboQuant when the router selects a local model

set -e

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== TurboQuant Long-Context Research Example ===${NC}"

# Step 1: Verify TurboQuant server is running
echo -e "\n${BLUE}Step 1: Check TurboQuant server${NC}"
if ! curl -s http://127.0.0.1:8080/health > /dev/null 2>&1; then
    echo "TurboQuant server not running on port 8080"
    echo "Start it first:"
    echo "  cd ~/.openclaw/workspace/tools/turboquant/llama-cpp-turboquant/build/bin"
    echo "  ./llama-server -m /path/to/model.gguf --cache-type-k q8_0 --cache-type-v turbo4 -c 32768 &"
    exit 1
fi
echo -e "${GREEN}✓ TurboQuant server is healthy${NC}"

# Step 2: Prepare a long-context prompt
echo -e "\n${BLUE}Step 2: Prepare long-context prompt${NC}"

# Example: Research summary task with a long document
LONG_DOCUMENT="
This is a placeholder for your long document. In a real scenario, this would be:
- A 32K-token research paper loaded from file
- A multi-file codebase analysis (16K+ tokens total)
- A concatenated conversation history (>20K tokens)
- A long-context reasoning task with detailed context

The prompt size should be at least 16K tokens to see TurboQuant compression benefits.
"

PROMPT="Based on the document below, summarize the key findings:

${LONG_DOCUMENT}

Summary:"

echo "Prompt length (approximate tokens): ${#PROMPT} chars"

# Step 3: Call TurboQuant via OpenAI-compatible API
echo -e "\n${BLUE}Step 3: Send request to TurboQuant${NC}"

RESPONSE=$(curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d @- <<EOF
{
  "model": "model-turbo",
  "messages": [
    {
      "role": "user",
      "content": "${PROMPT}"
    }
  ],
  "max_tokens": 512,
  "temperature": 0.3
}
EOF
)

# Step 4: Parse and display response
echo -e "\n${BLUE}Step 4: Response${NC}"
echo "$RESPONSE" | jq -r '.choices[0].message.content'

# Step 5: Show performance metrics (if available)
echo -e "\n${BLUE}Step 5: Performance metrics${NC}"
METRICS=$(curl -s http://127.0.0.1:8080/metrics 2>/dev/null || echo "metrics not available")
if [ "$METRICS" != "metrics not available" ]; then
    echo "$METRICS" | head -10
else
    echo "Metrics endpoint not available (server not started with --metrics)"
fi

echo -e "\n${GREEN}=== Done ===${NC}"
echo "If decode speed was fast (>25 tokens/sec) at long context, TurboQuant is working well."
