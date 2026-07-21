---
name: vercel
description: >-
  Vercel Engineering best practices and tools for React, Next.js, React Native,
  and Vercel platform de
version: 1.0.0
author: ASA
trigger-phrases:
  - "optimize React or Next.js performance"
  - "review UI code for accessibility and best practices"
  - "implement page transitions with React View Transitions"
  - "build React Native or Expo apps"
  - "deploy to Vercel with token-based CI/CD"
---

## What This Skill Owns Exclusively

- react-nextjs-frontend-engineering
- vercel-deployment
# Vercel Skillset

Production skills from Vercel Engineering, consolidated into a single skillset. 7 sub-skills covering React performance, web design, view transitions, component composition, React Native, Vercel CLI, and instant deployment.

## When to Use This Skillset

Load the appropriate sub-skill based on task domain:

| Task | Sub-skill |
|------|-----------|
| React/Next.js performance optimization | `react-best-practices` |
| UI code review, accessibility audit, UX review | `web-design-guidelines` |
| Page transitions, route animations, shared element animations | `react-view-transitions` |
| Component architecture, compound components, prop drilling refactor | `composition-patterns` |
| React Native or Expo mobile app development | `react-native-skills` |
| Vercel CLI deployment with token-based auth | `vercel-cli-with-tokens` |
| Instant deploy with claimable/transferable URLs | `deploy-to-vercel` |

## Routing Decision Tree

```
Task involves React or Next.js?
├── Performance/optimization? → react-best-practices
├── Component architecture? → composition-patterns
├── Animations/transitions? → react-view-transitions
├── Mobile (Native/Expo)? → react-native-skills
└── General UI review? → web-design-guidelines

Task involves Vercel deployment?
├── Need token-based CI/CD? → vercel-cli-with-tokens
└── Need instant claimable deploy? → deploy-to-vercel

Task involves UI/UX audit (any framework)?
└── → web-design-guidelines (100+ rule audit)
```

## Sub-skill Summary

### 1. react-best-practices
40+ React/Next.js performance rules across 8 categories (waterfalls, bundle size, server-side performance, data fetching, re-renders, rendering, JS optimization). Directly applicable to Eagle Advantage performance EPICs.

### 2. web-design-guidelines
100+ web interface rules covering accessibility, focus states, forms, animation, typography, images, performance, navigation, dark mode, touch interaction, and i18n. Useful for a-company and Eagle Advantage UI audits.

### 3. react-view-transitions
React View Transition API implementation guide covering `<ViewTransition>` component, `addTransitionType`, shared element transitions, and Next.js integration with `transitionTypes` prop on `next/link`.

### 4. composition-patterns
React composition patterns that scale -- compound components, state lifting, avoiding prop drilling, and flexible API design. Includes React 19 API changes.

### 5. react-native-skills
16 React Native/Expo rules across 7 sections covering performance (FlashList, memoization), layout, animation (Reanimated), images (expo-image), state (Zustand), architecture, and platform-specific patterns.

### 6. vercel-cli-with-tokens
Vercel CLI deployment using access tokens (not interactive login). Useful for CI/CD, automation, and environment variable management.

### 7. deploy-to-vercel
Instant deployment with claimable URLs. Auto-detects 40+ frameworks, returns preview URL and claim URL for ownership transfer. Useful for rapid prototyping and client handoff.

## Integration with Other Skills

- **skill-creator:** Use when adding new sub-skills or modifying existing ones
- **json-safe-file-writing:** Required before editing any SKILL.md in this skillset
- **model-router:** Tasks loading these skills are typically CODE class (sonnet-4-6)

## Source & Maintenance

- **Upstream:** https://github.com/vercel-labs/agent-skills
- **Imported:** 2026-04-23
- **License:** MIT
- **Maintainer:** Vercel Engineering (upstream); ASA (local)

### Updating Sub-Skills

To pull upstream changes:

```bash
# Clone fresh copy
git clone --depth 1 https://github.com/vercel-labs/agent-skills /tmp/vercel-agent-skills-update

# Diff each skill
for skill in composition-patterns deploy-to-vercel react-best-practices react-native-skills react-view-transitions vercel-cli-with-tokens web-design-guidelines; do
  diff -r "/tmp/vercel-agent-skills-update/skills/$skill" "~/.openclaw/workspace/skills/vercel/$skill"
done
```

Review diffs before merging to preserve any local customizations.

## Security Notes

Content verified clean on import 2026-04-23 -- no prompt injections detected. Source is official Vercel Engineering (25K+ stars, 100K+ installs). Re-verify on any update pull.

---

**Owner:** ASA (imported/consolidated)  
**Status:** ACTIVE  
**Last Updated:** 2026-04-23  
**Version:** 1.0.0

## Known Gotchas

- Sub-skills (React, Next.js, Edge Middleware, etc.) are independent; use routing to select
- View Transitions API is experimental and not supported in all browsers
- Vercel CI/CD requires environment variables to be set before deployment
- React concurrent features require experimental React version

---

## See Also (Cross-References)

**Vercel deployment and frontend operations:**
- [[USER.md#His Companies (All 8)]] -- Eagle Advantage (Next.js + Vercel)
- [[USER.md#Technology Stack]] -- tech stack reference
