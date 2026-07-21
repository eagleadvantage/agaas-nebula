# Debugging

### Enable logging

```python
import logging

logging.basicConfig(level=logging.DEBUG)
```

### Inspect action history

```python
summary = tester.get_session_summary(session_id)
for action in summary["actions"]:
    print(f"{action['action_type']}: {action['success']} ({action['duration_ms']}ms)")
```

### Check costs

```python
summary = tester.get_session_summary(session_id)
print(f"Cost: ${summary['cost']['estimated_cost_usd']:.4f}")
```

---
