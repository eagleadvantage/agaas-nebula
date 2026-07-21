# Troubleshooting

### Test Hangs (Rate Limit)

**Symptom:** Test hangs, then proceeds slowly.

**Cause:** Rate limit (20 actions/min) reached.

**Fix:** Built-in RateLimiter automatically handles this. Increase batch size to reduce vision calls.

### Vision API Errors

**Symptom:** `APIError: vision processing failed`

**Cause:** Screenshot too small, malformed, or Claude unable to understand UI.

**Fix:** Ensure screenshot is at least 500×500 pixels. Fall back to coordinates-based interaction.

### Cache Misses Increasing Cost

**Symptom:** Cost per test > 1¢

**Cause:** Low cache hit rate or many unique pages.

**Fix:** Increase cache TTL and size. Review test steps for unnecessary navigation.

### Multi-Step Flows Timing Out

**Symptom:** `Timeout after 10s` from SmartWait.

**Cause:** Page takes longer to load.

**Fix:** Increase timeout or use explicit wait:

```python
smart_wait = SmartWait(tester, session_id, timeout_seconds=30.0)
```

---
