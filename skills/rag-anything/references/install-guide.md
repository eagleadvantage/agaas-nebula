# RAG-Anything Install Guide -- Mac mini (Apple Silicon, Python 3.14)

Exact install sequence with verification after each step. Total install time: ~20 minutes (most of it is MinerU model download on first parse, not install).

## Step 1: LibreOffice (Office document parsing)

Required ONLY if you need to index `.docx / .doc / .pptx / .xlsx / .xls`. Skip if PDF-only.

```bash
brew install --cask libreoffice
```

Verify:
```bash
/Applications/LibreOffice.app/Contents/MacOS/soffice --version
# Expect: "LibreOffice 24.x.x" or newer
```

Add to PATH if it's not already found:
```bash
echo 'export PATH="/Applications/LibreOffice.app/Contents/MacOS:$PATH"' >> ~/.zshrc
source ~/.zshrc
which soffice
```

## Step 2: raganything Python package

Python 3.14 on Mac mini is PEP 668 managed. Use `--user --break-system-packages`.

```bash
pip3 install --user --break-system-packages 'raganything[all]' ollama python-dotenv
```

Note: `raganything[all]` pulls:
- `raganything` core
- `Pillow` (image format conversion)
- `reportlab` (txt/md to PDF)
- `paddleocr` + `pypdfium2` (OCR for scanned PDFs)
- `markdown` + `weasyprint` + `pygments` (enhanced markdown)

Plus transitive deps: `lightrag-hku`, `mineru[core]`, `huggingface_hub`, `tqdm`.

Verify:
```bash
python3 -c "from raganything import RAGAnything, RAGAnythingConfig; print('raganything import OK')"
python3 -c "import ollama; print('ollama import OK')"
```

If `raganything` import fails with `ModuleNotFoundError`, check that `~/Library/Python/3.14/bin` is on PATH or that `pip3` installed to the expected site-packages.

## Step 3: MinerU check

MinerU is the PDF parser raganything uses. Installed transitively.

```bash
# CLI verify
mineru --version
# Expect: "mineru 2.x.x"

# Integration check (this may trigger the model download)
python3 -c "from raganything import RAGAnything; r=RAGAnything(); print('MinerU OK' if r.check_parser_installation() else 'MinerU FAIL')"
```

First successful call downloads ~3GB of layout/OCR models to `~/.cache/huggingface/`. Give it 10-15 minutes on the first run.

If the download stalls or times out, use the alternate model source:
```bash
export MINERU_MODEL_SOURCE=modelscope  # falls back to ModelScope mirror
```

## Step 4: Ollama embedding model

RAG-Anything needs an embedding model. Use `nomic-embed-text` (768-dim, local, free).

```bash
ollama pull nomic-embed-text
```

Verify:
```bash
curl -s http://localhost:11434/api/embed -d '{"model":"nomic-embed-text","input":"test"}' | python3 -c "import sys, json; d=json.load(sys.stdin); print(f'dim={len(d[\"embeddings\"][0])}')"
# Expect: "dim=768"
```

## Step 5 (optional): Ollama vision model for VLM queries

Only needed if you want the system to describe/interpret images inside documents at query time.

```bash
ollama pull llava             # 4.4GB, widely tested with raganything
# OR
ollama pull minicpm-v         # smaller, faster
```

Verify:
```bash
ollama list | grep -E "llava|minicpm"
```

## Step 6: End-to-end smoke test

Use the example shipped in the upstream repo:

```bash
cd ~/.openclaw/workspace/references/rag-anything
cp env.example .env
# Edit .env: set OLLAMA_HOST, OLLAMA_LLM_MODEL, OLLAMA_EMBEDDING_MODEL per the Ollama install above.

python3 examples/ollama_integration_example.py
```

If it parses a sample document and answers a query, you are installed.

## Common failure modes

### `ImportError: cannot import name 'xyz' from 'lightrag'`
raganything pinned to a lightrag version that has drifted. Try:
```bash
pip3 install --user --break-system-packages --upgrade raganything lightrag-hku
```

### MinerU first parse hangs / SIGKILL
Memory pressure. MinerU loads several models simultaneously. On Mac mini M4 Pro 64GB it's fine; on 8GB/16GB machines it swaps heavily.
Workaround: process one document at a time, not batches, for the first few runs.

### "LibreOffice not found" when indexing a .docx
Path not set. Verify with `which soffice`. Re-run `export PATH=...` from Step 1.

### Empty retrieval results after successful indexing
Check the embedding dimension matches. If you switch from `nomic-embed-text` (768) to another model (e.g., 1024-dim), the existing vector store is incompatible. Delete `working_dir/` and re-index.

### Ollama slow on first request
Cold start of a 20GB+ model can take 30-60s. Keep a model loaded with `ollama run <model>` in a separate terminal, or use Ollama's keep_alive parameter.

---
Part of: [[skills/rag-anything/SKILL.md]]
