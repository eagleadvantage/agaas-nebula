# SSR Paper Summary: Methodology & Validation

**Full Citation:**
Maier, B. F., Aslak, U., Fiaschi, L., et al. (2025). "LLMs Reproduce Human Purchase Intent via Semantic Similarity Elicitation of Likert Ratings." *arXiv:2510.08338*

**Access:** https://arxiv.org/abs/2510.08338

---

## Problem Statement

**Direct Likert Elicitation Fails:**
When LLMs are asked directly for Likert-scale ratings (1-5), they produce:
- **Narrow distributions** -- far less variance than human responses
- **Systematic positive bias** -- skewed toward 4-5 on 1-5 scale
- **Poor test-retest stability** -- inconsistent across reruns

This is NOT an LLM limitation; it's an elicitation problem.

**Human panels are expensive but real:**
- Cost: Billions annually ($12B+ in US consumer research)
- Panel biases: Acquiescence, positivity bias, satisficing
- Scale limitations: 100-500 respondents typical

---

## The SSR Solution

### Three-Step Workflow

**Step 1: Textual Elicitation (LLM)**
- Prompt LLM with demographic context + product concept
- Ask: "Would you buy this? Explain."
- Output: Free-form text (unconstrained)

**Step 2: Embedding (Embedding Model)**
- Convert response text to embedding vector
- Standard embedding model (OpenAI, Sentence Transformers)
- Captures semantic meaning in ~1500-dim space

**Step 3: Cosine Similarity Mapping (Math)**
- Define 5 anchor statements (Likert 1-5)
- Compute: `cos_sim(response_embedding, anchor_embedding)` for each
- Normalize to probability distribution
- Output: `[p1, p2, p3, p4, p5]` where sum = 1.0

### Why This Works

1. **Textual elicitation removes premature numeracy** -- LLM reasons naturally, then gets mapped
2. **Embedding captures nuance** -- Semantic similarity is more flexible than direct scoring
3. **Distribution preserves uncertainty** -- Don't force a single point estimate

---

## Experimental Validation

### Dataset
- **Source:** Colgate-Palmolive (personal care corporation)
- **Surveys:** 57 distinct product concepts
- **Respondents:** 9,300 humans total (150-400 per survey)
- **Demographics:** Age, gender, income, location
- **Question:** Standard 5-point Likert purchase intent

### Key Metrics

| Metric | Definition | Result |
|--------|-----------|--------|
| **Correlation Attainment** | LLM concept ranking correlation vs. human, expressed as % of test-retest max | **90%** |
| **KS Similarity** | Kolmogorov-Smirnov test comparing response distributions | **>0.85** (realistic shape) |
| **Mean Bias** | Average rating difference (human vs. LLM) | Minimal (<0.2) |
| **Variance Ratio** | LLM distribution variance vs. human | ~0.95 (nearly identical) |

### Critical Finding: Demographic Conditioning

- **Without demographics:** LLM responses too narrow/biased (baseline)
- **With demographics:** 90% correlation attainment ✓
- **Best-performing demos:** Age and income most predictive
- **Implication:** LLMs absorb demographic consumer patterns when conditioned

### Comparison to Prior Work

| Prior Approach | Distribution | Correlation | Qualitative |
|---|---|---|---|
| Direct Likert | Narrow (σ²↓) | Low | No |
| Expert text rating | Medium | Medium | Yes |
| **SSR (this work)** | **Realistic** | **90%** | **Yes** |

---

## Anchor Statement Design

### Standard Purchase Intent Anchors
```
1: "I would definitely not purchase this product"
2: "I would probably not purchase this product"
3: "I might or might not purchase this product"
4: "I would probably purchase this product"
5: "I would definitely purchase this product"
```

### Design Principles
- Cover full range (clear negative to clear positive)
- Mirror actual survey instruments
- Be tested for discriminative power
- Allow domain customization

### Customization Examples

**contracting Lead Referral:**
```
1: "Would NOT refer this company"
2: "Would only refer if specifically asked"
3: "Neutral; would mention if relevant"
4: "Would refer to a friend considering a roof"
5: "Would actively recommend this company"
```

**Interior Design Client Satisfaction:**
```
1: "Hate this design"
2: "Dislike; has major issues"
3: "Neutral; acceptable but not preferred"
4: "Like it; would likely choose"
5: "Love it; exactly what I want"
```

---

## Implementation Details

### Embedding Model Choice
- Paper uses: **OpenAI text-embedding-3-small** (1536 dims)
- Also tested: Sentence Transformers, custom models
- Finding: Choice matters less than calibration; consistency is key
- Recommendation: Use production-grade embeddings; validate on small pilot

### LLM Model Tested
- Paper: GPT-3.5, GPT-4 (OpenAI)
- Implied compatibility: Claude, other LLMs (not formally tested)
- Key requirement: Model must support instruction-following + demographic conditioning

### Cosine Similarity as Mapping Function
- Standard choice for embedding similarity
- Other metrics possible (Euclidean, dot product) but not tested
- Softmax normalization ensures valid probability distribution
- Temperature parameter (implicit in softmax) could be tuned for more/less confidence

---

## Validation Recommendations for Implementation

Before deploying SSR in production for your domain:

### 1. Pilot Dataset
- Run SSR on 5-10 synthetic personas
- Test on 3-5 real product concepts
- Get real consumer panel data (30-50 respondents)

### 2. Compare Metrics
- **Correlation attainment:** Target ≥85% (paper achieved 90%)
- **KS similarity:** Target >0.80 (paper achieved >0.85)
- **Mean rating bias:** Target <0.2 on 1-5 scale

### 3. Validate Anchors
- Present anchors to real consumers
- Confirm they map to intended Likert points
- Iterate if anchors are misaligned

### 4. Qualitative Review
- Read LLM explanations alongside human open-ends
- Check for realistic reasoning (not hallucinations)
- Identify systematic biases by demographic

---

## Limitations & Caveats

### What SSR Does NOT Do
- Replace expensive real consumer research (use as early-stage filter)
- Handle domains without established survey methodology
- Overcome LLM knowledge gaps (persona must be plausible)
- Eliminate need for anchor calibration

### Known Limitations

1. **LLM expertise gaps** -- Persona explanations may be shallow if LLM lacks domain knowledge
   - Mitigate: Condition on real customer testimonials or examples

2. **Anchor calibration required** -- Poor anchors → invalid mappings
   - Mitigate: Pilot anchors with real consumers first

3. **Scale complexity** -- 1000s of personas x concepts is slow sequentially
   - Mitigate: Use parallel processing (n8n, multiprocessing)

4. **Demographic bias in LLMs** -- Stereotypes may contaminate responses
   - Mitigate: Validate LLM persona behavior against real demographic patterns

---

## Results By Demographic

**Age:** Strong correlation between LLM and human age-based response patterns
- 18-25: More price-sensitive; lower purchase intent on premium products
- 45-60: More quality-focused; higher intent on established brands

**Income:** Income level strongly predictive
- <$30k: Budget constraints dominate reasoning
- $50-100k: Balance price/quality
- >$150k: Less price-sensitive; quality/brand dominant

**Gender:** Moderate effects; vary by product category

---

## Scale & Cost

**Computational Cost:**
- API calls per concept-persona pair: 2 (LLM + embedding)
- Time per pair: ~2 seconds (with API latency)
- 100 personas x 10 concepts = ~3-5 minutes total

**API Costs (Approximate):**
- LLM (Claude/GPT-4): ~$0.01-0.05 per pair
- Embeddings: ~$0.0001 per pair
- 1000 pairs: $10-50 total

**Human Panel Equivalent:**
- 100 survey respondents x 10 concepts = 1000 responses = $2-5k traditional research
- SSR: ~$10-50 + LLM/embedding access = 100-500x cheaper

---

## Paper Artifacts

### Code
- GitHub: https://github.com/pymc-labs/semantic-similarity-rating
- License: MIT (permissive)
- Contains: Full pipeline implementation + validation scripts

### Related Datasets
- Not publicly released (Colgate-Palmolive proprietary)
- Paper provides aggregated statistics only

### Reproducibility
- All hyperparameters documented in appendix
- Anchor statements provided verbatim
- Methodology reproducible with standard tools

---

## Citations

**Primary:**
- Maier et al. (2025) -- SSR paper (arXiv:2510.08338)

**Related Work (referenced in paper):**
- Brand et al. (2024) -- LLMs for market research
- Bisbee et al. (2024) -- Perils of direct LLM elicitation
- King & Wand (2007) -- Anchoring vignettes (survey methodology)
- Yin et al. (2019) -- Semantic similarity benchmarks

---

## See Also

- [[../../SKILL.md]] -- Full SSR skill documentation
- [[anchor-statements-library.md]] -- Anchor templates by domain
- [[../../scripts/ssr_pipeline.py]] -- Production implementation

---
Part of: [[skills/semantic-similarity-rating/SKILL.md]]
