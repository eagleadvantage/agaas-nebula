# Logical Fallacy Taxonomy

This taxonomy is grounded in T. Edward Damer's *Attacking Faulty Reasoning* and the standard formal/informal fallacy classifications. It is designed for systematic detection of logical errors in software requirements, architecture decisions, and UX design.

## 1. Formal Fallacies (Structural Errors)

These fallacies occur when the logical structure of the argument is invalid, regardless of the content.

| Fallacy | Definition | Software/UX Example | Socratic Counter-Question |
|---|---|---|---|
| **Affirming the Consequent** | If A then B. B is true. Therefore A is true. | "If the new UI is good, conversion goes up. Conversion went up. Therefore the new UI is good." (Ignores seasonality or marketing spend). | "What other factors could have caused this outcome?" |
| **Denying the Antecedent** | If A then B. A is false. Therefore B is false. | "If we use microservices, the app will scale. We aren't using microservices. Therefore the app won't scale." | "Are there other ways to achieve this goal without that specific condition?" |
| **Base Rate Fallacy** | Ignoring the base rate of an event in favor of specific information. | "90% of users who clicked this button bought the product. We must make the button bigger!" (Ignores that only 1% of users ever see the button). | "What is the absolute number of users affected, not just the percentage?" |

## 2. Fallacies of Relevance

These fallacies introduce premises that are logically irrelevant to the conclusion.

| Fallacy | Definition | Software/UX Example | Socratic Counter-Question |
|---|---|---|---|
| **Ad Hominem** | Attacking the person making the argument rather than the argument itself. | "We shouldn't use that library because the author is arrogant on Twitter." | "How does the author's behavior affect the technical merits of the library?" |
| **Appeal to Authority** | Accepting a claim solely because an authority figure endorses it. | "Google uses a monorepo, so we should use a monorepo." | "Does our context match the authority's context?" |
| **Bandwagon (Ad Populum)** | Believing something is true or good because many people do it. | "Everyone is using React, so we must rewrite our Vue app in React." | "What specific problem does this solve for us that our current solution does not?" |
| **Appeal to Tradition / Time** | Arguing that something is right because it has always been done that way. | "We've always used a floppy disk icon for save, we can't change it." | "Does this still serve the user's needs today?" |
| **Red Herring** | Introducing an irrelevant topic to divert attention from the original issue. | "We shouldn't fix the database performance because the UI needs a redesign anyway." | "How does that address the specific issue we are discussing?" |

## 3. Fallacies of Unacceptable Premises

These fallacies use premises that are as doubtful as the conclusion itself.

| Fallacy | Definition | Software/UX Example | Socratic Counter-Question |
|---|---|---|---|
| **Begging the Question (Circular Reasoning)** | The premise assumes the truth of the conclusion. | "This feature is essential because users need it." | "What evidence do we have that users need it?" |
| **False Dilemma (False Dichotomy)** | Presenting only two options when more exist. | "We either rewrite the whole app from scratch or we live with the bugs forever." | "Are there incremental steps or alternative approaches we haven't considered?" |
| **Slippery Slope** | Arguing that a small first step will inevitably lead to a chain of related (negative) events. | "If we allow users to customize their dashboard, soon they'll want to write custom CSS, and then the whole app will break." | "What is the actual probability of that extreme outcome?" |

## 4. Fallacies of Faulty Generalization

These fallacies involve drawing broad conclusions from insufficient or unrepresentative data.

| Fallacy | Definition | Software/UX Example | Socratic Counter-Question |
|---|---|---|---|
| **Hasty Generalization (Anecdotal Fallacy)** | Drawing a conclusion based on a small sample size or personal experience. | "My mom couldn't figure out the checkout flow, so the whole design is broken." | "What does the aggregate data show across a representative sample?" |
| **Cherry Picking** | Selecting only data that supports the conclusion while ignoring contradictory data. | "Look, these three users loved the new feature!" (Ignoring the 50 who complained). | "What does the complete dataset show, including negative feedback?" |
| **Post Hoc Ergo Propter Hoc (Correlation vs. Causation)** | Assuming that because A happened before B, A caused B. | "We changed the button color to red, and sales dropped the next day. The red button caused the drop." | "Could other variables have caused this change?" |

## 5. Cognitive Biases in Decision Making (Kahneman)

While not formal logical fallacies, these biases systematically corrupt reasoning.

| Bias | Definition | Software/UX Example | Socratic Counter-Question |
|---|---|---|---|
| **Sunk Cost Fallacy** | Continuing a behavior or endeavor as a result of previously invested resources. | "We've spent 6 months building this feature, we have to launch it even though user testing shows they don't want it." | "If we hadn't spent anything yet, would we choose to build this today?" |
| **Confirmation Bias** | Searching for, interpreting, favoring, and recalling information in a way that confirms one's preexisting beliefs. | Only running A/B tests that are designed to prove the new design is better, and stopping the test early when it shows a positive result. | "What data would prove our hypothesis wrong?" |
| **Anchoring Bias** | Relying too heavily on the first piece of information offered. | "The first estimate was 2 weeks, so 3 weeks seems reasonable." (When the actual work takes 3 months). | "If we ignore the initial number, what is a realistic estimate based on the actual scope?" |
| **Halo Effect** | The tendency for positive impressions of a person, company, brand, or product in one area to positively influence one's opinion or feelings in other areas. | "Apple designed it this way, and Apple is great at design, so this must be the best way." | "Let's evaluate this specific design choice on its own merits, independent of the brand." |
| **Planning Fallacy** | The tendency to underestimate the time, costs, and risks of future actions and overestimate the benefits. | "We can definitely migrate the entire database over the weekend with no downtime." | "What is the historical average for similar projects we've done?" |

---
Part of: [[skills/socratic-reasoner/SKILL.md]]
