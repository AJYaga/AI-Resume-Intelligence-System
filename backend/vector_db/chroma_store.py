# backend/vector_db/chroma_store.py

import chromadb
from chromadb.config import Settings

class ChromaStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path="backend/vector_db/chroma_data"
        )

        self.collection = self.client.get_or_create_collection(
            name="resume_embeddings",
            metadata={
                "hnsw:space": "cosine"
            }
        )

    def add_resume(
        self,
        resume_id,
        embedding,
        metadata
    ):
        self.collection.upsert(
            ids=[resume_id],
            embeddings=[embedding],
            metadatas=[metadata]
        )

    def search(
        self,
        query_embedding,
        results=3
    ):
        output = self.collection.query(
            query_embeddings=[
                query_embedding
            ],
            n_results=results
        )
        return output

chroma_store = ChromaStore()