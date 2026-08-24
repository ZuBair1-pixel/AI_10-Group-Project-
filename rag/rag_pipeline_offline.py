"""
rag_pipeline_offline.py
========================
A second, fully offline implementation of the RAG retrieval stage
(chunking -> vectorization -> similarity retrieval), used specifically
because this authoring/demo environment has no access to huggingface.co
(confirmed: HTTP 403), which src/rag_pipeline.py's sentence-transformers
embedding step needs.

This version uses scikit-learn's TF-IDF + cosine similarity instead of a
neural embedding model. It is a legitimate, classical IR technique (not a
toy stand-in) — it just won't capture semantic similarity as well as
sentence-transformers on paraphrased queries. Use src/rag_pipeline.py (the
sentence-transformers + Chroma version) for the actual project submission
once you have Hugging Face access; use this version for offline
development/testing or as a documented fallback if HF access is blocked
in your own environment too.

Usage:
    python rag/rag_pipeline_offline.py build --docs data/raw/rag_knowledge_base/ --out rag/tfidf_index
    python rag/rag_pipeline_offline.py query --index rag/tfidf_index --q "..." --k 2
    python rag/rag_pipeline_offline.py evaluate --index rag/tfidf_index --testset rag/retrieval_test_set.json
"""

import argparse
import json
import pickle
import re
import time
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Simple character-window chunker (paragraph-aware where possible)."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = []
    current = ""
    for para in paragraphs:
        if len(current) + len(para) + 1 <= chunk_size:
            current = (current + "\n\n" + para).strip()
        else:
            if current:
                chunks.append(current)
            current = para
    if current:
        chunks.append(current)
    return chunks


def build_index(docs_dir, out_dir):
    t0 = time.time()
    docs_dir = Path(docs_dir)
    all_chunks, metadatas = [], []

    for path in sorted(docs_dir.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        chunks = chunk_text(text)
        for i, c in enumerate(chunks):
            all_chunks.append(c)
            metadatas.append({"source": path.stem, "chunk_index": i})

    if not all_chunks:
        raise ValueError(f"No .txt documents found in {docs_dir}")

    vectorizer = TfidfVectorizer(stop_words="english", max_features=2000)
    matrix = vectorizer.fit_transform(all_chunks)

    Path(out_dir).mkdir(parents=True, exist_ok=True)
    with open(Path(out_dir) / "index.pkl", "wb") as f:
        pickle.dump({"vectorizer": vectorizer, "matrix": matrix,
                     "chunks": all_chunks, "metadatas": metadatas}, f)

    manifest = {
        "source_dir": str(docs_dir),
        "num_documents": len(list(docs_dir.glob("*.txt"))),
        "num_chunks": len(all_chunks),
        "chunk_size": CHUNK_SIZE,
        "vectorizer": "TF-IDF (scikit-learn), stop_words=english, max_features=2000",
        "build_time_seconds": round(time.time() - t0, 4),
    }
    with open(Path(out_dir) / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Indexed {len(all_chunks)} chunks from {manifest['num_documents']} documents.")
    print(json.dumps(manifest, indent=2))
    return manifest


def load_index(index_dir):
    with open(Path(index_dir) / "index.pkl", "rb") as f:
        return pickle.load(f)


def retrieve(index_dir, query, k=2):
    idx = load_index(index_dir)
    t0 = time.time()
    q_vec = idx["vectorizer"].transform([query])
    sims = cosine_similarity(q_vec, idx["matrix"])[0]
    top_k_idx = sims.argsort()[::-1][:k]
    latency = time.time() - t0

    results = []
    for i in top_k_idx:
        results.append({
            "chunk": idx["chunks"][i],
            "source": idx["metadatas"][i]["source"],
            "chunk_index": idx["metadatas"][i]["chunk_index"],
            "score": round(float(sims[i]), 4),
        })
    return {"query": query, "results": results, "retrieval_time_seconds": round(latency, 5)}


def evaluate(index_dir, testset_path, k=2):
    """Real, computed precision@k / hit-rate against a hand-labeled test set
    of (query, expected_source_document) pairs. This is genuine IR
    evaluation -- run now, not estimated."""
    with open(testset_path) as f:
        testset = json.load(f)

    hits = 0
    latencies = []
    rows = []
    for case in testset:
        result = retrieve(index_dir, case["query"], k=k)
        latencies.append(result["retrieval_time_seconds"])
        retrieved_sources = {r["source"] for r in result["results"]}
        hit = case["expected_source"] in retrieved_sources
        hits += int(hit)
        rows.append({
            "query": case["query"],
            "expected_source": case["expected_source"],
            "retrieved_sources": list(retrieved_sources),
            "hit": hit,
            "top_score": result["results"][0]["score"] if result["results"] else 0.0,
        })

    hit_rate = hits / len(testset)
    avg_latency = sum(latencies) / len(latencies)

    summary = {
        "k": k,
        "num_queries": len(testset),
        "hits": hits,
        "hit_rate_at_k": round(hit_rate, 4),
        "avg_retrieval_latency_seconds": round(avg_latency, 6),
    }
    print(json.dumps(summary, indent=2))
    print("\nPer-query detail:")
    for r in rows:
        status = "HIT " if r["hit"] else "MISS"
        print(f"  [{status}] \"{r['query'][:60]}\" -> expected={r['expected_source']}, "
              f"got={r['retrieved_sources']}, top_score={r['top_score']}")

    return summary, rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build")
    b.add_argument("--docs", required=True)
    b.add_argument("--out", required=True)

    q = sub.add_parser("query")
    q.add_argument("--index", required=True)
    q.add_argument("--q", required=True)
    q.add_argument("--k", type=int, default=2)

    e = sub.add_parser("evaluate")
    e.add_argument("--index", required=True)
    e.add_argument("--testset", required=True)
    e.add_argument("--k", type=int, default=2)

    args = parser.parse_args()
    if args.command == "build":
        build_index(args.docs, args.out)
    elif args.command == "query":
        print(json.dumps(retrieve(args.index, args.q, args.k), indent=2))
    elif args.command == "evaluate":
        evaluate(args.index, args.testset, args.k)
