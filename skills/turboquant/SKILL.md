---
name: turboquant
description: >-
  Run long-context local LLMs with 3.8x-6.4x KV cache compression on Apple
  Silicon using TurboQuant+ (
version: 1.0.0
author: ASA
trigger-phrases:
  - "run long-context LLMs with KV cache compression"
  - "use TurboQuant for 16K+ token inference on Apple Silicon"
  - "compress LLM KV cache for memory-bound tasks"
  - "local inference with 3.8x KV cache reduction"
  - "long-context model inference without OOM"
---

## What This Skill Owns Exclusively

- kv-cache-compression-inference
# TurboQuant+ on Apple Silicon

Run long-context local LLMs with extreme KV cache compression via TurboQuant+.

## Quick Facts

- **What:** Google Research's ICLR 2026 KV cache compression, ported to llama.cpp with Metal GPU kernels
- **Where:** `~/.openclaw/workspace/tools/turboquant/llama-cpp-turboquant/build/bin/llama-server`
- **Port:** 8080 (separate from Ollama on 11434)
- **When:** Use for tasks with >=16K context tokens and local model selected
- **Memory savings:** 24-49% KV cache reduction (asymmetric K/V recommended on M4 Pro)
- **Status:** Working on M4 Pro 64GB, build `627ebbc6e` from 2026-04-19

## Start the Server

```bash
cd ~/.openclaw/workspace/tools/turboquant/llama-cpp-turboquant/build/bin

# Recommended: asymmetric K/V (no speed penalty at long context)
./llama-server \
  -m /path/to/model.gguf \
  --alias "model-turbo" \
  --jinja -ngl 99 -c 32768 -fa on \
  --cache-type-k q8_0 --cache-type-v turbo4 \
  -np 1 --host 127.0.0.1 --port 8080 &
```

Health check:

```bash
curl -s http://127.0.0.1:8080/health
```

## Make a Request

Call it like any OpenAI-compatible server:

```bash
curl http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "model-turbo",
    "messages": [{"role": "user", "content": "Your prompt here"}],
    "max_tokens": 2048
  }'
```

## Integration With Model Router

The router classifies tasks into categories (AMBIENT, RESEARCH, CODE, etc.) and selects an appropriate local model. TurboQuant is an **execution-layer concern**, not a model selection concern.

**Rule:** If a local-routed task requires >=16K context tokens, the TurboQuant server should be running at port 8080. The router does not decide this -- it just selected a local model. The runtime (you or a wrapper) decides the binary.

**Tasks that typically hit long context:**
- RESEARCH with long documents (16K-128K)
- STRATEGIC with multi-file analysis (variable, often >=16K)
- OFFLINE with large workloads (variable)
- HEAVY REASONING with long traces (variable)

For short context (<16K), Ollama is simpler and faster.

## Why Not Use Ollama?

Ollama uses its own bundled llama.cpp without `--cache-type-k turbo3` flags. Two options:

1. **Current approach:** Run TurboQuant as separate server on 8080, use explicitly for long-context
2. **Future approach:** Serve TurboQuant-compressed Ollama GGUFs for all inference (bigger change)

Recommendation: **Stay with Option 1** (explicit TurboQuant server) until a workflow genuinely needs compression for ALL inference, not just long-context.

## Quick Test

Verify the install works:

```bash
cd ~/.openclaw/workspace/tools/turboquant/llama-cpp-turboquant/build/bin
./llama-bench \
  -m ~/.openclaw/workspace/tools/turboquant/models/qwen2.5-3b-q8.gguf \
  -ngl 99 -fa 1 -ctk q8_0 -ctv turbo4 \
  -p 512 -n 128 -r 2
```

Expected: Prefill ~900+ tokens/sec, decode ~28 tokens/sec.

## Read Next

**Detailed benchmarks and real-world performance:** Read `references/benchmarks.md`

**Alternative cache configurations and memory savings:** Read `references/cache-types.md`

**Maintenance, rebuild, and troubleshooting:** Read `references/maintenance.md`

**Detailed install log and architecture decisions:** Read `~/.openclaw/workspace/memory/turboquant-install.md`

## When to Disable

If a task produces NaN or garbage output with TurboQuant's symmetric compression, fall back to q8_0 symmetric. Some Q4_K_M weight models (especially Qwen2.5-7B) break with symmetric turbo. Always use **asymmetric K=q8_0** on low-bit weight models.

## Known Gotchas

- TurboQuant requires Apple Silicon M1+ or specific GPU
- KV cache compression affects latency by ~5-10%
- Not compatible with streaming output
- Disable when token count <2K (no benefit)

---

## See Also (Cross-References)

**Quantitative analysis and benchmarking:**
- [[skills/model-router/SKILL.md]] -- model benchmarking coordination
- [[AGENTS.md#Model Router Protocol]] -- model selection based on evidence
