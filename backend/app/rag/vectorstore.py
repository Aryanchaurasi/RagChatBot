import os
import faiss
import pickle
from typing import List, Tuple
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.in_memory import InMemoryDocstore
from langchain_community.vectorstores import FAISS
from langchain.schema import Document
import numpy as np

class VectorStore:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        self.vector_store = None
        self.index_path = "faiss_index"
        self.load_index()
    
    def load_index(self):
        """Load existing FAISS index or create new one"""
        try:
            if os.path.exists(f"{self.index_path}.faiss"):
                self.vector_store = FAISS.load_local(
                    self.index_path, 
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
        except Exception:
            self.vector_store = None
    
    def add_documents(self, texts: List[str], metadatas: List[dict] = None) -> int:
        """Add documents to vector store"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        
        chunks = []
        for i, text in enumerate(texts):
            doc_chunks = text_splitter.split_text(text)
            for chunk in doc_chunks:
                metadata = metadatas[i] if metadatas else {"source": f"doc_{i}"}
                chunks.append(Document(page_content=chunk, metadata=metadata))
        
        if self.vector_store is None:
            self.vector_store = FAISS.from_documents(chunks, self.embeddings)
        else:
            self.vector_store.add_documents(chunks)
        
        self.save_index()
        return len(chunks)
    
    def similarity_search(self, query: str, k: int = 3) -> List[Tuple[Document, float]]:
        """Search for similar documents"""
        if self.vector_store is None:
            return []
        
        try:
            docs_and_scores = self.vector_store.similarity_search_with_score(query, k=k)
            return docs_and_scores
        except Exception:
            return []
    
    def save_index(self):
        """Save FAISS index to disk"""
        if self.vector_store:
            self.vector_store.save_local(self.index_path)
    
    def clear_index(self):
        """Clear the vector store"""
        self.vector_store = None
        if os.path.exists(f"{self.index_path}.faiss"):
            os.remove(f"{self.index_path}.faiss")
        if os.path.exists(f"{self.index_path}.pkl"):
            os.remove(f"{self.index_path}.pkl")