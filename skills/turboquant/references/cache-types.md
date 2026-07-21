# TurboQuant+ Cache Types and Configurations

## Quick Reference Table

| Config | K Type | V Type | Speed | Memory | Quality | Best For |
|---|---|---|---|---|---|---|
| `q8_0 q8_0` | Full | Full | Fast | High | Best | Short context (<16K) |
| `q8_0 turbo4` | Full | Compressed | Excellent (0.99x) | -24% | Good | ✅ **Recommended** |
| `turbo3 turbo3` | Compressed | Compressed | Slow (0.26x) | -49% | Acceptable | Only at 32K+ context |
| `q8_0 turbo2` | Full | Extreme | Good (0.95x) | -35% | Fair | Giant models, huge context |

## Asymmetric K/V (Recommended)

```bash
./llama-server \
  -m model.gguf \
  --cache-type-k q8_0 --cache-type-v turbo4 \
  -ngl 99 -c 32768
```

**Why asymmetric:**
- K (key) matrix is smaller and less lossy -- keep it full precision
- V (value) matrix is larger and more compressible -- compress it with turbo4
- Combined effect: 24% memory savings with 0.99x speed (essentially no penalty)

**Best for:**
- Most real-world long-context tasks
- Default on M4 Pro

## Full Symmetric Compression

```bash
./llama-server \
  -m model.gguf \
  --cache-type-k turbo3 --cache-type-v turbo3 \
  -ngl 99 -c 32768
```

**Trade-off:**
- Memory savings: 49% (maximum)
- Speed penalty: 0.26x (slow at short context)
- Quality: ~1-2% PPL overhead

**Use only when:**
- Running 104B+ models at 32K+ context
- Memory is absolute bottleneck
- Willing to accept slower inference for more context

## Extreme Compression (Boundary Protection)

```bash
./llama-server \
  -m model.gguf \
  --cache-type-k q8_0 --cache-type-v turbo2 \
  -ngl 99 -c 32768
```

**What it does:**
- V (value) uses 2-bit compression with automatic boundary layer protection
- Keeps first and last N layers uncompressed for stability
- K stays full precision

**Best for:**
- Pushing giant models (70B+) with limited RAM
- Extreme context lengths (64K-256K)
- When you need every MB of savings possible

## Tuning for Your Model

### Q8_0 Weight Models

Start with asymmetric K/V:
```bash
--cache-type-k q8_0 --cache-type-v turbo4
```

### Q4_K_M Weight Models

Start with asymmetric K/V:
```bash
--cache-type-k q8_0 --cache-type-v turbo4
```

If you see NaN or garbage output, **do not use turbo at all** for that model. Some Q4_K_M models (especially Qwen2.5-7B) are incompatible.

### Q2_K or Q3_K Weight Models

Avoid symmetric compression. Use asymmetric only:
```bash
--cache-type-k q8_0 --cache-type-v turbo4
```

Low-bit weight models combined with aggressive V compression can produce artifacts.

## Related CLI Flags

For reference, these flags work with TurboQuant:

```bash
-c 32768           # Max context length
-ngl 99            # GPU layers (99 = all layers on GPU via Metal)
-fa on             # Flash Attention (faster prefill)
--jinja            # Jinja2 template support (for chat models)
-np 1              # Parallel sequences (1 = single request at a time)
```

## Memory Savings Calculator

For a rough estimate:

```
KV cache size = 2 * num_layers * seq_length * hidden_dim * dtype_size_bytes

Example: 7B model, 32K context, q8_0:
= 2 * 32 * 32000 * 4096 * 1 byte (q8_0)
≈ 8 GB

With q8_0-K / turbo4-V:
≈ 6 GB (24% savings)

With turbo3 / turbo3:
≈ 4 GB (49% savings)
```

Savings scale with context length. At 128K context, you save 680+ MB with asymmetric config.

---
Part of: [[skills/turboquant/SKILL.md]]
