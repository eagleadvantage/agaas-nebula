# ⚠️ DEPRECATED

**Status:** Deprecated as of 2026-04-22  
**Replacement:** `firecrawl-integration`  
**Removal date:** 2026-05-22 (30-day grace period)

## What Happened

This skill was consolidated into a larger, intent-based skill during the Firecrawl skills consolidation effort on 2026-04-22.

The fragmented skills (one per Firecrawl CLI command) have been merged into cohesive skills organized by user intent.

## Migration

Replace references to `firecrawl-build-onboarding` with `firecrawl-integration`.

The operational functionality is preserved — just use the new consolidated skill. See:

- Consolidated skill: `../firecrawl-integration/SKILL.md`
- Consolidation report: `reports/firecrawl-consolidation-investigation-2026-04-22.md`
- Implementation report: `reports/firecrawl-consolidation-phase1-2026-04-22.md`

## Rationale

- Reduces cognitive load (12 skills → 4 consolidated skills)
- Fixes agentskills.io compliance issues
- Better progressive disclosure (lean SKILL.md + rich references/)
- Maintains 100% operational functionality

## Timeline

- 2026-04-22: Deprecated, replacement available
- 2026-05-22: Archive to `archive/deprecated-skills/`
- Git history preserves the original files indefinitely
