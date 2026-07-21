---
name: cold-email
description: >-
  Generate personalized cold email sequences for B2B outreach with research,
  value layering, and objection handling.
version: 1.0.0
author: ASA
trigger-phrases:
  - "write cold email for outreach"
  - "generate email sequence for b2b sales"
  - "draft personalized cold emails"
  - "create email drip campaign"
  - "write follow-up email sequence"
  - "email template for contractor outreach"
  - "research-backed cold email sequence"
  - "generate sales email with personalization"
  - "write email that addresses objections"
  - "cold email for b2b lead generation"
---

# Cold Email Skill

Generate personalized cold email sequences for B2B outreach with research, value layering, and objection handling. This skill produces multi-email campaigns designed to warm leads, establish credibility, and move toward a defined close goal (call, demo, meeting).

## What This Skill Owns Exclusively

- Cold email sequence generation (3--5 email campaigns)
- Personalization hooks (research-backed context about target recipient)
- Email copy for specific sales motions (initial outreach, value layer, objection handling, soft close)
- Follow-up email templates (persistence without aggression)
- Objection-addressing email copy (specific to common buyer concerns)
- Email copy that matches company voice and positioning

## What This Skill Does NOT Own

- Email list building or lead sourcing (use web search, LinkedIn research tools, etc.)
- Email deliverability setup (SPF, DKIM, DMARC, domain reputation) -- flag to agent
- Email platform configuration (Mailchimp, HubSpot, Apollo, etc.)
- Open rate, click-through rate, or conversion analytics (agent responsibility)
- Legal compliance (CAN-SPAM, GDPR, unsubscribe requirements) -- flag to parent agent

## How to Use This Skill

### Pattern: B2B Cold Email Sequence

**Input:** 
- Company (SER, Eagle Advantage, etc.)
- Target recipient role (contracting contractor owner, clinical research ops director)
- Primary goal (schedule call, demo, pilot agreement)
- Specific pain point / objection you expect
- Optional: company/person-specific research context

**Output:** 3--5 email sequence (initial outreach → value → objection → close → follow-up)

**Sequence Structure:**

```bash
Email 1 (Initial Outreach):
- Subject line: Specific personalization OR mutual connection OR unexpected insight
- Body: 1 short paragraph (3--4 sentences max)
  - Personalization: why you're reaching out (specific, not generic)
  - One specific benefit (not "we're great" -- something concrete)
  - No ask yet (just "would be interesting to chat" or "thought you'd find X valuable")
- Tone: Casual, warm, respectful of time
- Length: 4--7 sentences total

Email 2 (Value Layer / Proof):
- Subject line: Builds on Email 1 (often "Re: {Email1Subject}" to thread)
- Body: Introduce specific proof (case study, stat, or example)
  - 1--2 paragraphs
  - Number/proof (e.g., "Contractors using our tool close 18% → 35%" not "better results")
  - Implicit ask (link to case study, demo, etc.)
  - No hard close yet
- Tone: Helpful, specific, credible

Email 3 (Objection Handling):
- Subject line: Addresses likely objection ("Re: Does this work for small teams?" or similar)
- Body: Handle top objection directly
  - Acknowledge concern ("I know you're probably thinking...")
  - Provide specific answer (2--3 sentences)
  - Reframe as non-objection ("This is exactly why we designed X feature...")
- Tone: Empathetic, helpful

Email 4 (Soft Close):
- Subject line: Simple, action-focused ("Ready for a quick call?")
- Body: Specific CTA
  - Repeat benefit (1 sentence reminder of why this matters)
  - Specific next step (link to calendar, or "Can you do Tues/Wed?")
  - Soft timeline/scarcity ("I can reserve a spot for you this week")
  - No pressure if they don't respond
- Tone: Confident, respectful

Email 5 (Follow-up):
- Subject line: Final touch, light scarcity ("Last shot at [benefit]")
- Body: One last value reminder + exit gracefully
  - Mention previous emails ("You've probably seen a few notes from me...")
  - Acknowledge they may be busy or not interested
  - Leave door open ("If circumstances change...")
  - No hard sell
- Tone: Graceful, understanding, respectful

Timing: Email 1 → +2 days → Email 2 → +3 days → Email 3 → +2 days → Email 4 → +5 days → Email 5
```bash

### Pattern: Eagle Advantage (B2B SaaS) Cold Email Example

**Target:** contracting contractor owner, 5--15 reps, the-city market  
**Goal:** Book 30-min pilot demo  
**Pain:** "Losing leads to competitors, close rate dropping"

```bash
EMAIL 1 (Day 1):
Subject: Your best reps are probably chasing dead leads

Hi [Name],

I saw you've been growing your crew in the [Market] area. Congrats on the expansion.

Most contracting shops with 8--12 reps are losing 60% of their lead budget to bad leads.
Not your fault -- you've just got no visibility on who to call first.

We solve that. Might be worth a quick conversation.

--Mido

---

EMAIL 2 (Day 3):
Subject: Re: Your best reps

Here's what happened with a the-city contractor we worked with:

**Before:** Close rate 18%, cost per booked job = $180/lead
**After (90 days):** Close rate 32%, cost per booked job = $98/lead

They're using Eagle Advantage to score every inbound (form, call, door-knock) in real-time
and route winners to their best reps first.

Pilot is 30 days, no commitment. I can show you the dashboard and your scoring potential
in 20 minutes.

--Mido

[Link to calendar]

---

EMAIL 3 (Day 6):
Subject: Re: Your best reps -- "Will this work for my team?"

I know what you're probably thinking: "Will your scoring work for my specific market/workflow?"

It does. We've built Eagle Advantage for contracting contractors specifically. We integrate with
Jobber, AccuLynx, and CompanyCam -- the tools you're already using.

Your reps don't have to change anything. The algorithm just tells them who to call first.

--Mido

---

EMAIL 4 (Day 8):
Subject: Ready for a quick call?

[Name],

Your close rate could jump 18% → 32% in 90 days. That's real money on the table.

I can walk you through your potential in 20 minutes. Can you do Tuesday or Wednesday this week?

--Mido

[Book here]

---

EMAIL 5 (Day 13):
Subject: Last chance -- [Name]

I've sent a few notes your way about Eagle Advantage. You're probably busy or not interested --
totally understand.

If you ever want to see your lead-scoring potential without commitment, the door's open.

Good luck with the crew expansion.

--Mido
```bash

### Pattern: Research-Backed Personalization

**Input:** Target recipient name/company + brief role description

**Output:** Personalization hook for Email 1 (specific, not generic)

**Good examples:**
- "Saw you just hired a third crew for the north side of the-city"
- "Noticed SER is running promotions on their Google Business Profile"
- "Came across your recent LinkedIn post about Q2 hiring challenges"

**Bad examples:**
- "I've been following your company and thought you'd be a great fit for our service" (generic)
- "I saw you're in the contracting space" (obvious, not specific to them)

**Research approach:**
1. **LinkedIn:** Check recent posts, job changes, hiring announcements
2. **Google Business:** Review recent photos, posts, customer reviews (spot recent projects)
3. **News/press:** Check if they've been in local biz journals or trade pubs
4. **Website:** Look for recent case studies, blog posts, expansion announcements
5. **Social:** Facebook, Instagram for recent content (business posts, team announcements)

### Pattern: Objection-Specific Email

**Input:** Likely buyer objection + company positioning

**Output:** Email 3 that addresses concern without being defensive

**Framework:**

```bash
Subject: Directly acknowledge the objection

Hi [Name],

You're probably wondering: [Objection in their voice]

Here's the truth: [Direct answer, 2--3 sentences, specific to their concern]

This is exactly why we designed [Specific feature/approach]. [Proof or example that reframes objection as strength]

--Mido
```bash

**Example (common objections):**

Objection: "Is your scoring accurate? Or is it just ML hype?"
Answer: "We use property data (public records), permit history, storm tracking (NOAA), and your own CRM signals. Not a black box. Our average customer sees 32% close rates on high-scored leads vs. 15% on unscored. That proof."

Objection: "This looks expensive."
Answer: "Starter tier is $499/mo + $0.75 per lead scored. For a 10-rep shop, that's roughly $50/month total if you're scoring 500 leads/month. Paying $50/month to double your close rate is the opposite of expensive."

Objection: "We don't have budget this quarter."
Answer: "Totally fair. Pilot is $99/month for 30 days. No contract. You get to see exactly what your lift looks like. If it works, roll into a paid plan in Q3. If not, walk away clean."

## Known Gotchas

1. **Email sequence timing:** Sending all 5 emails in one day reads as spam. Space them 2--5 days apart. Cold email is a drip, not a fire hose.

2. **Personalization theater:** Mentioning their company name in Email 1 is not personalization. Real personalization = specific research (hiring announcement, recent post, market-specific context). Generic personalization (company name + role) actually hurts because it signals mass email.

3. **Length creep:** Long emails kill open rates. Email 1 should be under 50 words. Emails 2--4 can expand to 100--150 words max. If you're writing 3-paragraph emails, you're too verbose.

4. **Hard sell too early:** Email 1--2 should not ask for a meeting. Email 3 can introduce the ask indirectly ("would be worth a quick call"). Email 4 is soft close. Email 5 is graceful exit.

5. **Generic value prop:** "We help contractors close more deals" means nothing. Instead: "Contractors using our tool jumped from 18% to 32% close rate in 90 days." Numbers > adjectives.

6. **List fatigue:** If you send 5 emails and get no response, don't add a 6th. You've reached saturation. Move on or switch channels (LinkedIn, phone).

7. **Company voice loss:** Eagle Advantage emails must sound like Mido (operator, confident, no buzzwords). a-company emails must sound like Annabel (warm, thoughtful, no hard sell). Match company voice, not generic "sales email" voice.

8. **Legal/compliance:** CAN-SPAM requires (a) unsubscribe link, (b) physical address, (c) honest subject line. GDPR requires explicit consent in EU markets. Flag legal review to parent agent before sending at scale.

## Cost Guardrails

- **LLM cost:** This skill uses medium-tier model (sonnet or gpt-4) for sequence generation. Expect ~$0.10--$0.30 per sequence (3--5 emails).
- **Research cost:** If you're pulling company context via web search before generating emails, that's additional cost (exa or firecrawl). Budget ~$0.05--$0.20 per research-backed sequence.

## Integration Points

### Company Context Trigger

Before generating cold email, load company context to match voice and positioning:

```bash
For Eagle Advantage: use operator-to-operator voice + contractor ICP context
For SER (if selling): use confident/neighborly voice + homeowner context (rare for SER outreach)
For a-company/SiteOS: use sober/technical voice + clinical research context
For a-company: use warm/thoughtful voice (likely inbound only, not cold outreach)
```bash

### Deployment Triggers

- **ORCHESTRATOR** (Eagle Advantage): generates cold email sequences for contractor outreach (primary use case)
- **OJU ASA** (SER): generates email templates for partnership/referral outreach (secondary use)
- **ASA general:** generates cold email for new business development across all companies

### Related Skills

- `company-operating-context` -- load before generating to match voice and buyer context
- `copywriting` -- if individual email copy needs tightening, route to copywriting skill
- `sales-enablement` -- after cold email sequence is written, use to build sales collateral referenced in emails

## Reference Examples

See `skills/cold-email/CHANNEL_BOOTSTRAP.md` for company-specific deployment examples and trigger routing rules.

---

**Built:** 2026-04-25 by ASA  
**For:** Week 2 Marketing Skills Build  
**Status:** Ready for deployment


---

## See Also (Cross-References)

**Cold outreach and copywriting:**
- [[skills/copywriting/SKILL.md]] -- copywriting patterns
- [[SOUL.md#Vibe]] -- voice and communication style
