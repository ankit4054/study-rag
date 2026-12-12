# 📚 Study RAG Assistant

Upload your notes, syllabus or textbooks as PDFs and ask questions about them. The app answers **only from your documents** and shows the **file name and page number** for every answer, so you can check the source.

**🔗 Live demo:** [study-rag-87bkhwscjb3znu7ggvuw47.streamlit.app](https://study-rag-87bkhwscjb3znu7ggvuw47.streamlit.app)  
**💻 Source code:** [github.com/ankit4054/study-rag](https://github.com/ankit4054/study-rag)

## Screenshots
| Login | Chat history and answers with sources |
|---|---|
| ![Login page](docs/login.png) | ![Chat with sources](docs/chat.png) |

## Features
- **Multi-PDF support:** upload several PDFs and ask across all of them, or choose a single file to search.
- **Grounded answers with citations:** answers cite the file and page, for example `(notes.pdf, p. 3)`. The model is told to answer only from the retrieved text.
- **User accounts:** sign up and log in. Passwords are salted and hashed with PBKDF2, never stored as plain text.
- **Saved chat history:** per user and per document scope, stored in SQLite. You can view or delete old chats.
- **Source viewer:** see the exact text chunks used for each answer.
- **Tunable retrieval:** chunk size, overlap and top-k can be changed in the sidebar.
- **Dark and light themes**, with example-question buttons and a clean chat interface.

## How it works
```
PDF -> text per page -> overlapping chunks -> embeddings (MiniLM)
    -> ChromaDB (each chunk stores file name + page)
Question -> embedding -> top-k similar chunks (optionally filtered by file)
         -> LLM (Groq) answers using only those chunks, with citations
```

## Tech stack
| Part | Tool |
|---|---|
| UI | Streamlit (custom CSS theming) |
| PDF reading | pypdf |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| Vector database | ChromaDB (in-memory) |
| LLM | Groq API (`openai/gpt-oss-120b`, configurable) |
| Users and history | SQLite |
| Language | Python |

## Chunk-size experiment
I tested how chunk size affects answer quality on one technical PDF (`N` questions, `k = 6`, overlap 150). Each answer was scored by hand: 1 = correct, 0.5 = partly correct, 0 = wrong or "I don't know".

| Chunk size (characters) | Average score |
|---|---|
| 400 | `FILL-IN` |
| 800 | `FILL-IN` |
| 1700 | `FILL-IN` |

**What I observed:** `WRITE 2-3 SENTENCES ABOUT YOUR OWN RESULTS HERE.`

*Small sample, so treat this as a rough indication, not a benchmark. The script is `evaluate.py`.*

## Run it locally
```bash
git clone https://github.com/ankit4054/study-rag.git
cd study-rag
python -m venv venv
venv\Scripts\activate          # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```
Get a free API key at [console.groq.com](https://console.groq.com), then set it:
```bash
set GROQ_API_KEY=your_key      # Windows cmd   (Mac/Linux: export GROQ_API_KEY=your_key)
streamlit run app.py
```
To use a different model: `set GROQ_MODEL=openai/gpt-oss-20b`.

## Project structure
```
app.py                  Streamlit UI (login, upload, chat, themes)
rag.py                  Chunking, embeddings, retrieval, LLM call
db.py                   SQLite users and chat history
evaluate.py             Chunk-size experiment script
.streamlit/config.toml  Streamlit theme and server settings
```

## Deploy on Streamlit Community Cloud
1. Push this repo to GitHub.
2. Create an app at [share.streamlit.io](https://share.streamlit.io) with `app.py` as the main file.
3. Under **Advanced settings → Secrets**, add: `GROQ_API_KEY = "your_key"`.

## Limitations
- The vector index is stored in memory, so PDFs must be processed again after a restart.
- Scanned PDFs (images without text) are not supported, because there is no OCR yet.
- On Streamlit Cloud the SQLite file is temporary, so accounts and history can reset when the app restarts. A hosted database such as PostgreSQL would fix this.
- With "All documents" selected, only the top-k most similar chunks are used, so broad requests like "summarize" may favour one file.
- Answer quality depends on the retrieved chunks and the LLM. Always check the sources.

## Possible next steps
- Balanced retrieval across files for "All documents"
- A "summarize this document" mode for long PDFs
- Persistent vector store and a hosted database
- OCR for scanned PDFs, and a quiz generator

## Author
**Ankit Choudhary**, B.E. in Artificial Intelligence & Data Science, MBM University, Jodhpur
[LinkedIn](PASTE-LINK) · [GitHub](https://github.com/ankit4054)