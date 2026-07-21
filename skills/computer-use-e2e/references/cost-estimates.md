# Cost Estimates

### Pricing (Claude 3.5 Sonnet)

- Vision call (screenshot analysis): $0.001 each
- Thinking/reasoning call (click/type/scroll/wait): $0.0001 each

### Example: 50-Action Test

**Without optimization:**
- 50 vision calls (1 per action): 50 × $0.001 = $0.05 (5¢)

**With optimization:**
- 5 batched vision calls (10 actions per call): 5 × $0.001 = $0.005 (0.5¢)
- 45 thinking calls (click/type/scroll/wait): 45 × $0.0001 = $0.0045 (0.45¢)
- **Total: ~0.9¢ per test** ✓ (under 1¢ target)

### Caching Benefit

If 60% of tests revisit same pages:
- Cache hits avoid vision calls entirely
- 30 actions cached × $0.001 saved = $0.03 saved per test

---
