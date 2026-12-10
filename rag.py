"""Core RAG logic: read PDF -> chunk -> embed -> store -> retrieve -> answer."""
import os
import uuid

import chromadb
from groq import Groq
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

# Small, free, fast embedding model (runs on CPU).
_embedder = SentenceTransformer("all-MiniLM-L6-v2")
_client = chromadb.EphemeralClient()  # in-memory; use PersistentClient("db") to save to disk

LLM_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


def extract_pages(file) -> list[tuple[int, str]]:
    """Return [(page_number, text), ...] for a PDF file object."""
    reader = PdfReader(file)
    return [(i + 1, (p.extract_text() or "").strip()) for i, p in enumerate(reader.pages)]


def chunk_text(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    """Split text into overlapping chunks so answers aren't cut at chunk edges."""
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return [c for c in chunks if c.strip()]


def build_index(pages: list[tuple[int, str]], size: int, overlap: int):
    """Chunk every page, embed the chunks, and store them in a fresh collection."""
    collection = _client.create_collection(f"doc_{uuid.uuid4().hex[:8]}")
    docs, metas = [], []
    for page_no, text in pages:
        for chunk in chunk_text(text, size, overlap):
            docs.append(chunk)
            metas.append({"page": page_no})
    embeddings = _embedder.encode(docs).tolist()
    collection.add(
        ids=[str(i) for i in range(len(docs))],
        documents=docs,
        embeddings=embeddings,
        metadatas=metas,
    )
    return collection, len(docs)


def retrieve(collection, question: str, k: int = 4):
    """Find the k chunks most similar to the question."""
    q_emb = _embedder.encode([question]).tolist()
    res = collection.query(query_embeddings=q_emb, n_results=k)
    return list(zip(res["documents"][0], [m["page"] for m in res["metadatas"][0]]))


def answer(question: str, passages: list[tuple[str, int]]) -> str:
    """Ask the LLM, forcing it to answer only from the retrieved passages."""
    context = "\n\n".join(f"[Page {p}] {text}" for text, p in passages)
    prompt = (
    "Answer the question using ONLY the context below. "
    "If the term is not defined, explain how the document uses or describes it "
    "(for example its role, what it does, which components it works with). "
    "Say 'I don't know' only if the context has nothing relevant at all. "
    "Mention page numbers like (p. 3).\n\n"
    f"Context:\n{context}\n\nQuestion: {question}"
    )
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    resp = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content
