import os
import json
import pickle
import numpy as np
from typing import List, Dict, Any


class FAISSVectorStore:
    """
    FAISS vector store for storing and querying parsed documents.
    Uses sentence-transformers for embeddings.
    """

    def __init__(self, index_path: str = "./faiss_index", model_name: str = "all-MiniLM-L6-v2"):
        try:
            import faiss
        except ImportError:
            raise ImportError("Install faiss: pip install faiss-cpu")

        try:
            from sentence_transformers import SentenceTransformer
        except ImportError:
            raise ImportError("Install sentence-transformers: pip install sentence-transformers")

        self.index_path = index_path
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()

        import faiss as faiss_lib
        self.faiss = faiss_lib

        # In-memory document store (text + metadata)
        self.documents: List[Dict[str, Any]] = []

        # Load existing index if available
        if os.path.exists(f"{index_path}.index"):
            self.index = faiss_lib.read_index(f"{index_path}.index")
            with open(f"{index_path}.docs", "rb") as f:
                self.documents = pickle.load(f)
            print(f"[FAISS] Loaded existing index with {self.index.ntotal} vectors.")
        else:
            self.index = faiss_lib.IndexFlatL2(self.dimension)
            print(f"[FAISS] Created new IndexFlatL2 with dimension {self.dimension}.")

    def _embed(self, texts: List[str]) -> np.ndarray:
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        return embeddings.astype("float32")

    def add_documents(self, documents: List[Dict[str, Any]]) -> List[int]:
        """
        Add parsed documents to FAISS.
        Each document should have 'text' and 'metadata' keys.
        Returns list of integer IDs (index positions).
        """
        texts = [doc["text"] for doc in documents]
        embeddings = self._embed(texts)

        start_id = len(self.documents)
        self.index.add(embeddings)
        self.documents.extend(documents)

        ids = list(range(start_id, start_id + len(documents)))
        print(f"[FAISS] Added {len(ids)} document(s). Total: {self.index.ntotal}")

        self._save()
        return ids

    def query(self, query_text: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Query FAISS for similar documents.
        Returns list of results with text, metadata, and distance.
        """
        if self.index.ntotal == 0:
            print("[FAISS] Index is empty.")
            return []

        query_embedding = self._embed([query_text])
        distances, indices = self.index.search(query_embedding, min(n_results, self.index.ntotal))

        output = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx == -1:
                continue
            doc = self.documents[idx]
            output.append({
                "text": doc["text"],
                "metadata": doc["metadata"],
                "distance": float(dist),
            })
        return output

    def count(self) -> int:
        return self.index.ntotal

    def _save(self):
        """Persist index and document store to disk."""
        os.makedirs(os.path.dirname(self.index_path) if os.path.dirname(self.index_path) else ".", exist_ok=True)
        self.faiss.write_index(self.index, f"{self.index_path}.index")
        with open(f"{self.index_path}.docs", "wb") as f:
            pickle.dump(self.documents, f)

    def reset(self):
        """Clear the FAISS index and document store."""
        self.index = self.faiss.IndexFlatL2(self.dimension)
        self.documents = []
        print("[FAISS] Index reset.")