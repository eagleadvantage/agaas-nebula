# Vercel Skillset

Consolidated collection of 7 production skills from Vercel Engineering.

## Quick Reference

| Skill | Purpose | Triggers |
|-------|---------|----------|
| [react-best-practices](./react-best-practices/) | React/Next.js performance (40+ rules) | Writing React code, performance review, Next.js optimization |
| [web-design-guidelines](./web-design-guidelines/) | UI audit (100+ rules) | "Review my UI", "Check accessibility", "Audit design" |
| [react-view-transitions](./react-view-transitions/) | View Transition API | Page transitions, route animations, shared element morphing |
| [composition-patterns](./composition-patterns/) | Component architecture | Refactoring prop-heavy components, library design |
| [react-native-skills](./react-native-skills/) | React Native/Expo | Mobile app development, native performance |
| [vercel-cli-with-tokens](./vercel-cli-with-tokens/) | Token-based CLI deployment | CI/CD, environment variables |
| [deploy-to-vercel](./deploy-to-vercel/) | Instant claimable deployment | "Deploy my app", client handoff |

## Source

- **Upstream:** https://github.com/vercel-labs/agent-skills
- **Imported:** 2026-04-23
- **Last upstream commit:** 2026-04-20
- **License:** MIT

## When to Load the Parent Skill vs. Sub-Skill

- **Load parent** (`SKILL.md`) when you need to decide which sub-skill to use
- **Load sub-skill directly** when the task is clearly domain-specific

Example:
- "Review my React component for performance" → Load `react-best-practices` directly
- "I need help with my frontend, not sure what" → Load parent, let it route

## Updating

See parent `SKILL.md` for update procedure. Review diffs before merging upstream changes.

---
Part of: [[skills/vercel/SKILL.md]]
