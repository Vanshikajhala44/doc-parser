"""
RAG Document Parser
Run: streamlit run app.py
"""

import os
import sys
import tempfile
import streamlit as st

st.set_page_config(page_title="Document Parser", page_icon="", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0f0f23 100%);
    min-height: 100vh;
}

header { visibility: hidden; }

h1 {
    font-family: 'Inter', sans-serif !important;
    font-weight: 700 !important;
    font-size: 2rem !important;
    color: #ffffff !important;
    letter-spacing: -0.5px;
}

h2, h3 {
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    color: #e2e8f0 !important;
}

p, li, label {
    color: #94a3b8 !important;
}

/* Metric cards */
[data-testid="metric-container"] {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
    padding: 1.2rem 1.5rem !important;
    backdrop-filter: blur(10px);
}
[data-testid="metric-container"] label {
    font-size: 0.75rem !important;
    color: #64748b !important;
    font-family: 'JetBrains Mono', monospace !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 1.8rem !important;
    font-weight: 700 !important;
    color: #ffffff !important;
}
[data-testid="stMetricDelta"] {
    color: #4ade80 !important;
    font-size: 0.8rem !important;
}

/* Primary button */
.stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    padding: 0.65rem 2rem !important;
    letter-spacing: 0.01em !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3) !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    box-shadow: 0 6px 20px rgba(99, 102, 241, 0.5) !important;
    transform: translateY(-1px) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.03) !important;
    border: 2px dashed rgba(99, 102, 241, 0.4) !important;
    border-radius: 14px !important;
    padding: 1rem !important;
    transition: border-color 0.2s ease !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: rgba(99, 102, 241, 0.8) !important;
}

/* Alerts */
.stSuccess {
    background: rgba(74, 222, 128, 0.1) !important;
    border: 1px solid rgba(74, 222, 128, 0.3) !important;
    border-radius: 10px !important;
    color: #4ade80 !important;
}
.stError {
    background: rgba(248, 113, 113, 0.1) !important;
    border: 1px solid rgba(248, 113, 113, 0.3) !important;
    border-radius: 10px !important;
}
.stInfo {
    background: rgba(99, 102, 241, 0.1) !important;
    border: 1px solid rgba(99, 102, 241, 0.3) !important;
    border-radius: 10px !important;
}

/* Expander */
[data-testid="stExpander"] {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary {
    color: #94a3b8 !important;
    font-size: 0.85rem !important;
}

/* Divider */
hr {
    border-color: rgba(255,255,255,0.08) !important;
    margin: 1.5rem 0 !important;
}

/* JSON output */
.stJson {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
    background: rgba(0,0,0,0.3) !important;
    border-radius: 8px !important;
}

/* Caption */
.stCaption {
    color: #64748b !important;
    font-size: 0.82rem !important;
}

/* Markdown text */
.stMarkdown p {
    color: #94a3b8 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Load Pipeline ──────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner="Initializing pipeline...")
def load_pipeline():
    try:
        sys.path.insert(0, os.path.dirname(__file__))
        from pipeline import RAGPipeline
        return RAGPipeline(), None
    except Exception as e:
        return None, str(e)

pipeline, err = load_pipeline()

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.title("  Document Parser")
st.caption("Parse documents into plain text · Index into ChromaDB & FAISS vector stores")
st.divider()

if err:
    st.error(f"Pipeline failed to load: {err}")
    st.code("pip install -r requirements.txt")
    st.stop()

# ── DB Stats ───────────────────────────────────────────────────────────────────
stats = pipeline.stats()
col1, col2 = st.columns(2)
col1.metric(" ChromaDB", f"{stats.get('chroma_count', 0)}", "documents indexed")
col2.metric(" FAISS", f"{stats.get('faiss_count', 0)}", "documents indexed")

st.divider()

# ── Upload ─────────────────────────────────────────────────────────────────────
st.subheader("Upload Documents")
st.caption("Supported formats: PDF · DOCX · HTML · TXT · CSV · JSON — Max 200MB per file")

files = st.file_uploader(
    "Drop files here or click to browse",
    accept_multiple_files=True,
    type=["pdf", "docx", "html", "htm", "txt", "csv", "json"],
    label_visibility="collapsed"
)

if files:
    st.markdown(f"**{len(files)} file(s) selected**")
    if st.button("Parse & Index →", type="primary", use_container_width=True):
        for f in files:
            ext = os.path.splitext(f.name)[1].lower()
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
                tmp.write(f.read())
                tmp_path = tmp.name
            try:
                with st.spinner(f"Parsing {f.name}..."):
                    result = pipeline.ingest_file(tmp_path)
                    result["metadata"]["source"] = f.name
                    result["metadata"]["file_path"] = f.name

                st.success(f" **{f.name}** — {len(result['text']):,} characters extracted")

                with st.expander("View parsed output"):
                    st.json({
                        "text": result["text"],
                        "metadata": {
                            "source": result["metadata"]["source"],
                            "document_type": result["metadata"]["document_type"]
                        }
                    })

            except Exception as e:
                st.error(f" **{f.name}** — {e}")
            finally:
                os.unlink(tmp_path)

        st.divider()
        updated = pipeline.stats()
        st.markdown("###  Saved to Vector Stores")
        col1, col2 = st.columns(2)
        col1.metric(" ChromaDB", f"{updated.get('chroma_count', 0)}", delta=f"+{len(files)} new")
        col2.metric(" FAISS", f"{updated.get('faiss_count', 0)}", delta=f"+{len(files)} new")