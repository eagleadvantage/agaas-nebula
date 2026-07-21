---
name: seo-audit
description: >-
  Audit landing pages and content for technical SEO, keyword opportunity, and
  on-page optimization recommendations.
version: 1.0.0
author: ASA
trigger-phrases:
  - "audit page for seo"
  - "seo recommendations for landing page"
  - "keyword research and optimization"
  - "on-page seo checklist"
  - "technical seo issues"
  - "improve search visibility"
  - "seo gap analysis"
  - "page title and meta description optimization"
  - "internal link structure audit"
  - "seo competitive analysis"
---

# SEO Audit Skill

Audit landing pages and content for technical SEO, keyword opportunity, and on-page optimization recommendations. This skill identifies SEO gaps and provides specific, actionable recommendations for improving search visibility.

## What This Skill Owns Exclusively

- On-page SEO audit (title tags, meta descriptions, header hierarchy, keyword density)
- Keyword research and opportunity identification (search volume, difficulty, intent match)
- Technical SEO recommendations (site structure, canonicals, robots.txt, schema markup)
- Internal link structure analysis (linking strategy, anchor text optimization)
- SEO competitive analysis (analyzing what top-ranking competitors do)
- Page speed / performance recommendations (Core Web Vitals relevance)
- Content gap analysis (topics competitors rank for that you don't)

## What This Skill Does NOT Own

- Link building or backlink strategy (separate domain expertise)
- Content writing (handled by copywriting skill)
- Technical implementation (engineering responsibility)
- Analytics setup or ranking tracking (ops/marketing responsibility)
- SEO tool configuration (SEMrush, Ahrefs, Google Search Console setup)

## How to Use This Skill

### Pattern: On-Page SEO Audit

**Input:** Page URL OR page content + target keyword + company context

**Output:** Audit report with 5--10 on-page SEO recommendations, prioritized by impact

**Audit Checklist:**

```bash
TITLE TAG:
✅ Includes primary keyword (first 1--2 words if possible)
✅ Length: 50--60 characters (fits in SERP without truncation)
✅ Includes brand name or modifier (optional but common)
✅ Compels click (benefit-focused, not keyword-stuffed)

Example:
❌ BAD: "Roof Repair contracting Services the-city TX Contractor | SER"
✅ GOOD: "Storm Damage Roof Repair -- the-city, TX | SER"
  (Primary keyword + geographic modifier + benefit + brand)

META DESCRIPTION:
✅ Includes primary keyword (1--2 times maximum)
✅ Length: 150--160 characters (fits in SERP without truncation)
✅ Calls out unique value ("Insurance claims assistance" not "We fix roofs")
✅ Includes CTA or benefit ("Schedule free inspection" not just description)

Example:
❌ BAD: "Acme Co is a contracting company that does contracting services in the-city Texas."
✅ GOOD: "24-hour storm damage inspections. Licensed, insured, GAF Master Elite. Free estimates & insurance claims assistance. Schedule now."

H1 (Page Title / Hero Headline):
✅ Exactly ONE H1 per page
✅ Includes primary keyword (natural, not forced)
✅ Benefit-focused, not just keyword repetition
✅ Matches or closely aligns with page title tag

Example:
✅ "24-Hour Storm Damage Roof Inspection -- SER the-city"

H2 / H3 HIERARCHY:
✅ Logical nesting (no H3 before H2)
✅ Each section has H2 or H3 that describes content below
✅ Secondary keywords in H2/H3 where relevant (don't force)
✅ Not keyword-stuffed (1 keyword per heading max)

Example structure:
H1: "24-Hour Storm Damage Roof Inspection -- SER the-city"
  H2: "Why Choose SER for Storm Damage"
    H3: "Licensed, Bonded, and GAF Master Elite Certified"
    H3: "24-Hour Response & Insurance Claim Assistance"
  H2: "How Our Roof Inspection Process Works"
  H2: "Free Estimate & No-Obligation Service"

KEYWORD DENSITY:
✅ Primary keyword in: title tag, meta description, H1, first 100 words, and 2--3 times in body
✅ Do NOT exceed 2% keyword density (reads as spam)
✅ Use related keywords and synonyms to avoid repetition

Example:
"Storm damage roof inspection" = primary keyword
Related keywords in body: "roof damage inspection," "weather damage assessment," "storm roof repair"

BODY CONTENT:
✅ Minimum 300 words (ideally 500+ for competitive topics)
✅ Primary keyword in first paragraph (within first 100 words)
✅ Content answers searcher intent (what does "storm damage inspection" mean to someone searching?)
✅ Links to related pages internally (2--4 internal links)
✅ No keyword stuffing or awkward phrasing

IMAGES & ALT TEXT:
✅ Each important image has descriptive alt text
✅ Alt text includes relevant keyword if natural (don't force)
✅ Format: descriptive phrase, not keyword spam

Example:
❌ "contractor contractor storm damage"
✅ "weather damage on roof with missing shingles"

INTERNAL LINKS:
✅ Link to related pages (FAQ, service pages, blog)
✅ Anchor text is descriptive ("Learn about our warranty" not "click here")
✅ 2--4 internal links per page (not excessive)

Example:
"Our [10-year labor warranty](warranty-page-url) covers all work performed..."

SCHEMA MARKUP:
✅ For services: LocalBusiness or Service schema with:
   - Name, description, address, phone, rating
✅ For reviews: Review/AggregateRating schema if you have reviews
✅ For FAQs: FAQPage schema if page has Q&A

Example (LocalBusiness):
{
  "@context": "https://schema.org",
  "@type": "LocalBusiness",
  "name": "Acme Co",
  "address": {"@type": "PostalAddress", "streetAddress": "...", "addressLocality": "the-city", ...},
  "telephone": "+1...",
  "priceRange": "$$",
  "areaServed": ["the-city, TX", "..."]
}

MOBILE OPTIMIZATION:
✅ Page is readable on mobile (no text overlapping, buttons are clickable)
✅ CTA is visible above fold on mobile
✅ Form fields are appropriately sized for touch
```text

**Priority-ordered recommendations:**

```bash
PRIORITY 1 (High impact, quick wins):
- [ ] Title tag: includes primary keyword, 50--60 chars, includes benefit
- [ ] Meta description: includes keyword, 150--160 chars, includes CTA
- [ ] H1: singular, includes primary keyword, benefit-focused
- [ ] First 100 words: includes primary keyword + clear intent answer
- [ ] Internal links: 2--4 links to related pages, descriptive anchor text

PRIORITY 2 (Medium impact, medium effort):
- [ ] H2/H3 structure: logical nesting, secondary keywords where natural
- [ ] Body content: 500+ words, keyword density 1--2%, reads naturally
- [ ] Image alt text: descriptive, includes keyword if natural
- [ ] Schema markup: LocalBusiness or Service schema present
- [ ] Content structure: clear sections answering searcher questions

PRIORITY 3 (Lower impact, implementation):
- [ ] Page speed: Core Web Vitals passing (LCP, FID, CLS)
- [ ] Mobile responsiveness: CTA visible, form usable on mobile
- [ ] Canonicals: self-referential canonical present (if multiple URLs exist)
- [ ] robots.txt: page not disallowed, important pages not noindexed
- [ ] Structured data: Review, FAQ, or breadcrumb schema if applicable
```bash

### Pattern: Keyword Research & Opportunity

**Input:** Topic / service + target audience + company context

**Output:** Keyword opportunities ranked by search volume, difficulty, and relevance

**Framework:**

```bash
PRIMARY KEYWORD (Head Term):
[Keyword]: "storm damage roof repair"
- Search volume: 1,200/month (US)
- Keyword difficulty: 35 (medium)
- Search intent: transactional (person looking to hire, not educate)
- Commercial value: HIGH (high purchase intent)
- Current ranking: N/A (not ranked yet)
- Recommendation: Build main landing page around this

SECONDARY KEYWORDS (Modifiers):
1. "storm damage roof repair the-city" 
   - Volume: 400/month | Difficulty: 15 | Intent: local transactional
   - Value: VERY HIGH (local intent, high conversion)
   - Recommendation: Location-specific subpage or H2 section

2. "weather damage roof inspection"
   - Volume: 300/month | Difficulty: 25 | Intent: informational → transactional
   - Value: HIGH (person evaluating, not yet decided on contractor)
   - Recommendation: H2 section explaining what inspection includes

3. "how much does roof replacement cost"
   - Volume: 2,400/month | Difficulty: 45 | Intent: informational
   - Value: MEDIUM (early-stage searcher, not immediately buying)
   - Recommendation: Blog post linking to main landing page

4. "roof repair vs replacement"
   - Volume: 500/month | Difficulty: 40 | Intent: comparison/education
   - Value: MEDIUM (helps qualification, not direct conversion)
   - Recommendation: FAQ section or blog post

LONG-TAIL KEYWORDS (3--4 words, low volume, high conversion):
1. "emergency roof repair near me"
   - Volume: 100/month | Difficulty: 10 | Intent: urgent need
   - Value: VERY HIGH (immediate pain, ready to buy)
   - Recommendation: Specific landing page with fast response promise

2. "roof damage claim assistance the-city"
   - Volume: 50/month | Difficulty: 5 | Intent: specific pain point
   - Value: HIGH (niche, highly motivated)
   - Recommendation: Dedicated FAQ page or service page section

KEYWORD STRATEGY (Ranked by priority):
Tier 1 (Build landing pages around these):
- storm damage roof repair
- storm damage roof repair the-city
- emergency roof repair near me

Tier 2 (Secondary content / blog):
- how much does roof replacement cost
- roof repair vs replacement
- insurance claim assistance contracting

Tier 3 (FAQ / Deep-dive pages):
- what does homeowners insurance cover roof
- how long does roof repair take
- best shingles for the-city climate

CONTENT GAP ANALYSIS (What competitors rank for that we don't):
SER currently targets "storm damage" keywords.
Competitors (e.g., GAF, local contractors) rank for:
- "Roof warranty types" (informational, builds trust)
- "Roof maintenance checklist" (educational, retention)
- "Signs your roof needs replacement" (awareness, early-stage lead gen)

Recommendation: Create 2--3 blog posts around these gaps to expand content surface area.
```bash

### Pattern: Technical SEO Audit

**Input:** Site URL + scope (full site or single page)

**Output:** Technical SEO audit report with prioritized fixes

**Checklist:**

```bash
CRAWLABILITY:
✅ robots.txt allows Googlebot to crawl important pages
✅ No important pages are noindexed (check X-Robots-Tag header + robots meta)
✅ No 404 errors on internal links (broken links = crawl waste)
✅ Sitemap.xml exists and is submitted to Google Search Console
✅ No redirect chains (A → B → C should be A → C)

INDEXATION:
✅ Important pages have canonical tags (self-referential canonical)
✅ No duplicate content issues (same content on multiple URLs)
✅ Mobile version is canonical (if mobile/desktop split)
✅ HTTPS only (no mixed content warnings)

SPEED / PERFORMANCE:
✅ Core Web Vitals passing (LCP < 2.5s, FID < 100ms, CLS < 0.1)
✅ Images optimized (WebP format, lazy loading)
✅ CSS/JS minified and deferred where possible
✅ Third-party scripts (ads, analytics, fonts) not blocking render

SECURITY:
✅ HTTPS enabled, valid SSL certificate
✅ No insecure content warnings
✅ CSP (Content Security Policy) headers set if sensitive content

MOBILE:
✅ Viewport meta tag present
✅ Mobile-friendly layout (responsive design)
✅ No horizontal scrolling or oversized content
✅ Buttons/CTAs sized appropriately for touch (48px minimum)

SITE STRUCTURE:
✅ Logical hierarchy (Home → Category → Specific Page)
✅ 3-click rule: any important page reachable in ≤ 3 clicks from home
✅ Breadcrumb navigation present (helps crawling + UX)
✅ No orphaned pages (all pages linked from somewhere)

CONVERSIONS:
✅ Conversion tracking pixel (GA4 or Tag Manager) installed
✅ Form tracking configured (if forms are on-page)
✅ Click tracking on CTAs (important buttons tracked)
✅ Goal funnels defined (landing page → CTA → thank you)
```text

### Pattern: Competitive SEO Analysis

**Input:** Your page / topic + 3--5 competitor URLs ranked for the same keyword

**Output:** Competitive analysis showing what top rankers do (length, keywords, links, structure)

**Template:**

```bash
KEYWORD: "Storm damage roof inspection"

RANKING SNAPSHOT (Top 3 results):
1. competitor-a.com/roof-inspection (Domain Authority: 45, Pages linking: 120)
2. competitor-b.com/storm-damage-repair (DA: 38, Pages linking: 85)
3. local-contractor.com/weather-damage-inspection (DA: 22, Pages linking: 15)

CONTENT COMPARISON:

Competitor A:
- Word count: 1,200 words
- H1 + 3 H2s + 8 H3s
- Includes: video, 5+ images, customer testimonials
- Internal links: 6 links to related pages
- Keyword mentions: "roof inspection" (8x), "storm damage" (5x), "weather" (3x)
- Primary focus: education + trust-building

Competitor B:
- Word count: 800 words
- H1 + 2 H2s + 4 H3s
- Includes: 3 images, no video
- Internal links: 4 links
- Keyword mentions: "roof inspection" (6x), "weather damage" (4x)
- Primary focus: urgency ("24-hour service") + CTA-heavy

OUR PAGE:
- Word count: 400 words ⚠️ (below competitors)
- H1 + 1 H2 ⚠️ (sparse structure)
- Includes: 2 images, no video
- Internal links: 1 link ⚠️ (minimal internal linking)
- Keyword mentions: "roof inspection" (2x), no "weather" mention ⚠️
- Primary focus: CTA only (missing education/trust)

RECOMMENDATIONS:
1. PRIORITY 1: Expand content to 800--1,000 words (Competitor B length minimum)
   - Add section: "What Our Roof Inspection Includes" (detail the process)
   - Add section: "Why Professional Inspection Matters" (educate, reduce anxiety)
   - Add section: "Insurance Claim Process" (address buyer concern)

2. PRIORITY 2: Improve structure
   - Add 2 more H2s and 3--4 H3s to match structure of Competitor A
   - Reorganize to: [Intro] → [What to expect] → [Why SER] → [Insurance help] → [CTA]

3. PRIORITY 3: Add multimedia
   - Add 1 video (embedded or link) showing inspection process
   - Add 3--4 more images (before/after damage, inspection team, etc.)

4. PRIORITY 4: Expand internal linking
   - Link to FAQ page ("Common roof damage questions")
   - Link to warranty page ("Our 10-year labor warranty")
   - Link to insurance guide ("How to file a roof claim")

EXPECTED IMPACT:
- Implement Recommendations 1--2: Likely improves ranking from unranked → position 5--7 in 4--8 weeks
- Implement Recommendations 3--4: Could push to position 3--5 in 8--12 weeks
- Link building (not covered here) would accelerate ranking further
```bash

## Known Gotchas

1. **Keyword stuffing = penalties:** Using primary keyword 10+ times on a 300-word page reads as spam. 1--2% density is natural; anything higher triggers manual review risk.

2. **Title tag keyword positioning:** Don't lead with keyword if it kills CTR. "Storm Damage Roof Repair -- the-city, TX" outperforms "Roof Repair Storm Damage -- the-city." First position keyword helps ranking slightly, but CTR trumps ranking.

3. **Meta description doesn't directly impact ranking:** But it impacts CTR. A compelling meta description lifts CTR 5--15%, which signals page quality to Google. So meta matters indirectly.

4. **Schema markup is not a ranking factor (yet):** Don't expect schema alone to move the needle. Schema helps Google understand page content and can enable rich snippets, but it's not a direct ranking signal. Implement it for future-pcontracting, not as a quick win.

5. **One-page optimization ≠ ranking:** Even a perfect on-page SEO audit won't rank #1 without backlinks, brand signals, and time. This skill handles on-page only. Link building and trust signals come from elsewhere.

6. **Keyword difficulty estimates vary:** Tools like SEMrush, Ahrefs, and Moz rank difficulty 0--100. These are ML estimates, not gospel. A keyword with "high difficulty" in one tool might be achievable in your context. Use estimates as guidance, not absolute.

7. **Mobile-first indexing changed priorities:** Google now crawls/indexes mobile version first. If mobile version is missing content from desktop, that content won't be indexed. Audit mobile version equally.

8. **Geographic modifiers matter for local:** "Roof repair" (1,200/month, difficulty 60) is much harder than "roof repair the-city" (400/month, difficulty 15). Geographic modifiers lower difficulty significantly. Lead with location-specific keywords for local service businesses.

## Cost Guardrails

- **LLM cost:** This skill uses medium-tier model (sonnet) for audit analysis and recommendations. Expect ~$0.10--$0.30 per full-page audit.
- **Tool cost:** If you're using SEMrush, Ahrefs, or other SEO tools to gather competitive data, that's separate cost (agent responsibility). Skill is analysis + recommendations, not tool subscription.

## Integration Points

### Company Context Trigger

Before auditing a page, load company context to understand business goals:

```text
For SER: local services business, keyword focus = location + service type
For Eagle Advantage: B2B SaaS, keyword focus = pain points + competitor comparison keywords
For a-company/SiteOS: compliance-heavy business, keyword focus = trust + regulatory keywords
For a-company: luxury design, keyword focus = brand + portfolio keywords
```bash

### Deployment Triggers

- **OJU ASA** (SER): audit landing pages for local contracting keywords, storm response pages
- **ORCHESTRATOR** (Eagle Advantage): audit pricing pages, demo pages, customer case study pages
- **coordinator** (a-company): audit portfolio pages, service pages, blog content for design-related keywords
- **ASA general:** runs SEO audits across all companies as needed

### Related Skills

- `copywriting` -- after SEO audit, route to copywriting for keyword-optimized copy
- `page-cro` -- SEO and CRO work together (keyword focus + conversion focus)
- `company-operating-context` -- load before audit to understand company goals

## Reference Examples

See `skills/seo-audit/CHANNEL_BOOTSTRAP.md` for company-specific deployment examples and trigger routing rules.

---

**Built:** 2026-04-25 by ASA  
**For:** Week 2 Marketing Skills Build  
**Status:** Ready for deployment


---

## See Also (Cross-References)

**SEO optimization and auditing:**
- [[USER.md#His Companies (All 8)]] -- a-company contracting / SER context
- [[AGENTS.md#My Fleet]] -- OJU ASA (market intelligence)
