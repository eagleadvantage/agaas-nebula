---
name: semantic-similarity-rating
description: Run LLM-based synthetic consumer research using Semantic Similarity Rating (SSR). Convert free-text LLM responses to realistic Likert-scale probability distributions using embedding cosine similarity to anchor statements. Achieves 90% human test-retest reliability. Use when generating synthetic consumer feedback for product concepts, validating messaging before expensive panels, scoring leads with confidence, testing purchase intent distributions, running consumer buying research at scale, evaluating consumer purchase likelihood, or any LLM rating task needing realistic distributions instead of narrow biased responses.
license: MIT
compatibility: Requires Python 3.8+, numpy, scikit-learn. Optional OpenAI/Anthropic API access for embeddings/LLM. Optional n8n integration for workflow automation.
metadata:
  domain: consumer-research
  validated-against: arXiv:2510.08338
  fidelity: 90% of human test-retest reliability
---

# Semantic Similarity Rating (SSR) for LLM Consumer Research

## When to Use This Skill

Use SSR when you need **realistic, confidence-aware** ratings from LLMs:

- **Product concept testing** -- Validate messaging, design, or features with synthetic personas before real consumer panels
- **Lead/opportunity scoring** -- Replace direct Likert questions with explanatory text that maps to distributions
- **Customer feedback simulation** -- Test design concepts, pricing, or positioning with demographic personas
- **Consumer buying research** -- Run synthetic consumer studies at scale before real panels
- **Purchase intent evaluation** -- Get probability distributions of purchase likelihood, not brittle point scores
- **Qualitative + quantitative output** -- Get both a rating distribution AND explanation of why

**Do NOT use when:**
- A single binary decision suffices ("approve" vs "reject")
- You have real human data and just need to validate it (use classic stats)
- The domain has no established Likert methodology (SSR assumes survey standards)

---

## The SSR Pipeline (Three Steps)

### Step 1: Textual Elicitation

Prompt the LLM to reason through a decision in natural language, conditioned on demographic context:

```
You are a {age}-year-old {gender}, household income {income_bracket}.
Location: {location}. Your purchase history: {relevant_context}.

[Product concept with image/description]

Would you purchase this product? Explain your reasoning. (2-3 sentences)
```

**Output:** Free-form text (unconstrained by numeric scale).

**Why it works:** Allows LLM to weigh tradeoffs naturally. Avoids the "direct Likert" problem where LLMs regress to narrow, overly-positive distributions.

### Step 2: Embedding Conversion

Convert the LLM's text response to a vector in embedding space:

```python
response_text = "The product looks nice, but $45 is above my budget."
embedding = embedding_model.encode(response_text)  # → 1536-dim vector
```

Use any modern embedding model: OpenAI, Sentence Transformers, Nomic, or local.

### Step 3: Cosine Similarity Mapping

Define 5 anchor statements representing the Likert scale, embed them, and compute similarities:

```python
anchors = {
    1: "I would definitely not purchase this product",
    2: "I would probably not purchase this product",
    3: "I might or might not purchase this product",
    4: "I would probably purchase this product",
    5: "I would definitely purchase this product"
}

# Compute cosine similarity to each anchor
similarities = [cosine_sim(response_embedding, anchor_embeddings[i]) 
                for i in [1,2,3,4,5]]

# Normalize to probability distribution
distribution = softmax(similarities)  # → [0.32, 0.27, 0.23, 0.14, 0.05]
```

**Output:** Probability distribution across 5 Likert points (not a single number).

---

## Core Workflow (Pseudocode)

```
FOR each persona (demographic + context):
    FOR each concept (product/message/design):
        
        # Step 1: Elicit text
        response_text ← LLM(prompt=concept_prompt + persona_demographics)
        
        # Step 2: Embed
        response_vec ← embedding_model(response_text)
        
        # Step 3: Map to Likert
        similarities ← [cosine_sim(response_vec, anchor_vec) for anchor in anchors]
        distribution ← softmax(similarities)
        expected_value ← weighted_sum(distribution, [1,2,3,4,5])
        
        # Output
        yield {
            'concept': concept_id,
            'persona': persona_id,
            'distribution': distribution,        # Prob of each Likert point
            'mean': expected_value,               # Weighted average
            'explanation': response_text,         # Qualitative feedback
            'confidence': max(distribution)       # Peak probability
        }
```

---

## Configuration: Anchor Statements

Default anchors (shown above) suit **purchase intent** scenarios. Customize by domain:

### SER contracting Lead Scoring
```
1: "Would not refer this contracting company to anyone"
2: "Might refer them, but only if asked"
3: "Neutral — would recommend if I knew them well"
4: "Would refer to a friend considering a roof"
5: "Would definitely refer this company to friends"
```

### a-company Interior Design Client Feedback
```
1: "Hate this design; would not choose it"
2: "Dislike it; has significant issues"
3: "Neutral; acceptable but not preferred"
4: "Like it; would likely choose this"
5: "Love it; would definitely choose this design"
```

### Dara Finance Product Messaging
```
1: "Not at all resonant with my financial situation"
2: "Slightly resonant but misses key concerns"
3: "Moderately resonant; relevant but not compelling"
4: "Very resonant; addresses my needs well"
5: "Highly resonant; exactly what I need"
```

**Rule:** Anchors must form a continuous scale from clearly negative to clearly positive. Test against real respondents to validate alignment.

---

## Demographic Conditioning (CRITICAL)

SSR's 90% fidelity **only** works when LLMs are conditioned on demographics. Without demographics, results regress to narrow, biased distributions.

**Required demographics:**
- **Age** (e.g., "28-year-old")
- **Income level** (e.g., "household income $60-80k/year")
- **Location** (e.g., "the-city, TX")

**Strongly recommended:**
- Gender
- Family status (single, married, kids, etc.)
- Relevant context (e.g., "never owned a home" for contracting context)

**Template prompt structure:**
```
You are a {age}-year-old {gender}, {family_status}.
Living in {location}, household income {income}.
Your contracting/purchasing history: {context}.

[Product concept]

Would you purchase/recommend this? Explain. (2-3 sentences)
```

---

## Interpreting Output

### Mean (Expected Value)
- Weighted average: `sum(distribution[i] * i for i in [1,2,3,4,5])`
- Example: `[0.32, 0.27, 0.23, 0.14, 0.05]` → mean = 2.0
- Comparable to traditional Likert responses; aggregate across personas with standard statistics

### Distribution Shape
- **Narrow, high-confidence:** Persona has clear opinion (distribution peaks at one point)
- **Broad, low-confidence:** Persona is uncertain (distribution spread across 2-3 points)
- Compare distribution shapes across personas to identify segments

### Qualitative Explanation
- The `explanation` text reveals *why* a persona rated the way they did
- Aggregate themes across personas (e.g., "price was the barrier for 60% of personas")
- Use for concept refinement (e.g., "Reduce friction on pricing messaging")

---

## Implementation: Python Script

See `scripts/ssr_pipeline.py` for a complete, production-ready implementation.

Usage:
```bash
python3 scripts/ssr_pipeline.py \
    --concepts concepts.json \
    --personas personas.json \
    --output results.jsonl \
    --embedding-model openai \
    --llm-model claude-sonnet-4-6
```

Inputs:
- `concepts.json`: Array of {id, name, description, image_url?}
- `personas.json`: Array of {id, age, gender, income, location, context}

Output:
- `results.jsonl`: One JSON object per concept-persona pair, containing distribution + explanation

---

## n8n Workflow Integration

See `references/n8n-workflow-design.md` for exact n8n workflow structure.

**High-level flow:**
1. **Trigger:** Webhook with concept + persona list
2. **Loop:** Iterate personas x concepts
3. **LLM Node:** Textual elicitation (Claude prompt)
4. **Embedding Node:** Call embedding API
5. **Code Node:** Compute cosine similarity + softmax
6. **Output:** Store results in Supabase
7. **Visualization:** Dashboard showing concept rankings by mean rating

---

## Known Limitations & Mitigations

| Limitation | Impact | Mitigation |
|-----------|--------|-----------|
| LLMs may lack domain expertise | Persona explanations could be shallow | Condition on specific customer segment data (real testimonials, past feedback) |
| Anchor statements must be well-calibrated | Poor anchors → invalid mappings | Pilot anchors with real consumers first; iterate |
| Embedding model choice affects results | Different embeddings → different similarities | Test multiple embedding models; compare stability |
| Scale: batch processing 1000s of personas | Slow if sequential | Use parallel batch processing (n8n, multiprocessing) |
| Demographic bias in LLM responses | Personas with stereotypes may produce biased feedback | Validate LLM behavior matches real demographic patterns (compare to reference panel) |

---

## Validation Against Human Data

**Before using SSR in production, validate against real consumer panel for your domain:**

1. **Pilot dataset:** Run SSR on 5-10 personas, 3-5 concepts
2. **Real panel:** Run same concepts through real consumers (30-50 respondents)
3. **Metrics:**
   - Correlation attainment (compare concept rankings): target ≥85%
   - KS similarity (distribution shape): target >0.80
   - Bias (mean rating difference): target <0.2 on 1-5 scale
4. **Iterate:** If metrics miss targets, adjust anchors or personas and retry

---

## Use Cases in the owner's Ecosystem

### 1. SER Lead Scoring (Eagle Advantage)
**Workflow:** Lead info → SSR → distribution of "likely to close" → confidence-weighted prioritization

### 2. Product Concept Testing (SER, a-company)
**Workflow:** Design concept → SSR with 20+ personas → ranking by mean intent → qualitative themes

### 3. Messaging Validation (Dara Finance, a-company)
**Workflow:** Marketing message → SSR with customer personas → resonance distribution → refine messaging

### 4. Clinical Protocol Feedback (a-company Research)
**Workflow:** Protocol description → SSR with synthetic patient personas → adoption intent distribution → early-stage validation

---

## References

See `references/` for:
- **ssr-paper-summary.md** -- Full paper findings (arXiv:2510.08338)
- **anchor-statements-library.md** -- Customizable anchors by domain
- **embedding-models-comparison.md** -- Performance/cost tradeoff of embedding APIs vs. local models
- **n8n-workflow-design.md** -- Complete n8n workflow template

---

## See Also (Cross-References)

**Related skills & documentation:**
- [[skills/n8n/SKILL.md]] -- n8n workflow creation and workflow MCP-first doctrine
- [[skills/json-safe-file-writing/SKILL.md]] -- Safe file writes for result JSONs
- [[AGENTS.md#Socratic Reasoning Protocol]] -- SSR as consumer research tool
- [[SOUL.md#My Reasoning]] -- Evidence-based decision making (SSR is evidence-driven)
- [[reports/research/semantic-similarity-rating-paper-analysis-2026-06-12.md]] -- Full research analysis
