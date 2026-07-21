# Argumentation Schemes for Software & Product Decisions

This reference is grounded in Douglas Walton's *Argumentation Schemes for Presumptive Reasoning*. It adapts his taxonomy of argumentation schemes into a practical framework for evaluating software architecture, product requirements, and UX design decisions.

An argumentation scheme is a pattern of presumptive reasoning. Unlike formal deductive logic, presumptive reasoning is defeasible—it holds true *unless* defeated by new evidence or by failing to answer its associated **Critical Questions**.

When evaluating a decision, identify the scheme being used and ask the corresponding Critical Questions. If the questions cannot be answered satisfactorily, the argument is weak or fallacious.

## 1. Argument from Expert Opinion

**Structure:**
- Source E is an expert in domain D.
- E asserts that proposition A is true.
- A is within domain D.
- Therefore, A may plausibly be taken to be true.

**Software/UX Example:**
"Martin Fowler says we should use event-driven architecture for this type of system, so we should."

**Critical Questions:**
1. **Expertise Question:** Is E genuinely an expert in this specific domain?
2. **Field Question:** Is A actually within E's field of expertise?
3. **Opinion Question:** Did E actually assert A, or is it a misinterpretation/misquote?
4. **Trustworthiness Question:** Is E personally reliable and unbiased in this context?
5. **Consistency Question:** Is A consistent with what other experts in the field assert?
6. **Backup Evidence Question:** Is E's assertion based on evidence that can be reviewed?

## 2. Argument from Analogy

**Structure:**
- Case C1 is similar to Case C2.
- Proposition A is true (or false) in Case C1.
- Therefore, proposition A is true (or false) in Case C2.

**Software/UX Example:**
"Building this feature is just like building the login page; it should only take two days."

**Critical Questions:**
1. **Similarity Question:** Are C1 and C2 similar in the respects that are relevant to the truth of A?
2. **Difference Question:** Are there significant differences between C1 and C2 that would make A false in C2?
3. **Truth Question:** Is A actually true in C1?
4. **Counter-Analogy Question:** Is there another case C3 that is also similar to C2, but where A is false?

## 3. Argument from Consequences (Pragmatic Argument)

**Structure:**
- If action A is brought about, good (or bad) consequences will plausibly occur.
- Therefore, A should (or should not) be brought about.

**Software/UX Example:**
"If we migrate to GraphQL, our API response times will improve, so we should migrate."

**Critical Questions:**
1. **Likelihood Question:** How likely is it that the cited consequences will actually occur?
2. **Evidence Question:** What evidence supports the claim that A causes these consequences?
3. **Alternative Question:** Are there other ways to achieve the good consequences (or avoid the bad ones) that are easier or less risky?
4. **Side Effects Question:** Will bringing about A also cause other consequences that outweigh the cited ones?

## 4. Argument from Sign

**Structure:**
- A is true in this situation.
- Event B is generally indicated as true when its sign, A, is true.
- Therefore, B is true in this situation.

**Software/UX Example:**
"The CPU utilization is at 99% (Sign A). Therefore, we are under a DDoS attack (Event B)."

**Critical Questions:**
1. **Strength Question:** What is the strength of the correlation between the sign A and event B?
2. **Alternative Cause Question:** Are there other events besides B that could also cause sign A? (e.g., a runaway background job).

## 5. Argument from Commitment

**Structure:**
- Person P is committed to proposition A (e.g., by past statements or actions).
- Therefore, P should accept proposition A now.

**Software/UX Example:**
"You agreed last month that performance is our top priority, so you must approve this database refactor."

**Critical Questions:**
1. **Evidence Question:** Did P actually commit to A?
2. **Context Question:** Has the context changed significantly since P committed to A?
3. **Conflict Question:** Does A conflict with other, higher-priority commitments P has made?

## 6. Argument from Popular Practice (Bandwagon)

**Structure:**
- A large majority of people (or companies) accept A as true or do action A.
- Therefore, A is true or action A is the right thing to do.

**Software/UX Example:**
"Every major SaaS app uses a left-hand navigation sidebar, so we should too."

**Critical Questions:**
1. **Relevance Question:** Is the popularity of A relevant to its truth or effectiveness in our specific context?
2. **Expertise Question:** Does the majority have the expertise or information necessary to make a good decision about A?
3. **Alternative Question:** Is there a better alternative that the majority is ignoring due to inertia or lack of awareness?

## 7. Argument from Sunk Costs

**Structure:**
- We have already invested significant resources (time, money, effort) into project/action A.
- Therefore, we should continue with project/action A.

**Software/UX Example:**
"We've spent three sprints building this custom state management library; we can't just throw it away and use Redux now."

**Critical Questions:**
1. **Future Value Question:** Will continuing with A produce more future value than switching to an alternative, ignoring past investments?
2. **Recovery Question:** Can any of the invested resources be recovered or repurposed if we abandon A?
3. **Opportunity Cost Question:** What are we giving up by continuing to invest in A?

---
Part of: [[skills/socratic-reasoner/SKILL.md]]
