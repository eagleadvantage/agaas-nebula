---
name: sales-enablement
description: >-
  Create sales collateral, competitive intelligence, and discovery frameworks for
  sales teams to close deals faster.
version: 1.0.0
author: ASA
trigger-phrases:
  - "create sales collateral for reps"
  - "build competitive intelligence brief"
  - "generate sales discovery script"
  - "write proposal template"
  - "create case study for sales use"
  - "sales training material"
  - "objection handling script"
  - "competitive comparison deck"
  - "sales battle card"
  - "enable sales team with materials"
---

# Sales Enablement Skill

Create sales collateral, competitive intelligence, and discovery frameworks for sales teams to close deals faster. This skill produces materials sales reps use during the sales cycle: decks, objection handlers, competitive briefs, case studies, and discovery scripts.

## What This Skill Owns Exclusively

- Sales collateral generation (pitch decks, one-pagers, email templates)
- Competitive intelligence briefs (competitor positioning, win/loss messaging)
- Discovery frameworks (sales rep interview scripts, qualification questions)
- Objection handling scripts and battle cards
- Case study writing for sales use (customer problem/solution/result format)
- Proposal templates and deal-closing messaging
- Sales training material (framework walkthroughs, role-play scenarios)

## What This Skill Does NOT Own

- Sales training delivery or facilitation (trainer/manager responsibility)
- CRM configuration or sales process design (ops responsibility)
- Deal analytics, win/loss analysis, or sales forecasting (agent/finance responsibility)
- Pricing strategy or discount authority (business/finance decision)
- Legal review of proposals, contracts, or liability language (legal counsel responsibility)

## How to Use This Skill

### Pattern: Pitch Deck (Sales-Focused)

**Input:** 
- Company and product/service
- Target buyer (ICP, role, pain point)
- Sales cycle stage (early awareness, mid-cycle evaluation, close)
- Key differentiator vs. competitors

**Output:** Slide outline + speaker notes + specific messaging per slide

**Deck Structure (10--12 slides for B2B SaaS):**

```bash
Slide 1: Hook / Problem Statement
- Lead with the buyer's pain, not your solution
- Example (Eagle Advantage): "Most contractors waste 60% of their lead budget chasing dead leads."
- Speaker note: Acknowledge their challenge directly. Set tone as "operator who gets it."

Slide 2: Impact / Opportunity
- Quantify the opportunity / cost of inaction
- Example: "$5K--$10K per rep per month in wasted lead spend = $50K--$100K company-wide"
- Specific to their scenario, not generic

Slide 3: How the Problem Manifests
- Paint a picture of their day-to-day pain
- Example: "Your reps spend 2 hours/day chasing leads that never convert"
- Use specifics (not "bad leads" -- "leads from form fills on 2am spam clicks")

Slide 4: Introduction to Solution
- Now introduce your product as the answer
- DO NOT describe every feature -- describe the outcome
- Example: "We score every lead in real-time so your reps call winners first"

Slide 5--6: How It Works (High-Level)
- Simple diagram or flow showing the mechanism
- Inputs (inbound leads) → Process (scoring algorithm) → Outputs (ranked queue)
- Keep technical details to minimum; focus on buyer benefit

Slide 7: Key Differentiators vs. Competitors
- 2--3 specific, defensible points vs. named competitors (if aggressive) or "generic alternatives"
- Example: "We integrate with Jobber/AccuLynx (you don't rebuild workflows). We use live storm data (not just historical)."
- DO NOT say "we're better" -- say "we do X, they do Y, here's why X matters for your case"

Slide 8: Proof / Results
- Customer case study in metric form: [Customer], [situation] → [our solution] → [results]
- Example: "[the-city Contractor], 12 reps, struggling with close rates → Used Eagle Advantage for 90 days → Close rate 18% → 32%, lead cost dropped 40%"
- Specific numbers > generic claims

Slide 9: Investment / Pricing
- If pricing is public, state it clearly
- If pricing is variable, show the model and typical customer investment
- Example: "Starts at $499/mo + $0.75 per lead scored. Typical customer: $1,200--$2,000/mo"

Slide 10: Implementation / Timeline
- "Here's what the first 30 days look like..."
- Reduce anxiety about switching/integration
- Example: "Day 1: Data connection (1 hour). Days 2--7: Tuning (we handle). Day 8+: You're live and scoring."

Slide 11: Call to Action / Next Steps
- Specific ask: "Let's run a 30-day pilot" not "Let's work together"
- Timeline: "Can we kick off by [date]?"
- Risk reversal: "Pilot is $99. No long-term commitment. If it works, we activate a paid plan."

Slide 12: Questions
- Open the floor
- Expect objections around: pricing, integration complexity, "does this work for my specific market," ROI timeline
```bash

**Speaker Notes Guidance:**
- For each slide, provide 2--3 bullet points of what the rep should emphasize
- Flag tricky questions (objections) the rep might face and how to handle them
- Example (Slide 8): "Anchor on the specific metrics. If they ask 'Is that typical?', respond: 'For contractors in your size band and market, this is our average result in 90 days. Larger shops see 35%+ close rates.'"

### Pattern: Competitive Intelligence Brief

**Input:**
- Company and product/service
- 2--3 named competitors (or "typical alternative")
- Target buyer and their likely comparison criteria

**Output:** Competitive brief for sales team (1--2 pages, printable battle card)

**Template:**

```bash
COMPETITIVE BRIEF: Eagle Advantage vs. [Competitor Name]

POSITIONING:
Eagle Advantage: Real-time lead scoring + routing for contracting contractors
                 (24-hour response, live storm data, Jobber integration)
[Competitor]:    Lead management / CRM alternative
                 (longer implementation, generic scoring, requires custom workflow)

BUYER COMPARISON MATRIX:

Criteria             | Eagle Advantage | [Competitor]     | Why It Matters for [ICP]
-----------------------------------------------------------------------------------
Implementation      | 24 hours        | 2--4 weeks        | Contractor wants scoring ASAP post-storm
Live data source    | Yes (NOAA+ICP)  | No (historical)  | Accuracy depends on real-time signals
Jobber integration  | Native          | Via Zapier       | Jobber users want plug-and-play
Cost per rep        | $100--200/mo     | $500--1000/mo     | High cost limits adoption to top reps
Scoring transparency| Visible model   | "Black box"      | Reps trust what they understand

WIN THEMES (What we emphasize):
1. "Speed to value": We score in 24 hours, they take 4 weeks
2. "Contractor-specific": Built by contracting contractors for contracting contractors
3. "Real data": Live storm + property data, not guesses from old records
4. "Cost-effective": Per-lead pricing means smaller teams can afford it

LOSS SCENARIOS (If they chose [Competitor]):
1. "They said [Competitor] integrates better with our CRM"
   → Response: "We integrate natively with Jobber/AccuLynx. [Competitor] uses Zapier. What's your workflow?"
2. "They said [Competitor] had better customer support"
   → Response: "We offer pilot support at no cost. Have you talked to our CSM during a pilot? Our responsiveness is different."
3. "They said [Competitor]'s AI is more advanced"
   → Response: "We don't compete on black-box AI. We compete on results: 18% → 32% close rates. That's what matters."

INTERNAL OBJECTION HANDLERS:
Q: "Why isn't our scoring as accurate as theirs?"
A: "We intentionally show you our methodology so you trust it. Their 'AI' is a black box. For contractors, transparency wins. Our average customer gets 32% close rates on high-scored leads."

Q: "Can we integrate [Competitor] instead?"
A: "You can try. Just know: implementation takes 4 weeks, integration costs $5K--$10K custom, and you'll need a dedicated person to manage mappings. We're 24 hours and $99 pilot."
```bash

### Pattern: Discovery Framework / Sales Script

**Input:**
- Company / solution
- Target buyer role
- Key pain points / qualification questions

**Output:** Sales rep interview script (open-ended questions to uncover pain and qualify)

**Framework (MEDDIC-style for SaaS):**

```bash
METRICS (Understand their current situation):
"How many reps are you running right now?"
"What's your average close rate on inbound leads?"
"What's your cost per booked appointment?"
→ Rep notes these down. These become the benchmark for the pilot.

ECONOMIC BUYER (Find decision-maker):
"Who would we need to involve to run a 30-day pilot?"
"Do you have budget for tools in your discretionary spend, or do we need CFO approval?"
→ Identify if [Contact] is gatekeeper or decision-maker

DECISION CRITERIA (Understand how they evaluate):
"If we could improve your close rate by 20%, what would that be worth to you?"
"What's your biggest pain with your current lead process?"
→ Anchor on specific metrics they care about (close rate, cost, speed)

DECISION PROCESS (Timeline and objections):
"What does your buying process look like for new tools?"
"When would you want to have this live if it worked?"
→ Flag objections early ("We need to test with 2 reps first" or "CFO wants 6-month ROI")

IDENTIFY PAIN (Root cause diagnosis):
"Tell me about your last bad lead. What made it bad?"
"How do your top reps differ from your average reps?"
→ Root cause is usually "lack of visibility on which leads are worth calling"

CHAMPION (Build internal advocate):
"If this worked for your team, would you pitch it to [CFO/Owner]?"
"Who would benefit most from better lead scoring?"
→ Find internal champion who will advocate post-pilot

NEXT STEPS:
"Based on what you've shared, a 30-day pilot makes sense. Can we get you started this week?"
[Share pilot agreement + calendar link]
```sql

### Pattern: Objection Handler / Battle Card

**Input:**
- Common objection from sales reps or prospects
- Company positioning and competitive context

**Output:** Battle card for sales rep (1-page objection handler with script)

**Template:**

```bash
OBJECTION: "This looks expensive"

Root cause: Prospect compares monthly cost ($500--$1,200) to their current alternative (free CRM or manual process)

THE TRAP: Discounting price immediately teaches them your value is low-cost

THE RESPONSE (3 steps):

Step 1: Acknowledge without defending
"I get it -- on the surface, $500/mo seems high if you're used to free tools."

Step 2: Reframe the comparison
"But think about it this way: you're paying ~$50--$100 per rep per month to double your close rate. 
What's a 20% improvement in conversion worth to your business?"

Step 3: Provide specific math
"If you're running 10 reps, each closing 5 deals/month at $15K each = $750K revenue.
A 20% lift in close rate = $150K additional revenue. You're paying $5K--$10K/mo for that lift.
ROI is 15--30x in the first 90 days."

THE CLOSE:
"Let's run a 30-day pilot at $99 so you can see the actual lift. Then we'll talk about investment."

IF THEY PUSH BACK ("Still seems high"):
"What would $150K of incremental revenue be worth to you? If this pilot proves we can deliver that, 
the $500/mo fee becomes obvious."

ESCALATION:
If they won't move past price objection:
- Offer 3-week pilot instead of 30 (cheaper, faster proof)
- Propose "pay for performance" option (flat fee only if lift > 15%)
- Escalate to [Manager] for discount authority (but don't discount without CFO approval)
```bash

### Pattern: Case Study for Sales Use

**Input:**
- Company / product
- Real customer example (or composite)
- Specific situation, solution, result

**Output:** 1--2 page case study optimized for sales use (problem/solution/results format)

**Structure:**

```bash
HEADLINE: [Customer name] increased close rates from 18% to 32% in 90 days using Eagle Advantage

SITUATION (The Challenge):
[Company] is a the-city-based contracting contractor with 12 crews. Post-storm, they receive 40--60 inbound 
leads per day via forms, calls, and door-knock follow-ups. Their problem: no visibility on which leads 
are worth calling first. Reps were spending 2 hours per day chasing leads that never closed. Result: 
18% overall close rate, wasting ~40% of lead spend.

SOLUTION (What We Did):
Implemented Eagle Advantage to score every inbound lead using:
- Property records (square footage, replacement cost estimate)
- Storm/weather track data (NOAA) to prioritize post-storm leads
- Permit history to identify recent construction activity
- Their own CRM signals (form behavior, call duration, etc.)

Within 3 days, reps were seeing a ranked queue of leads, with high-scored leads marked for priority. 
No workflow change needed -- integration with Jobber was native.

RESULTS (What Changed):
After 90 days:
- Close rate jumped from 18% to 32% (78% relative increase)
- Cost per booked appointment dropped from $180 to $98 (46% reduction)
- Reps reporting 50% less time wasted on unqualified leads
- Customer ROI: $200K+ in incremental revenue from improved close rate

QUOTE (From customer):
"Before Eagle Advantage, we had no way to know which leads were actually worth calling. We were 
throwing darts. Now our reps focus on the highest-probability opportunities first. It's like flipping 
a switch. The close rate improvement is real and fast." -- [Name], Owner

SALES USE:
- Share with prospects who ask "Is this typical?" (Yes, this is our average)
- Reference in close conversation: "Here's what another the-city contractor saw in 90 days..."
- Use metrics for ROI calculator conversation
```bash

## Known Gotchas

1. **Feature dump in pitch:** Decks that list 10 features kill deals. Instead: focus on 2--3 customer outcomes. Features support those outcomes, not the reverse.

2. **Generic competitive comparisons:** Saying "we're better" without specifics reads as marketing fluff. Always anchor on specific criteria the buyer cares about (implementation speed, cost, integration, transparency).

3. **Case study anonymity loss:** If the case study doesn't have customer permission to be named, anonymize it fully. "A the-city contractor" is fine; avoid hints that narrow it to one company.

4. **Objection handler that doesn't close:** Some battle cards answer the objection but never move back to closing. After you address the objection, always follow with "So, shall we proceed with [next step]?"

5. **Sales script that sounds scripted:** If the discovery script reads like a chatbot, reps won't use it. Write it in natural language, with "ah," "so," "got it" -- the way a human rep actually talks.

6. **ROI math that doesn't check out:** If you claim $150K uplift from a $500/mo tool, have the math ready. Prospect will ask: "How do you know we'll get a 20% lift?" Have a specific answer based on their situation.

7. **Proposal template with no legal review:** Never let sales use a proposal template that hasn't been reviewed by legal. Flag any pricing, liability, or warranty language to parent agent for counsel review.

## Cost Guardrails

- **LLM cost:** This skill uses high-tier model (sonnet or opus) for complex collateral generation (decks, case studies, scripts). Expect ~$0.30--$0.80 per collateral piece.
- **Research cost:** If generating competitive intelligence requires web research, budget ~$0.10--$0.30 per brief.

## Integration Points

### Company Context Trigger

Before generating sales enablement collateral, load company context to match voice and buyer context:

```bash
For Eagle Advantage: operator-to-operator voice, B2B contractor buyer context
For SER: confident/direct voice, homeowner buyer context
For a-company/SiteOS: sober/technical voice, clinical ops director context
```bash

### Deployment Triggers

- **ORCHESTRATOR** (Eagle Advantage): primary use case -- generates pitch decks, case studies, discovery scripts, competitive briefs for contractor outreach
- **OJU ASA** (SER): secondary use -- generates discovery scripts for service sales reps
- **ASA general:** generates sales collateral across all companies as needed

### Related Skills

- `copywriting` -- use for specific copy tightening within collateral
- `company-operating-context` -- load before every generation to match voice and buyer context
- `cold-email` -- cold email references sales collateral (demos, case studies); align messaging

## Reference Examples

See `skills/sales-enablement/CHANNEL_BOOTSTRAP.md` for company-specific deployment examples and trigger routing rules.

---

**Built:** 2026-04-25 by ASA  
**For:** Week 2 Marketing Skills Build  
**Status:** Ready for deployment


---

## See Also (Cross-References)

**Sales intelligence and enablement:**
- [[USER.md#His Companies (All 8)]] -- business context
- [[AGENTS.md#My Fleet]] -- OJU ASA (lead intelligence)
