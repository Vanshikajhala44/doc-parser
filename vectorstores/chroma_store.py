import uuid
from typing import List, Dict, Any, Optional


class ChromaVectorStore:
    """
    ChromaDB vector store for storing and querying parsed documents.
    Uses sentence-transformers for embeddings by default.
    """

    def __init__(self, collection_name: str = "rag_documents", persist_directory: str = "./chroma_db"):
        try:
            import chromadb
            from chromadb.utils import embedding_functions
        except ImportError:
            raise ImportError("Install chromadb: pip install chromadb")

        self.persist_directory = persist_directory
        self.collection_name = collection_name

        self.client = chromadb.PersistentClient(path=persist_directory)

        # Use sentence-transformers for embeddings
        self.embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )

        print(f"[ChromaDB] Collection '{collection_name}' ready at '{persist_directory}'")

    def add_documents(self, documents: List[Dict[str, Any]]) -> List[str]:
        """
        Add parsed documents to ChromaDB.
        Each document should have 'text' and 'metadata' keys.
        Returns list of document IDs.
        """
        ids = []
        texts = []
        metadatas = []

        for doc in documents:
            doc_id = str(uuid.uuid4())
            ids.append(doc_id)
            texts.append(doc["text"])
            # ChromaDB metadata values must be str/int/float/bool
            safe_meta = {
                k: (str(v) if not isinstance(v, (str, int, float, bool)) else v)
                for k, v in doc["metadata"].items()
                if v is not None
            }
            metadatas.append(safe_meta)

        self.collection.add(ids=ids, documents=texts, metadatas=metadatas)
        print(f"[ChromaDB] Added {len(ids)} document(s).")
        return ids

    def query(self, query_text: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """
        Query ChromaDB for similar documents.
        Returns list of results with text, metadata, and distance.
        """
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )

        output = []
        for i in range(len(results["documents"][0])):
            output.append({
                "text": results["documents"][0][i],
                "metadata": results["metadatas"][0][i],
                "distance": results["distances"][0][i],
            })
        return output

    def count(self) -> int:
        return self.collection.count()

    def reset(self):
        """Delete and recreate the collection."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            embedding_function=self.embedding_fn,
        )
        print(f"[ChromaDB] Collection '{self.collection_name}' reset.")