"""Study RAG Assistant - themed UI (dark + light). Run: streamlit run app.py
Needs db.py and rag.py in the same folder."""
import html
import threading

import streamlit as st

import db
import rag  # fast now: heavy libraries load lazily

st.set_page_config(page_title="Study RAG Assistant", page_icon="📚", layout="centered")
db.init_db()


@st.cache_resource
def start_warmup() -> bool:
    """Load the embedding model in the background so the page appears immediately."""
    threading.Thread(target=rag.warmup, daemon=True).start()
    return True


start_warmup()

# ---------------- Theme: one palette, two versions ----------------
DARK = """:root{color-scheme:dark;--bg:#0F1117;--sidebar:linear-gradient(180deg,#1B1640 0%,#12182B 100%);--disabled:#2A3042;--panel:#171A23;--input:#1B1F2B;
--border:#2B3142;--text:#E8EAF0;--muted:#9AA0B4;--accent:#7C5CFF;--accent-text:#B7A8FF;--soft:#7C5CFF22;}"""
LIGHT = """:root{color-scheme:light;--bg:#F6F7FB;--sidebar:linear-gradient(180deg,#EAE5FF 0%,#DCEBFF 100%);--disabled:#E3E6EF;--panel:#FFFFFF;--input:#FFFFFF;
--border:#D9DDE8;--text:#1F2433;--muted:#5F6677;--accent:#6246D8;--accent-text:#5B3FD1;--soft:#EEE9FF;}"""

BASE_CSS = """
#MainMenu, footer {visibility:hidden;}
.block-container {padding-top:2rem; max-width:820px;}

/* page surfaces */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {background:var(--bg); color:var(--text);}
[data-testid="stHeader"] {background:transparent;}
[data-testid="stHeader"] *, [data-testid="stToolbar"] * {color:var(--text);}
[data-testid="stSidebar"] {background:var(--sidebar); border-right:1px solid var(--border);}
[data-testid="stSidebar"] > div {background:transparent;}
[data-testid="stBottom"], [data-testid="stBottom"] > div {background:var(--bg);}

/* text */
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3, [data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] strong, label, [data-testid="stWidgetLabel"] *,
[data-testid="stCaptionContainer"] {color:var(--text);}
[data-testid="stCaptionContainer"] {color:var(--muted);}

/* buttons */
.stButton > button, [data-testid="stBaseButton-secondary"] {
  background:var(--panel); color:var(--text); border:1px solid var(--border); border-radius:10px;}
.stButton > button:hover, [data-testid="stBaseButton-secondary"]:hover {
  border-color:var(--accent); color:var(--accent-text);}
[data-testid="stBaseButton-primary"], button[kind="primary"] {
  background:var(--accent) !important; color:#FFFFFF !important; border:1px solid var(--accent) !important; border-radius:10px;}
[data-testid="stBaseButton-primary"] *, button[kind="primary"] * {color:#FFFFFF !important;}
button:disabled, [data-testid^="stBaseButton"]:disabled {
  background:var(--disabled) !important; color:var(--muted) !important; border:1px solid var(--border) !important;
  opacity:1 !important; cursor:not-allowed;}
button:disabled * {color:var(--muted) !important;}

/* inputs */
[data-baseweb="input"] > div, [data-baseweb="base-input"], [data-baseweb="select"] > div {
  background:var(--input); border-color:var(--border); color:var(--text);}
input, textarea {color:var(--text) !important;}
[data-baseweb="select"] * {color:var(--text);}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="popover"] [role="listbox"] {
  background:var(--panel); color:var(--text);}
[data-baseweb="tab"] {color:var(--muted);}
[data-baseweb="tab"][aria-selected="true"] {color:var(--text);}

/* chat input */
[data-testid="stChatInput"] {background:var(--panel); border:1px solid var(--border); border-radius:14px;}
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] textarea {
  background:transparent !important; color:var(--text); border:none;}
[data-testid="stChatInput"] textarea::placeholder {color:var(--muted);}
[data-testid="stChatInput"] button, [data-testid="stChatInput"] button:disabled {
  background:var(--accent) !important; color:#FFFFFF !important; border:none !important; border-radius:10px;}
[data-testid="stChatInput"] button:disabled {opacity:.55 !important;}
[data-testid="stChatInput"] button svg {fill:#FFFFFF !important; color:#FFFFFF !important;}
[data-testid="stChatMessage"] {background:var(--panel); border:1px solid var(--border);
  border-radius:14px; padding:10px 14px;}

/* uploader + expander + bordered boxes */
[data-testid="stFileUploaderDropzone"] {background:var(--panel); border:1px dashed var(--border);}
[data-testid="stFileUploaderDropzone"] * {color:var(--text);}
[data-testid="stFileUploaderDropzone"] small {color:var(--muted);}
[data-testid="stFileUploaderFile"] * {color:var(--text);}
[data-testid="stExpander"] details {background:var(--panel); border:1px solid var(--border); border-radius:10px;}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {color:var(--text);}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:var(--border);}
hr {border-color:var(--border);}

/* theme toggle pinned to the top-right */
[data-testid="stAppDeployButton"], .stDeployButton {display:none;}
.st-key-theme_toggle {position:fixed; top:.7rem; right:4.5rem; z-index:1000010; width:auto;}
.st-key-theme_toggle button {border-radius:999px; padding:.2rem .9rem; white-space:nowrap;}
.st-key-theme_toggle p {color:var(--text); white-space:nowrap;}
[data-testid="stAlert"] *, [data-testid="stAlertContainer"] *, [data-testid="stException"] * {color:var(--text) !important;}

/* markdown tables, code, avatars, links (fixes unreadable light mode) */
[data-testid="stMarkdownContainer"] table {border-collapse:collapse; display:block; overflow-x:auto; max-width:100%;}
[data-testid="stMarkdownContainer"] th, [data-testid="stMarkdownContainer"] td {
  color:var(--text) !important; background:transparent !important;
  border:1px solid var(--border) !important; padding:8px 10px; vertical-align:top;}
[data-testid="stMarkdownContainer"] th {background:var(--soft) !important; font-weight:600;}
[data-testid="stMarkdownContainer"] code {background:var(--soft) !important; color:var(--accent-text) !important;
  border-radius:6px; padding:1px 6px;}
[data-testid="stMarkdownContainer"] pre {background:var(--input) !important; border:1px solid var(--border);}
[data-testid="stMarkdownContainer"] pre code {background:transparent !important; color:var(--text) !important;}
[data-testid="stMarkdownContainer"] a {color:var(--accent-text);}
[data-testid^="stChatMessageAvatar"] {background:var(--soft) !important;}

/* custom components */
.hero {text-align:center; padding:1.2rem 0 .4rem;}
.hero h1 {font-size:2.3rem; margin-bottom:.2rem; background:linear-gradient(90deg,#7C5CFF,#38BDF8);
  -webkit-background-clip:text; -webkit-text-fill-color:transparent;}
[data-testid="stMarkdownContainer"] .hero p {color:var(--muted); font-size:1.02rem;}
.card {background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:16px 18px; height:100%;}
.card b {color:var(--accent-text);}
.card span {color:var(--muted); font-size:.92rem;}
.docbox {background:var(--panel); border:1px solid var(--border); border-radius:12px; padding:10px 14px; margin:6px 0 12px;}
.chip {display:inline-block; background:var(--soft); color:var(--accent-text); border:1px solid var(--accent);
  border-radius:999px; padding:1px 10px; font-size:.78rem; margin-right:6px;}
.src {border-left:3px solid var(--accent); padding:4px 12px; margin:8px 0; color:var(--muted); font-size:.9rem;}
"""

if "theme_light" not in st.session_state:
    st.session_state.theme_light = st.query_params.get("theme") == "light"


def _flip_theme():
    st.session_state.theme_light = not st.session_state.theme_light


def theme_toggle() -> bool:
    # The label shows the mode you can switch TO. Change the two texts below to rename it.
    label = "🌙 Dark mode" if st.session_state.theme_light else "☀️ Light mode"
    try:
        box = st.container(key="theme_toggle")
    except TypeError:  # very old Streamlit without container keys
        box = st.container()
    with box:
        st.button(label, key="theme_btn", on_click=_flip_theme)
    return st.session_state.theme_light


light = theme_toggle()
st.session_state.theme_light = light
st.query_params["theme"] = "light" if light else "dark"
st.markdown(f"<style>{LIGHT if light else DARK}{BASE_CSS}</style>", unsafe_allow_html=True)


def hero(subtitle: str):
    st.markdown(f'<div class="hero"><h1>📚 Study RAG Assistant</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


# ---------------- Login / Signup ----------------
if "user_id" not in st.session_state or "username" not in st.session_state:
    hero("Upload your notes. Ask questions. Get answers with page numbers.")
    _, mid, _ = st.columns([1, 3, 1])
    with mid:
        tab_in, tab_up = st.tabs(["🔑 Login", "✨ Sign up"])
        with tab_in:
            u = st.text_input("Username", key="li_u")
            p = st.text_input("Password", type="password", key="li_p")
            if st.button("Login", use_container_width=True, type="primary"):
                uid = db.check_user(u.strip(), p)
                if uid:
                    st.session_state.user_id, st.session_state.username = uid, u.strip()
                    st.rerun()
                else:
                    st.error("Wrong username or password.")
        with tab_up:
            u2 = st.text_input("Choose a username", key="su_u")
            p2 = st.text_input("Choose a password (min 6 chars)", type="password", key="su_p")
            if st.button("Create account", use_container_width=True, type="primary"):
                if len(u2.strip()) < 3 or len(p2) < 6:
                    st.error("Username min 3 chars, password min 6 chars.")
                elif db.create_user(u2.strip(), p2):
                    st.success("Account created. Switch to the Login tab.")
                else:
                    st.error("That username is taken.")
    st.stop()

user_id = st.session_state.user_id

# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown(f"### 👤 {st.session_state.username}")
    if st.button("Log out", use_container_width=True):
        for key in ("user_id", "username", "collection", "docs", "scope", "loaded_scope",
                    "messages", "view_doc", "pending_q"):
            st.session_state.pop(key, None)
        st.rerun()

    st.markdown("---")
    st.markdown("#### 1. Upload")
    files = st.file_uploader("PDF files", type="pdf", accept_multiple_files=True,
                             label_visibility="collapsed")

    with st.expander("⚙️ Advanced settings"):
        size = st.slider("Chunk size (characters)", 300, 2000, 800, 100)
        overlap = st.slider("Chunk overlap", 0, 400, 150, 50)
        k = st.slider("Chunks to retrieve (k)", 1, 8, 6)

    st.markdown("#### 2. Process")
    if st.button("Process PDFs", use_container_width=True, type="primary", disabled=not files):
        with st.spinner("Reading, chunking and embedding..."):
            try:
                docs = {f.name: rag.extract_pages(f) for f in files}
                st.session_state.collection, counts = rag.build_index(docs, size, overlap)
                st.session_state.docs = {n: (len(p), counts.get(n, 0)) for n, p in docs.items()}
                st.session_state.scope = "All documents" if len(docs) > 1 else next(iter(docs))
                st.session_state.loaded_scope = None  # reload saved chat for the new scope
                st.toast(f"{len(docs)} document(s) ready!", icon="✅")
            except ValueError as e:
                st.error(str(e))

    st.markdown("---")
    st.markdown("#### 🕘 Past chats")
    docs = db.list_docs(user_id)
    if docs:
        pick = st.selectbox("Document", docs, label_visibility="collapsed")
        c1, c2 = st.columns(2)
        if c1.button("View", use_container_width=True):
            st.session_state.view_doc = pick
        if c2.button("Delete", use_container_width=True):
            db.delete_history(user_id, pick)
            st.session_state.pop("view_doc", None)
            st.rerun()
    else:
        st.caption("No saved chats yet.")


k = locals().get("k", 6)
ready = "collection" in st.session_state

# ---------------- Header ----------------
hero("Ask questions about your PDF and get answers with page numbers")

scope = None
if ready:
    chips = "".join(
        f'<div style="margin:4px 0">📄 <b>{html.escape(n)}</b> &nbsp;'
        f'<span class="chip">{p} pages</span><span class="chip">{c} chunks</span></div>'
        for n, (p, c) in st.session_state.docs.items())
    st.markdown(f'<div class="docbox">{chips}</div>', unsafe_allow_html=True)

    names = list(st.session_state.docs)
    options = (["All documents"] + names) if len(names) > 1 else names
    scope = st.selectbox("💬 Ask about", options, key="scope")
    if st.session_state.get("loaded_scope") != scope:
        st.session_state.messages = db.load_messages(user_id, scope)
        st.session_state.loaded_scope = scope

if "view_doc" in st.session_state:
    with st.container(border=True):
        st.markdown(f"**History: {st.session_state.view_doc}**")
        for m in db.load_messages(user_id, st.session_state.view_doc):
            with st.chat_message(m["role"]):
                st.markdown(m["content"])
        if st.button("Close history"):
            del st.session_state["view_doc"]
            st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------- Empty states ----------------
if not ready:
    c1, c2, c3 = st.columns(3)
    c1.markdown('<div class="card"><b>1 · Upload</b><br><span>Add one or more PDFs (notes, syllabus, textbooks) in the sidebar.</span></div>', unsafe_allow_html=True)
    c2.markdown('<div class="card"><b>2 · Process</b><br><span>The app splits them into chunks and builds one search index.</span></div>', unsafe_allow_html=True)
    c3.markdown('<div class="card"><b>3 · Ask</b><br><span>Get answers grounded in your document, with sources.</span></div>', unsafe_allow_html=True)
elif not st.session_state.messages:
    st.markdown("##### Try asking")
    examples = ["Summarize this document", "List the key topics covered", "What are the main takeaways?"]
    cols = st.columns(len(examples))
    for col, ex in zip(cols, examples):
        if col.button(ex, use_container_width=True):
            st.session_state.pending_q = ex
            st.rerun()


# ---------------- Chat ----------------
def render_sources(passages):
    with st.expander(f"📎 Sources ({len(passages)})"):
        for text, doc_name, page in passages:
            st.markdown(f'<div class="src"><span class="chip">{html.escape(doc_name)} · p.{page}</span>'
                        f'{html.escape(text[:280])}...</div>',
                        unsafe_allow_html=True)


for m in st.session_state.messages:
    with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🤖"):
        st.markdown(m["content"])

q = st.chat_input("Ask a question about your PDF")
if "pending_q" in st.session_state:
    q = st.session_state.pop("pending_q")

if q:
    if not ready:
        st.warning("Upload PDFs and click **Process PDFs** first.")
        st.stop()
    doc = scope  # chat history is saved per scope (one file or "All documents")
    st.session_state.messages.append({"role": "user", "content": q})
    db.save_message(user_id, doc, "user", q)
    with st.chat_message("user", avatar="🧑‍🎓"):
        st.markdown(q)
    with st.chat_message("assistant", avatar="🤖"):
        try:
            with st.spinner("Thinking..."):
                passages = rag.retrieve(st.session_state.collection, q, k,
                                        None if scope == "All documents" else scope)
                reply = rag.answer(q, passages)
            st.markdown(reply)
            render_sources(passages)
            st.session_state.messages.append({"role": "assistant", "content": reply})
            db.save_message(user_id, doc, "assistant", reply)
        except Exception as e:
            st.error(f"Something went wrong: {e}")