"""
rag_pipeline.py
================
Implements the RAG flow required in Section 11 of the master prompt:

  User Question -> Document Processing -> Chunking -> Embedding ->
  Vector Database -> Similarity Retrieval -> Relevant Context -> LLM -> Response

Usage:
    python src/rag_pipeline.py build --docs data/raw/ --out data/processed/index
    python src/rag_pipeline.py query --index data/processed/index --q "..." --k 4
"""

import argparse
import json
import time
from pathlib import Path

from sentence_transformers import SentenceTransformer
import chromadb
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import (
    TextLoader, PyPDFLoader, DirectoryLoader
)

EMBEDDING_MODEL = "all-MiniLM-L6-v2"   # local, free, 384-dim, fast on CPU
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
COLLECTION_NAME = "rag_knowledge_base"


def load_documents(docs_dir: str):
    """Load .txt and .pdf documents from a directory. Documents params are logged
    for reproducibility (Section 11 documentation requirement)."""
    docs_dir = Path(docs_dir)
    documents = []
    for path in docs_dir.rglob("*"):
        if path.suffix.lower() == ".txt":
            documents.extend(TextLoader(str(path)).load())
        elif path.suffix.lower() == ".pdf":
            documents.extend(PyPDFLoader(str(path)).load())
    return documents


def chunk_documents(documents, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_documents(documents)


def build_index(docs_dir: str, out_dir: str):
    t0 = time.time()
    documents = load_documents(docs_dir)
    if not documents:
        raise ValueError(
            f"No .txt/.pdf documents found in {docs_dir}. "
            "Add your domain knowledge source documents first."
        )
    chunks = chunk_documents(documents)

    embedder = SentenceTransformer(EMBEDDING_MODEL)
    texts = [c.page_content for c in chunks]
    metadatas = [c.metadata for c in chunks]
    ids = [f"chunk_{i}" for i in range(len(chunks))]

    embeddings = embedder.encode(texts, show_progress_bar=True).tolist()

    client = chromadb.PersistentClient(path=out_dir)
    collection = client.get_or_create_collection(COLLECTION_NAME)
    collection.add(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)

    manifest = {
        "source_dir": docs_dir,
        "num_source_documents": len(documents),
        "num_chunks": len(chunks),
        "chunk_size": CHUNK_SIZE,
        "chunk_overlap": CHUNK_OVERLAP,
        "embedding_model": EMBEDDING_MODEL,
        "vector_db": "chromadb (persistent, local)",
        "build_time_seconds": round(time.time() - t0, 2),
    }
    with open(Path(out_dir) / "manifest.json", "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"Indexed {len(chunks)} chunks from {len(documents)} documents in {out_dir}")
    print(json.dumps(manifest, indent=2))


def retrieve(index_dir: str, query: str, k: int = 4):
    embedder = SentenceTransformer(EMBEDDING_MODEL)
    client = chromadb.PersistentClient(path=index_dir)
    collection = client.get_collection(COLLECTION_NAME)

    q_emb = embedder.encode([query]).tolist()
    t0 = time.time()
    results = collection.query(query_embeddings=q_emb, n_results=k)
    retrieval_time = time.time() - t0

    chunks = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    return {
        "query": query,
        "retrieved_chunks": chunks,
        "metadatas": metadatas,
        "distances": distances,
        "retrieval_time_seconds": round(retrieval_time, 4),
    }


PROMPT_TEMPLATE = """You are answering questions using ONLY the context provided below.
If the answer is not contained in the context, say "I don't have enough information
in the provided documents to answer this."

Context:
{context}

Question: {question}

Answer:"""


def build_rag_prompt(query: str, retrieved: dict) -> str:
    context = "\n\n---\n\n".join(retrieved["retrieved_chunks"])
    return PROMPT_TEMPLATE.format(context=context, question=query)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    build_p = sub.add_parser("build")
    build_p.add_argument("--docs", required=True)
    build_p.add_argument("--out", required=True)

    query_p = sub.add_parser("query")
    query_p.add_argument("--index", required=True)
    query_p.add_argument("--q", required=True)
    query_p.add_argument("--k", type=int, default=4)

    args = parser.parse_args()

    if args.command == "build":
        build_index(args.docs, args.out)
    elif args.command == "query":
        result = retrieve(args.index, args.q, args.k)
        print(json.dumps(result, indent=2))
        print("\n--- Prompt sent to LLM ---\n")
        print(build_rag_prompt(args.q, result))
