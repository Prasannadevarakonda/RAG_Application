"""
Vector Store Service for RAG-based Test Generation

This module handles:
- Document chunking
- Embedding generation
- Vector storage in ChromaDB
- Similarity search for retrieval
"""

import os
from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma


class VectorStoreService:
    """Enterprise RAG Vector Store for Document-based Test Generation"""
    
    def __init__(self, persist_directory: str = "./chroma_db"):
        """
        Initialize vector store with embeddings model
        
        Args:
            persist_directory: Path to persist ChromaDB data
        """
        self.persist_directory = persist_directory
        
        # Use lightweight, fast embedding model (33MB, CPU-friendly)
        print("[VectorStore] Loading embedding model: all-MiniLM-L6-v2")
        self.embedding_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Text splitter for chunking
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,  # ~150-200 words per chunk
            chunk_overlap=100,  # Maintain context across chunks
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len
        )
        
        self.vectordb = None
        print("[VectorStore] Initialized")
    
    def chunk_document(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Chunk document into smaller pieces for embedding
        
        Args:
            text: Full document text
            metadata: Document metadata (filename, source, etc.)
        
        Returns:
            List of chunks with metadata
        """
        print(f"[VectorStore] Chunking document: {len(text)} characters")
        chunks = self.text_splitter.split_text(text)
        
        # Add metadata to each chunk
        chunks_with_metadata = []
        for i, chunk in enumerate(chunks):
            chunk_data = {
                'text': chunk,
                'metadata': {
                    **(metadata or {}),
                    'chunk_index': i,
                    'chunk_count': len(chunks)
                }
            }
            chunks_with_metadata.append(chunk_data)
        
        print(f"[VectorStore] Created {len(chunks)} chunks")
        return chunks_with_metadata
    
    def create_vector_store(self, chunks: List[Dict[str, Any]], document_id: str) -> None:
        """
        Create vector store from document chunks
        
        Args:
            chunks: List of text chunks with metadata
            document_id: Unique identifier for the document
        """
        texts = [chunk['text'] for chunk in chunks]
        metadatas = [chunk['metadata'] for chunk in chunks]
        
        # Add document_id to all metadata
        for meta in metadatas:
            meta['document_id'] = document_id
        
        print(f"[VectorStore] Creating embeddings for {len(texts)} chunks...")
        
        if self.vectordb is None:
            # Create new vector store
            self.vectordb = Chroma.from_texts(
                texts=texts,
                embedding=self.embedding_model,
                metadatas=metadatas,
                persist_directory=self.persist_directory,
                collection_name="test_documents"
            )
        else:
            # Add to existing vector store
            self.vectordb.add_texts(
                texts=texts,
                metadatas=metadatas
            )
        
        print(f"[VectorStore] Vector store created/updated for document: {document_id}")
    
    def retrieve_context(self, query: str, k: int = 5, filter_dict: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Retrieve relevant document chunks based on query
        
        Args:
            query: Search query (e.g., "Retrieval Accuracy Testing")
            k: Number of relevant chunks to retrieve
            filter_dict: Optional metadata filter
        
        Returns:
            List of relevant chunks with metadata and similarity scores
        """
        if self.vectordb is None:
            print("[VectorStore] No vector store exists, loading from disk...")
            try:
                self.vectordb = Chroma(
                    persist_directory=self.persist_directory,
                    embedding_function=self.embedding_model,
                    collection_name="test_documents"
                )
            except Exception as e:
                print(f"[VectorStore] Failed to load vector store: {e}")
                return []
        
        print(f"[VectorStore] Retrieving context for: '{query}'")
        
        # Perform similarity search
        results = self.vectordb.similarity_search_with_score(
            query=query,
            k=k,
            filter=filter_dict
        )
        
        # Format results
        retrieved_chunks = []
        for doc, score in results:
            retrieved_chunks.append({
                'text': doc.page_content,
                'metadata': doc.metadata,
                'similarity_score': float(score)
            })
        
        print(f"[VectorStore] Retrieved {len(retrieved_chunks)} relevant chunks")
        return retrieved_chunks
    
    def get_context_string(self, query: str, k: int = 5) -> str:
        """
        Get concatenated context string for LLM prompting WITH CITATIONS
        
        Args:
            query: Search query
            k: Number of chunks to retrieve
        
        Returns:
            Concatenated context string with source attribution
        """
        chunks = self.retrieve_context(query, k=k)
        
        if not chunks:
            return ""
        
        # Build context string with citations
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            metadata = chunk['metadata']
            
            # Build citation header
            source = metadata.get('filename', 'Unknown')
            page = metadata.get('page_number', 'N/A')
            
            context_parts.append(f"[Source {i}: {source} - Page {page}]")
            context_parts.append(chunk['text'])
            context_parts.append("")  # Blank line between chunks
        
        return "\n".join(context_parts)
    
    def get_context_with_citations(self, query: str, k: int = 5) -> Dict[str, Any]:
        """
        Get context with detailed citation metadata for grounding
        
        Args:
            query: Search query
            k: Number of chunks to retrieve
        
        Returns:
            Dictionary with context string and citation list
        """
        chunks = self.retrieve_context(query, k=k)
        
        if not chunks:
            return {
                'context': '',
                'citations': []
            }
        
        # Build context string
        context_parts = []
        citations = []
        
        for i, chunk in enumerate(chunks, 1):
            metadata = chunk['metadata']
            
            # Extract citation metadata
            citation = {
                'source_id': i,
                'filename': metadata.get('filename', 'Unknown'),
                'page_number': metadata.get('page_number', 'N/A'),
                'source_type': metadata.get('source_type', 'Unknown'),
                'file_path': metadata.get('file_path', ''),
                'similarity_score': chunk.get('similarity_score', 0.0)
            }
            citations.append(citation)
            
            # Build context with citation markers
            context_parts.append(f"[Source {i}: {citation['filename']} - Page {citation['page_number']}]")
            context_parts.append(chunk['text'])
            context_parts.append("")
        
        return {
            'context': "\n".join(context_parts),
            'citations': citations
        }
    
    def clear_vector_store(self, document_id: str = None) -> None:
        """
        Clear vector store (optionally for specific document)
        
        Args:
            document_id: If provided, only delete chunks from this document
        """
        if document_id:
            print(f"[VectorStore] Clearing chunks for document: {document_id}")
            # TODO: Implement document-specific deletion
        else:
            print("[VectorStore] Clearing entire vector store")
            if os.path.exists(self.persist_directory):
                import shutil
                shutil.rmtree(self.persist_directory)
            self.vectordb = None
        
        print("[VectorStore] Cleared")


# Global vector store instance
_vector_store = None


def get_vector_store() -> VectorStoreService:
    """Get or create global vector store instance"""
    global _vector_store
    if _vector_store is None:
        _vector_store = VectorStoreService()
    return _vector_store
