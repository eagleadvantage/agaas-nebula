# TurboQuant+ Maintenance and Troubleshooting

## Status Check

### Is the server running?

```bash
lsof -i :8080 | grep llama
```

Expected: Process list showing `llama-server` on port 8080.

### Health endpoint

```bash
curl -s http://127.0.0.1:8080/health
```

Expected: HTTP 200 with status indicator.

### Metrics (if started with `--metrics`)

```bash
curl -s http://127.0.0.1:8080/metrics | head -30
```

Shows throughput, token counts, and performance data.

## Rebuild

Rebuild monthly or when upstream llama.cpp updates with features you need.

```bash
cd ~/.openclaw/workspace/tools/turboquant/llama-cpp-turboquant
git pull origin feature/turboquant-kv-cache
cmake --build build -j --config Release
```

Expected: Compilation succeeds, binary updated at `build/bin/llama-server`.

If it fails:

1. Check upstream llama.cpp for breaking changes
2. Review build logs in `build/CMakeFiles/`
3. If Metal kernels fail, ensure Xcode command line tools are current: `xcode-select --install`

## Load a New Model

### Option 1: Download a New GGUF

```bash
cd ~/.openclaw/workspace/tools/turboquant/models
curl -L -o qwen-coder.gguf "https://huggingface.co/...model.gguf"
```

Then restart the server with `-m qwen-coder.gguf`.

### Option 2: Symlink an Ollama Blob (Saves Disk)

Ollama's blobs ARE GGUFs but with stripped filenames. You can symlink:

```bash
# Find the blob path
ollama show qwen3-coder-next:latest --modelfile | grep FROM
# identify the blob path, e.g., ~/.ollama/models/blobs/sha256-...

# Symlink to turboquant models directory
ln -s ~/.ollama/models/blobs/sha256-abc123 \
  ~/.openclaw/workspace/tools/turboquant/models/qwen3-coder-next.gguf

# Use it
./llama-server -m models/qwen3-coder-next.gguf ...
```

For big models (deepseek-r1:32b = 19GB, qwen3-coder-next = 51GB), symlinking saves disk. For test models, download directly.

## Known Limitations on M4 Pro

1. **Symmetric turbo at short context is slow** -- 3x slower than q8_0 under ~2K context. Use asymmetric K/V instead.
2. **Not Ollama-compatible** -- must run as separate `llama-server`.
3. **Build must be kept current** -- rebuild periodically when upstream llama.cpp updates.
4. **MLX path is faster** but requires different tooling. For Swift-native apps, see `ekryski/mlx-swift-lm` (not integrated here yet).

## Troubleshooting

### Problem: "NaN" or garbage output

**Cause:** Model incompatibility with symmetric compression.

**Fix:** Use asymmetric K/V (keep K full precision):
```bash
--cache-type-k q8_0 --cache-type-v turbo4
```

**If still broken:** Disable compression entirely:
```bash
--cache-type-k q8_0 --cache-type-v q8_0
```

### Problem: Server crashes or hangs after 30min

**Cause:** Memory leak in Metal GPU kernels.

**Check:**
```bash
# Monitor memory growth
watch -n 5 'ps aux | grep llama-server'
```

**Temporary fix:** Restart server every hour:
```bash
pkill llama-server && sleep 2 && ./llama-server ...
```

**Long-term fix:** Monitor upstream llama.cpp for fixes. Rebuild monthly.

### Problem: Decode is very slow (5 tokens/sec instead of 25+)

**Cause 1:** Symmetric turbo at short context (known issue).

**Fix:** Use asymmetric K/V:
```bash
--cache-type-k q8_0 --cache-type-v turbo4
```

**Cause 2:** GPU layers not loaded (`-ngl` set too low).

**Check:**
```bash
# Should show "offloaded to GPU"
curl http://127.0.0.1:8080/v1/chat/completions -X POST ... | jq .
```

**Fix:**
```bash
--ngl 99  # Load all layers to GPU
```

### Problem: Out of Memory (OOM) even with compression

**Context too long or model too big.** Try:

1. Reduce context: `-c 16384` (16K instead of 32K)
2. Use more aggressive compression: `--cache-type-v turbo2` or `turbo3`
3. Use a smaller model
4. Check background processes: `top` -- kill unnecessary tasks

## References

- **Upstream repo:** https://github.com/TheTom/turboquant_plus
- **llama.cpp fork:** https://github.com/TheTom/llama-cpp-turboquant
- **Google paper:** https://research.google/blog/turboquant-redefining-ai-efficiency-with-extreme-compression/
- **ArXiv:** 2504.19874 (ICLR 2026)
- **Full install log:** `~/.openclaw/workspace/memory/turboquant-install.md`

## Future Work

1. Benchmark against real Ollama-pulled models (qwen3-coder-next 48GB, deepseek-r1 18GB, gemma4 17GB)
2. Test on 32K+ context with actual long documents
3. Measure end-to-end latency for full RAG pipeline
4. Consider migrating to `ekryski/mlx-swift-lm` if Swift-native tooling ships
5. Monitor for performance regressions in monthly rebuilds

---
Part of: [[skills/turboquant/SKILL.md]]
