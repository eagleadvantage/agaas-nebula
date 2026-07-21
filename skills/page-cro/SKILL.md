---
name: page-cro
description: >-
  Analyze and optimize landing pages for conversion using CRO principles, layout
  recommendations, and audience psychology.
version: 1.0.0
author: ASA
trigger-phrases:
  - "optimize this landing page for conversions"
  - "analyze page layout and messaging hierarchy"
  - "improve conversion rate on a landing page"
  - "cro recommendations for a page"
  - "test variations of a landing page"
  - "design a/b test hypothesis for this page"
  - "evaluate call-to-action placement"
  - "diagnose why visitors are not converting"
  - "landing page conversion optimization"
  - "hero section optimization"
---

# Page CRO Skill

Analyze and optimize landing pages for conversion using CRO (conversion rate optimization) principles, layout recommendations, and audience psychology. This skill diagnoses why visitors land but don't convert, and provides specific optimization recommendations.

## What This Skill Owns Exclusively

- Conversion rate analysis (identifying friction points)
- Layout recommendations (hero, value props, objection handling, CTA placement)
- Messaging hierarchy optimization (primary headline vs. supporting copy)
- Call-to-action (CTA) placement, sizing, and design guidance
- A/B test hypothesis generation (specific, testable, outcome-focused)
- Visitor psychology insights (anxiety reduction, urgency, social proof)
- Friction point diagnosis (form abandonment, distraction sources, etc.)

## What This Skill Does NOT Own

- Copy writing (handled by copywriting skill)
- Design implementation or CSS/HTML changes (agent responsibility, use to brief designer)
- Traffic/analytics data collection or setup
- User testing or customer interviews
- Technical SEO audit or page speed analysis (handled by seo-audit skill)
- A/B testing tool setup (e.g., Optimizely, VWO) -- use this skill to generate hypothesis, not to implement

## How to Use This Skill

### Pattern: Page Audit & Diagnosis

**Input:** Landing page URL OR page description + current conversion rate (if known)

**Output:** Friction diagnosis + 3--5 specific recommendations with rationale + A/B test hypothesis

**Key Questions to Answer:**
1. What is the page goal? (email signup, schedule call, purchase)
2. Who is the target visitor? (persona, pain point, objection)
3. What is the current conversion rate? (establishes baseline)
4. What is the user's anxiety at each step? (landing → reading → scrolling → CTA click → submission)

**Example (SER Storm Response Landing Page):**

```bash
Page: acmecontracting.com/storm-damage-roof-inspection
Goal: Schedule free inspection (phone call)
Conversion rate: 3.2% (industry avg ~5--7%)
Target: Homeowner, post-storm, stressed, skeptical of contractors

Friction Analysis:
1. Hero is too generic. "Storm damage? We can help." doesn't differentiate or reduce anxiety.
   → Visitors don't immediately understand why SER vs. competitor.
   → Recommendation: Hero should promise outcome + credibility proof
     "24-Hour Storm Inspection. Licensed. Insured. GAF Master Elite."
     + show license badge + insurance card icons above fold

2. Form is too long. 8 fields before CTA.
   → Visitors abandon before submitting.
   → Recommendation: Reduce to 3 critical fields (name, address, phone).
     Move property details to post-call conversation.

3. Objection section is weak. Page says "We handle insurance claims" but no proof.
   → Visitors don't trust. Competitor pages show claim approval rate, customer testimonials.
   → Recommendation: Add "80%+ insurance claim approval rate" stat + 3 customer testimonials
     ("Claim approved in 2 weeks. SER handled everything." -- [Name])

4. CTA is buried. Primary "Schedule Inspection" button is not visible until 60% scroll.
   → Visitors don't know what to do next.
   → Recommendation: Sticky CTA button (bottom right, stays visible on scroll).
     Also float CTA above fold (hero section) as large, contrasting button.

5. Social proof is missing. Page has no reviews, testimonials, or trust badges.
   → Recommendation: Add Google review stars + 3 customer quotes + "24-hour response" guarantee badge

A/B Test Hypothesis:
Test: Hero messaging + credibility badges + sticky CTA + reduced form
Expected lift: 3.2% → 4.8--5.5% (50--70% relative increase)
Why: Addresses anxiety (who is this contractor?), reduces friction (form length + CTA visibility),
adds trust signals (reviews, guarantee, insurance badges)
Hypothesis confidence: HIGH (addresses top 3 friction points)
```bash

### Pattern: Layout Recommendations

**Input:** Page description or screenshot + conversion goal + target persona pain point

**Output:** Specific layout recommendations with placement, sizing, and rationale

**Template:**

```bash
Hero Section (Above fold):
- Headline: [Outcome-focused, credibility signal]
- Subheadline: [Emotional reassurance OR specific benefit]
- Primary CTA: Large (60--100px height), contrasting color, clear action verb
- Trust signals: Badges, icons, or stats (right side or below headline)
- Background: [Visual guidance -- photo, video, or illustration]

Value Proposition Section (50--100px below hero):
- 3--5 key benefits (bullets or short sentences)
- Each benefit tied to visitor's pain point
- No vague claims ("We're great!") -- use specifics ("10-year warranty")

Social Proof Section (before objection handling):
- Customer testimonials (3--5, with name + photo + quote)
- Statistics/proof points (80%+ claim approval rate)
- Trust badges (insurance certificates, certifications, awards)

Objection Handling Section (address top 3 visitor concerns):
- "Is this contractor licensed?" → Show license, link to verification
- "Will insurance cover this?" → Explain insurance claim process, link to FAQ
- "How long will it take?" → Set expectations (inspection = 2 hrs, estimate = 1 day, repair = 3--7 days)

CTA Reinforcement (end of page, before footer):
- Secondary CTA (same action as hero, slight variation in copy if A/B testing)
- Fallback option ("Can't call now? Use the chat" or "Email us instead")
- Guarantees or reassurance ("No cost, no obligation")

Footer:
- Links to reviews, FAQs, blog
- Contact info (phone, email, address)
- Trust signals repeated (license, insurance, certifications)
```bash

### Pattern: A/B Test Hypothesis Generation

**Input:** Page friction diagnosis + conversion goal + budget/timeline

**Output:** Specific A/B test hypothesis with clear expected lift and success metric

**Framework:**

```bash
Test [Element]: [Specific change]
Change: "Hero messaging from 'We fix roofs' to '24-Hour Storm Response. Licensed. Insured.'"
Reason: Addresses anxiety ("Is this contractor trustworthy?") + reduces decision friction
Expected lift: +25--50% relative to baseline
Why this lift range: [Reasoning based on CRO principles or comparable tests]
Confidence: HIGH/MEDIUM/LOW [Based on how directly it addresses top friction]
Metric: Clicks to phone call OR form submissions (whichever is primary CTA)
Duration: 2--4 weeks (statistical significance at current traffic volume)

Sequential test order (if testing multiple elements):
1. Hero messaging (largest surface area, emotional + credibility)
2. CTA placement/size (reduces friction at decision point)
3. Form length (reduces abandonment)
4. Social proof (increases trust + conversion-ready signals)
```bash

## Known Gotchas

1. **Local baseline confusion:** "Industry average conversion rate" varies wildly by industry. Service (contracting) pages = 3--7%. SaaS = 5--15%. Don't compare SER to Eagle Advantage conversion benchmarks -- use SER's own trend (month over month).

2. **Mistaking micro-conversions for macro:** If visitors click "Learn more" but don't schedule, that's micro-conversion. The macro is phone call. Optimize for the goal, not the click-bait.

3. **False urgency backfire:** If a non-emergency page (e.g., a-company interior design inquiry) screams "BOOK NOW!" with countdown timers, it signals desperation, not premium positioning. Match urgency level to brand voice.

4. **Objection handling overkill:** Adding a 200-word FAQ on every concern buries the main CTA. Instead: pick top 2--3 objections, provide succinct answers (2--3 sentences), link to fuller FAQ if needed.

5. **Mobile vs. desktop divergence:** CTA placement and form field count differ on mobile. Hero section needs to be 100% above fold on mobile (smaller screen). Test mobile separately if traffic > 40% mobile.

6. **Test contamination:** If you change hero, subheadline, AND CTA at the same time, you don't know which change lifted conversions. Test one element at a time (or group closely related elements if rationale is tight).

7. **Sample size blindness:** A 20% lift that's not statistically significant is just noise. If page gets 100 visitors/week and conversion is 3%, you need ~2 weeks of data per test variant. Flag if traffic is too low for valid testing.

## Cost Guardrails

- **LLM cost:** This skill uses medium-tier model (sonnet) for analysis and recommendation generation. Expect ~$0.10--$0.30 per page audit.
- **Tool cost:** No additional tool cost (no user testing, no A/B testing platform cost -- that's agent/client responsibility).

## Integration Points

### Company Context Trigger

Before analyzing any page, load company context to match brand voice and positioning:

```bash
For SER pages: apply "confident, direct, neighborly" voice to recommendations
For Eagle Advantage: apply "operator-to-operator" voice + B2B objection handling
For a-company: apply "warm, thoughtful" voice + luxury positioning (no hard sell)
```bash

### Deployment Triggers

- **OJU ASA** (SER): uses page-cro for landing page optimizations, storm response pages, service pages
- **ORCHESTRATOR** (Eagle Advantage): uses page-cro for demo page, pricing page, customer case study pages
- **coordinator** (a-company): uses page-cro for portfolio landing page, inquiry form page, service offering pages

### Related Skills

- `copywriting` -- load before generating layout recommendations (messaging affects layout prioritization)
- `seo-audit` -- run after CRO optimization to ensure on-page SEO is maintained
- `company-operating-context` -- load before every analysis to match brand voice

## Reference Examples

See `skills/page-cro/CHANNEL_BOOTSTRAP.md` for company-specific deployment examples and trigger routing rules.

---

**Built:** 2026-04-25 by ASA  
**For:** Week 2 Marketing Skills Build  
**Status:** Ready for deployment


---

## See Also (Cross-References)

**Page conversion rate optimization:**
- [[skills/copywriting/SKILL.md]] -- copywriting patterns
- [[USER.md#His Companies (All 8)]] -- a-company/SER context
