# Study RAG Assistant

Upload a PDF (notes, syllabus, textbook) and ask questions. Answers come only from
the document and show the source pages.

## How it works
PDF -> text per page -> overlapping chunks -> embeddings (MiniLM) -> ChromaDB
-> question embedded -> top-k similar chunks retrieved -> LLM (Groq) answers from them.

## Setup
```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
export GROQ_API_KEY=key    # free key from console.groq.com  (Windows: set GROQ_API_KEY=...)
streamlit run app.py
```

## Tech stack
Python, Streamlit, pypdf, sentence-transformers, ChromaDB, Groq (Llama 3.3)

## Next steps (your work)
- [ ] Multiple documents
- [ ] Login + saved chat history (SQLite)
- [ ] "Generate quiz" button
- [ ] Chunk-size experiment: record which setting answers best
- [ ] Deploy on Streamlit Cloud / Hugging Face Spaces, add screenshots here
