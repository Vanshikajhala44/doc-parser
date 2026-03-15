# RAG Document Parser

A document parsing utility built for RAG (Retrieval-Augmented Generation) pipelines.  
It extracts plain text from multiple file formats and indexes them into **ChromaDB** and **FAISS** vector stores — making documents searchable via semantic similarity.

---

## What It Does

1. **Parses** documents (PDF, DOCX, HTML, TXT, CSV, JSON) into plain text
2. **Stores** the extracted text as vector embeddings in ChromaDB and FAISS
3. **Returns** structured output with text and metadata for every document

---

## Supported Formats

| Format | Parser Used |
|--------|-------------|
| `.pdf` | PyMuPDF (fallback: pdfplumber) |
| `.docx` | python-docx |
| `.html` | BeautifulSoup4 |
| `.txt` | Python built-in |
| `.csv` | Python built-in csv |
| `.json` | Python built-in json |

---

## Setup

# Step 1 — Create virtual environment
python -m venv venv

# Step 2 — Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Step 3 — Install dependencies
pip install -r requirements.txt

## Usage

### Option A — Command Line (Terminal)

```bash
# Parse and index a single file
python pipeline.py ingest "document.pdf"

# Parse and index all files in a folder
python pipeline.py ingest sample_docs/

# Check how many documents are stored in ChromaDB & FAISS
python pipeline.py stats
```

### Option B — Web UI (Browser)

```bash
streamlit run app.py
```

Then open **http://localhost:8501** in your browser.  
Upload any supported file → click **Parse & Index** → view structured output instantly.

---

## Output Format

Every parsed document returns the following structured output:

```json
{
  "text": "...full extracted plain text from the document...",
  "metadata": {
    "source": "file.pdf",
    "document_type": "pdf"
  }
}
```

- **`text`** — Complete plain text extracted from the document
- **`metadata.source`** — Original filename
- **`metadata.document_type`** — Format of the file (pdf, docx, txt, etc.)

---

## Project Structure

```
docparser/
│
├── parsers/
│   ├── base_parser.py       # Base class — defines ParsedDocument structure
│   ├── pdf_parser.py        # Extracts text from PDF files
│   ├── docx_parser.py       # Extracts text + tables from Word documents
│   ├── html_parser.py       # Strips HTML tags, extracts readable text
│   ├── txt_parser.py        # Reads plain text files directly
│   ├── csv_parser.py        # Converts CSV rows into readable text
│   └── json_parser.py       # Flattens JSON structure into text
│
├── vectorstores/
│   ├── chroma_store.py      # ChromaDB — persistent vector store (cosine similarity)
│   └── faiss_store.py       # FAISS — fast vector store (L2 distance), saved to disk
│
├── pipeline.py              # Main pipeline — connects parsers + vector stores
├── parser_factory.py        # Auto-selects correct parser based on file extension
├── app.py                   # Streamlit web UI
├── sample_docs/             # Sample files for testing (txt, csv, json, html)
└── requirements.txt         # All required dependencies
```

---

## Quick Demo

```bash
# 1. Ingest sample documents
python pipeline.py ingest sample_docs/

# 2. Check stats — confirms documents are stored in both DBs
python pipeline.py stats
```

Expected output:
```
[Vector Store Stats]
  ChromaDB : 4 document(s)
  FAISS    : 4 document(s)
```

---

## Vector Store Comparison

| | ChromaDB | FAISS |
|--|----------|-------|
| Similarity | Cosine | L2 Distance |
| Persistence | Auto (folder) | Saved as `.index` file |
| Best For | Development | Production / large scale |

Both stores use **`all-MiniLM-L6-v2`** (sentence-transformers) for generating embeddings.