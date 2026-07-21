#!/usr/bin/env python3
"""
pageindex-rag/scripts/query.py
Reasoning-based RAG using PageIndex — vectorless document retrieval.

Unlike vector-based RAG (rag-anything), PageIndex builds a hierarchical tree
index of a document and uses LLM reasoning to navigate it. This avoids false
semantic matches and is better for structured documents (contracts, reports,
manuals) where the question requires understanding document structure.

Usage:
    # Upload a PDF and get a doc_id
    python3 query.py upload --file contract.pdf

    # Query a document by doc_id
    python3 query.py ask --doc-id DOC_ID --query "What is the termination clause?"

    # Query with chain-of-thought reasoning
    python3 query.py ask --doc-id DOC_ID --query "..." --thinking

    # Chat with a document (multi-turn)
    python3 query.py chat --doc-id DOC_ID

    # List all indexed documents
    python3 query.py list

    # Check if document is ready for retrieval
    python3 query.py status --doc-id DOC_ID

Environment:
    PAGEINDEX_API_KEY  : Required. Get from https://pageindex.vectify.ai

When to use this vs rag-anything:
    Use pageindex-rag when:
    - Document is a structured PDF (contract, report, manual, spec)
    - Question requires understanding document hierarchy/sections
    - You want citations with exact page/section references
    - Vector similarity would give false positives (e.g., "termination" matching
      unrelated sections)
    Use rag-anything when:
    - You need to index multiple documents into a persistent knowledge graph
    - Documents contain tables, images, equations
    - You need cross-document semantic search
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path


def get_client():
    api_key = os.environ.get("PAGEINDEX_API_KEY")
    if not api_key:
        sys.exit(
            "Error: PAGEINDEX_API_KEY environment variable not set.\n"
            "Get your API key at https://pageindex.vectify.ai\n"
            "Then: export PAGEINDEX_API_KEY=your_key_here"
        )
    from pageindex import PageIndexClient
    return PageIndexClient(api_key=api_key)


def cmd_upload(args):
    """Upload a PDF and poll until it's ready for retrieval."""
    client = get_client()
    file_path = args.file
    if not Path(file_path).exists():
        sys.exit(f"File not found: {file_path}")

    print(f"Uploading {file_path}...")
    result = client.submit_document(file_path=file_path)
    doc_id = result.get("id") or result.get("doc_id") or result.get("documentId")
    if not doc_id:
        print(json.dumps(result, indent=2))
        sys.exit("Could not extract doc_id from response")

    print(f"doc_id: {doc_id}")
    print("Waiting for processing", end="", flush=True)

    max_wait = 300  # 5 minutes
    elapsed = 0
    while elapsed < max_wait:
        try:
            ready = client.is_retrieval_ready(doc_id)
            if ready:
                print(" ready!")
                break
        except Exception:
            pass
        print(".", end="", flush=True)
        time.sleep(5)
        elapsed += 5
    else:
        print(f"\nWarning: document not ready after {max_wait}s. Check status later.")

    output = {"doc_id": doc_id, "file": str(file_path), "ready": elapsed < max_wait}
    print(json.dumps(output, indent=2))

    if args.save_id:
        Path(args.save_id).write_text(doc_id)
        print(f"doc_id saved to {args.save_id}")


def cmd_ask(args):
    """Submit a single query to a PageIndex document."""
    client = get_client()

    # Check readiness
    try:
        ready = client.is_retrieval_ready(args.doc_id)
        if not ready:
            sys.exit(f"Document {args.doc_id} is not ready for retrieval yet. Run: python3 query.py status --doc-id {args.doc_id}")
    except Exception as e:
        print(f"Warning: could not check readiness ({e}), proceeding anyway")

    print(f"Querying doc {args.doc_id}...")
    print(f"Q: {args.query}\n")

    result = client.submit_query(
        doc_id=args.doc_id,
        query=args.query,
        thinking=args.thinking,
    )

    # Poll for result if async
    retrieval_id = result.get("retrieval_id") or result.get("id")
    if retrieval_id and result.get("status") not in ("completed", "done"):
        print("Waiting for retrieval", end="", flush=True)
        for _ in range(60):
            time.sleep(2)
            result = client.get_retrieval(retrieval_id)
            if result.get("status") in ("completed", "done", "success"):
                print(" done!")
                break
            print(".", end="", flush=True)
        else:
            print("\nWarning: retrieval did not complete in time")

    # Extract answer
    answer = (
        result.get("answer")
        or result.get("response")
        or result.get("content")
        or json.dumps(result, indent=2)
    )
    citations = result.get("citations") or result.get("sources") or []

    print(f"A: {answer}")
    if citations:
        print("\nCitations:")
        for c in citations:
            print(f"  - {c}")

    if args.output:
        output = {"query": args.query, "answer": answer, "citations": citations, "raw": result}
        Path(args.output).write_text(json.dumps(output, indent=2))
        print(f"\nSaved to {args.output}")


def cmd_chat(args):
    """Interactive multi-turn chat with a document."""
    client = get_client()
    print(f"Chat with doc {args.doc_id} (type 'quit' to exit)\n")
    messages = []

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user_input.lower() in ("quit", "exit", "q"):
            break
        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})

        try:
            result = client.chat_completions(
                messages=messages,
                doc_id=args.doc_id,
                enable_citations=True,
            )
            reply = (
                result.get("choices", [{}])[0].get("message", {}).get("content")
                or result.get("content")
                or str(result)
            )
            messages.append({"role": "assistant", "content": reply})
            print(f"PageIndex: {reply}\n")
        except Exception as e:
            print(f"Error: {e}\n")


def cmd_list(args):
    """List all indexed documents."""
    client = get_client()
    result = client.list_documents(limit=50)
    docs = result.get("documents") or result.get("data") or result.get("items") or []
    if not docs:
        print("No documents found.")
        print(json.dumps(result, indent=2))
        return
    print(f"{'doc_id':<30} {'name':<40} {'status':<15} {'pages'}")
    print("-" * 95)
    for doc in docs:
        doc_id = doc.get("id") or doc.get("doc_id") or "?"
        name = (doc.get("name") or "")[:38]
        status = doc.get("status") or "?"
        pages = doc.get("pageNum") or "?"
        print(f"{doc_id:<30} {name:<40} {status:<15} {pages}")


def cmd_status(args):
    """Check document processing status."""
    client = get_client()
    doc = client.get_document(args.doc_id)
    ready = client.is_retrieval_ready(args.doc_id)
    doc["retrieval_ready"] = ready
    print(json.dumps(doc, indent=2))


def main():
    parser = argparse.ArgumentParser(description="PageIndex RAG — vectorless reasoning-based document retrieval")
    sub = parser.add_subparsers(dest="command", required=True)

    # upload
    p_upload = sub.add_parser("upload", help="Upload a PDF for indexing")
    p_upload.add_argument("--file", required=True, help="Path to PDF file")
    p_upload.add_argument("--save-id", help="Save doc_id to this file path")

    # ask
    p_ask = sub.add_parser("ask", help="Ask a question about a document")
    p_ask.add_argument("--doc-id", required=True)
    p_ask.add_argument("--query", required=True)
    p_ask.add_argument("--thinking", action="store_true", help="Enable chain-of-thought reasoning")
    p_ask.add_argument("--output", help="Save result to JSON file")

    # chat
    p_chat = sub.add_parser("chat", help="Interactive multi-turn chat with a document")
    p_chat.add_argument("--doc-id", required=True)

    # list
    sub.add_parser("list", help="List all indexed documents")

    # status
    p_status = sub.add_parser("status", help="Check document processing status")
    p_status.add_argument("--doc-id", required=True)

    args = parser.parse_args()

    if args.command == "upload":
        cmd_upload(args)
    elif args.command == "ask":
        cmd_ask(args)
    elif args.command == "chat":
        cmd_chat(args)
    elif args.command == "list":
        cmd_list(args)
    elif args.command == "status":
        cmd_status(args)


if __name__ == "__main__":
    main()
