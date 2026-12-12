"""Core RAG logic. Heavy libraries (torch, chromadb) are imported lazily so the app opens fast."""
import os
import re
import threading
import uuid

from pypdf import PdfReader

LLM_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

_embedder = None
_client = None
_embed_lock = threading.Lock()
_client_lock = threading.Lock()


def get_embedder():
    """Load the embedding model once (thread-safe)."""
    global _embedder
    with _embed_lock:
        if _embedder is None:
            from sentence_transformers import SentenceTransformer
            _embedder = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedder


def get_client():
    """Create the in-memory ChromaDB client once (thread-safe)."""
    global _client
    with _client_lock:
        if _client is None:
            import chromadb
            _client = chromadb.EphemeralClient()
    return _client


def warmup():
    """Called in a background thread at app start."""
    get_embedder()
    get_client()


def extract_pages(file) -> list[tuple[int, str]]:
    reader = PdfReader(file)
    return [(i + 1, (p.extract_text() or "").strip()) for i, p in enumerate(reader.pages)]


def chunk_text(text: str, size: int = 800, overlap: int = 150) -> list[str]:
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return [c for c in chunks if c.strip()]


def build_index(docs: dict, size: int, overlap: int):
    """docs = {file_name: [(page_no, text), ...]}. All files share one searchable index.
    Returns (collection, {file_name: number_of_chunks})."""
    texts, metas = [], []
    for name, pages in docs.items():
        for page_no, text in pages:
            for chunk in chunk_text(text, size, overlap):
                texts.append(chunk)
                metas.append({"doc": name, "page": page_no})
    if not texts:
        raise ValueError("No readable text found. Scanned PDFs (images) are not supported yet.")
    collection = get_client().create_collection(f"docs_{uuid.uuid4().hex[:8]}")
    collection.add(ids=[str(i) for i in range(len(texts))], documents=texts,
                   embeddings=get_embedder().encode(texts).tolist(), metadatas=metas)
    counts = {}
    for m in metas:
        counts[m["doc"]] = counts.get(m["doc"], 0) + 1
    return collection, counts


def retrieve(collection, question: str, k: int = 4, doc: str | None = None):
    """Top-k chunks as (text, doc_name, page). Pass doc to search only one file."""
    q_emb = get_embedder().encode([question]).tolist()
    kwargs = {"where": {"doc": doc}} if doc else {}
    res = collection.query(query_embeddings=q_emb, n_results=k, **kwargs)
    return [(t, m["doc"], m["page"]) for t, m in zip(res["documents"][0], res["metadatas"][0])]


def answer(question: str, passages) -> str:
    from groq import Groq
    context = "\n\n".join(f"[{d}, page {p}] {text}" for text, d, p in passages)
    prompt = (
        "Answer the question using ONLY the context below. "
        "If the term is not defined, explain how the document uses or describes it "
        "(for example its role, what it does, which components it works with). "
        "Say 'I don't know' only if the context has nothing relevant at all. "
        "Cite sources like (notes.pdf, p. 3) using the file name and page shown in the context. "
        "Use plain Markdown only: never use HTML tags such as <br>.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    resp = client.chat.completions.create(
        model=LLM_MODEL, messages=[{"role": "user", "content": prompt}], temperature=0.2)
    text = resp.choices[0].message.content
    return re.sub(r"\s*<br\s*/?>\s*", " ", text, flags=re.I)