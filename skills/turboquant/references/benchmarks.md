# TurboQuant+ Benchmark Results

## M4 Pro 64GB, Qwen2.5-3B Q8_0

### Short Context (pp512 prefill + tg128 decode)

| Config | Prefill | Decode | vs q8_0 baseline |
|---|---|---|---|
| q8_0 / q8_0 (baseline) | 919 t/s | 34.47 t/s | 1.00x |
| q8_0-K / turbo4-V (asymmetric) | 929 t/s | 28.13 t/s | 0.82x |
| turbo4 / turbo4 (symmetric) | 60.8 t/s | 9.40 t/s | 0.27x ⚠️ BAD |
| turbo3 / turbo3 (symmetric) | 54.9 t/s | 9.02 t/s | 0.26x ⚠️ BAD |

### Long Context (pp8192 prefill + tg64 decode)

| Config | Prefill | Decode | vs q8_0 baseline |
|---|---|---|---|
| q8_0 / q8_0 (baseline) | 671 t/s | 30.99 t/s | 1.00x |
| q8_0-K / turbo4-V (asymmetric) | 665 t/s | 30.54 t/s | 0.99x ✅ Free |
| q8_0-K / turbo3-V (asymmetric) | 671 t/s | 29.48 t/s | 0.95x |

## Key Finding

On M4 Pro, **symmetric turbo configs are slow at short context** due to WHT rotation overhead not being amortized.

**DO NOT use symmetric turbo on this machine.**

The real win is **asymmetric K/V** (keep K at q8_0, compress V with turbo4):
- Long context: 0.99x speed (no penalty)
- 25%+ KV cache memory savings
- Minimal quality loss (~+1% PPL on Q4_K_M models per Google's README)

## Memory Savings (Real Numbers)

From Google's M1 Max validation at 262K context:

| Config | KV cache size | Memory saved |
|---|---|---|
| q8_0 (baseline) | 2782 MiB | -- |
| q8_0-K + turbo4-V | 2102 MiB | 680 MiB (24%) |
| turbo4 symmetric | 1422 MiB | 1360 MiB (49%) |

On M4 Pro 64GB, the asymmetric config lets you push context roughly 33% longer at the same memory budget.

## When to Use TurboQuant

- ✅ Context >= 16K tokens
- ✅ Model <= 32GB weights
- ✅ Local inference preferred (privacy, latency, no API quota)
- ✅ Memory-bound (multiple models loaded, or giant context)

## When to Skip TurboQuant

- ❌ Context < 16K tokens (Ollama is simpler and faster)
- ❌ Realtime latency-critical (decode speed is slightly lower with compression)
- ❌ Model quality critical (compression adds ~1% PPL overhead)

---
Part of: [[skills/turboquant/SKILL.md]]
