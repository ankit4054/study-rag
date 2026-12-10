"""Streamlit UI. Run with: streamlit run app.py"""
import streamlit as st

import rag

st.set_page_config(page_title="Study RAG Assistant", page_icon="📚")
st.title("📚 Chat with your PDFs")

with st.sidebar:
    st.header("Settings")
    size = st.slider("Chunk size (characters)", 300, 2000, 800, 100)
    overlap = st.slider("Chunk overlap", 0, 400, 150, 50)
    k = st.slider("Chunks to retrieve (k)", 1, 8, 4)
    file = st.file_uploader("Upload a PDF", type="pdf")
    if file and st.button("Process PDF"):
        with st.spinner("Reading, chunking and embedding..."):
            pages = rag.extract_pages(file)
            st.session_state.collection, n = rag.build_index(pages, size, overlap)
            st.session_state.messages = []
        st.success(f"Indexed {n} chunks from {len(pages)} pages.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if q := st.chat_input("Ask a question about your PDF"):
    if "collection" not in st.session_state:
        st.warning("Upload and process a PDF first.")
        st.stop()
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        passages = rag.retrieve(st.session_state.collection, q, k)
        reply = rag.answer(q, passages)
        st.markdown(reply)
        with st.expander("Sources"):
            for text, page in passages:
                st.markdown(f"**Page {page}**: {text[:300]}...")
    st.session_state.messages.append({"role": "assistant", "content": reply})
