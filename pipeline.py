"""
RAG Ingestion Pipeline
======================
Parses documents and indexes them into ChromaDB and FAISS.
"""

import os
import json
from typing import List, Dict, Any
from parser_factory import parse_file
from vectorstores import ChromaVectorStore, FAISSVectorStore


class RAGPipeline:
    def __init__(
        self,
        chroma_dir: str = "./chroma_db",
        faiss_path: str = "./faiss_index/store",
        collection_name: str = "rag_documents",
    ):
        os.makedirs(os.path.dirname(faiss_path), exist_ok=True)

        self.chroma = ChromaVectorStore(
            collection_name=collection_name,
            persist_directory=chroma_dir
        )
        self.faiss = FAISSVectorStore(index_path=faiss_path)

    def ingest_file(self, file_path: str) -> Dict[str, Any]:
        """Parse a single file and index it into both vector stores."""
        print(f"\n[Pipeline] Ingesting: {file_path}")

        parsed = parse_file(file_path)
        doc_dict = parsed.to_dict()

        print(f"[Pipeline] Parsed {len(parsed.text)} characters from '{parsed.metadata['source']}'")

        self.chroma.add_documents([doc_dict])
        self.faiss.add_documents([doc_dict])

        return doc_dict

    def ingest_directory(self, directory: str) -> List[Dict[str, Any]]:
        """Parse all supported files in a directory."""
        supported_exts = {".pdf", ".docx", ".html", ".htm", ".txt", ".csv", ".json"}
        results = []

        for filename in os.listdir(directory):
            ext = os.path.splitext(filename)[1].lower()
            if ext in supported_exts:
                file_path = os.path.join(directory, filename)
                try:
                    result = self.ingest_file(file_path)
                    results.append(result)
                except Exception as e:
                    print(f"[Pipeline] ERROR processing {filename}: {e}")

        print(f"\n[Pipeline] Done. {len(results)} file(s) indexed.")
        return results

    def stats(self) -> Dict[str, int]:
        """Return document counts from both stores."""
        return {
            "chroma_count": self.chroma.count(),
            "faiss_count": self.faiss.count()
        }


# ── CLI ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    pipeline = RAGPipeline()

    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python pipeline.py ingest <file_or_directory>")
        print("  python pipeline.py stats")
        sys.exit(1)

    command = sys.argv[1]

    if command == "ingest":
        target = sys.argv[2]
        if os.path.isdir(target):
            results = pipeline.ingest_directory(target)
            print(f"\n[Results] {len(results)} file(s) parsed and indexed.\n")
            for r in results:
                print(json.dumps(r, indent=2, default=str))
        else:
            result = pipeline.ingest_file(target)
            print("\n[Result]")
            print(json.dumps(result, indent=2, default=str))

    elif command == "stats":
        stats = pipeline.stats()
        print("\n[Vector Store Stats]")
        print(f"  ChromaDB : {stats['chroma_count']} document(s)")
        print(f"  FAISS    : {stats['faiss_count']} document(s)")

    else:
        print(f"Unknown command: {command}")
        sys.exit(1)