import os
import uuid
from typing import List, Dict, Optional
from datetime import datetime
from openai import OpenAI
from pathlib import Path

from .config import settings
from .utils import extract_text_from_file, chunk_text


class RAGService:
    """Service for RAG (Retrieval-Augmented Generation) operations."""
    
    def __init__(self):
        """Initialize the RAG service with OpenAI and Chroma."""
        # Lazy import ChromaDB to avoid compatibility issues at module import time
        import chromadb
        from chromadb.config import Settings as ChromaSettings
        
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        self.embedding_model = settings.EMBEDDING_MODEL
        self.llm_model = settings.LLM_MODEL
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
        self.top_k = settings.TOP_K
        
        # Initialize Chroma client
        self.chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_DB_PATH,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.chroma_client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Store document metadata
        self.documents_metadata: Dict[str, Dict] = {}
        self._load_documents_metadata()
    
    def _load_documents_metadata(self):
        """Load document metadata from Chroma collection."""
        try:
            # Get all documents from collection
            results = self.collection.get()
            if results and results.get("metadatas"):
                for i, doc_id in enumerate(results.get("ids", [])):
                    metadata = results.get("metadatas", [{}])[i]
                    if "document_id" in metadata:
                        doc_uuid = metadata["document_id"]
                        if doc_uuid not in self.documents_metadata:
                            self.documents_metadata[doc_uuid] = {
                                "document_id": doc_uuid,
                                "filename": metadata.get("filename", "unknown"),
                                "upload_date": metadata.get("upload_date", ""),
                                "chunk_count": 0
                            }
                        self.documents_metadata[doc_uuid]["chunk_count"] += 1
        except Exception as e:
            print(f"Warning: Could not load document metadata: {e}")
    
    def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for a text using OpenAI.
        
        Args:
            text: Text to generate embedding for
            
        Returns:
            Embedding vector as a list of floats
        """
        try:
            response = self.openai_client.embeddings.create(
                model=self.embedding_model,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            raise ValueError(f"Error generating embedding: {str(e)}")
    
    def process_document(self, file_path: str, filename: str) -> Dict:
        """
        Process a document: extract text, chunk it, generate embeddings, and store in vector DB.
        
        Args:
            file_path: Path to the uploaded file
            filename: Original filename
            
        Returns:
            Dictionary with document_id and chunks_created
        """
        # Generate unique document ID
        document_id = str(uuid.uuid4())
        file_extension = Path(filename).suffix
        
        # Extract text from file
        text = extract_text_from_file(file_path, file_extension)
        
        if not text:
            raise ValueError("No text could be extracted from the document")
        
        # Chunk the text
        chunks = chunk_text(text, self.chunk_size, self.chunk_overlap)
        
        if not chunks:
            raise ValueError("No chunks could be created from the document")
        
        # Generate embeddings for each chunk
        embeddings = []
        chunk_ids = []
        metadatas = []
        
        for i, chunk in enumerate(chunks):
            embedding = self._generate_embedding(chunk)
            embeddings.append(embedding)
            
            # Create unique chunk ID
            chunk_id = f"{document_id}_chunk_{i}"
            chunk_ids.append(chunk_id)
            
            # Create metadata for chunk
            metadata = {
                "document_id": document_id,
                "filename": filename,
                "upload_date": datetime.now().isoformat(),
                "chunk_index": i,
                "text": chunk[:200]  # Store first 200 chars for reference
            }
            metadatas.append(metadata)
        
        # Store in Chroma
        self.collection.add(
            ids=chunk_ids,
            embeddings=embeddings,
            documents=[chunk for chunk in chunks],
            metadatas=metadatas
        )
        
        # Update document metadata
        self.documents_metadata[document_id] = {
            "document_id": document_id,
            "filename": filename,
            "upload_date": datetime.now().isoformat(),
            "chunk_count": len(chunks)
        }
        
        return {
            "document_id": document_id,
            "chunks_created": len(chunks)
        }
    
    def ask_question(self, question: str, top_k: Optional[int] = None) -> Dict:
        """
        Answer a question using RAG: retrieve relevant chunks and generate answer.
        
        Args:
            question: User's question
            top_k: Number of chunks to retrieve (overrides default if provided)
            
        Returns:
            Dictionary with answer and sources
        """
        if not question or not question.strip():
            raise ValueError("Question cannot be empty")
        
        k = top_k if top_k is not None else self.top_k
        
        # Generate embedding for the question
        query_embedding = self._generate_embedding(question)
        
        # Search for relevant chunks
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )
        
        # Extract relevant chunks and metadata
        if not results or not results.get("documents") or not results["documents"][0]:
            return {
                "answer": "I couldn't find any relevant information in the uploaded documents to answer your question.",
                "sources": [],
                "question": question
            }
        
        relevant_chunks = results["documents"][0]
        metadatas = results.get("metadatas", [[]])[0]
        
        # Combine chunks into context
        context = "\n\n".join([f"[Document: {meta.get('filename', 'unknown')}]\n{chunk}" 
                               for chunk, meta in zip(relevant_chunks, metadatas)])
        
        # Create prompt for OpenAI
        prompt = f"""You are a helpful assistant that answers questions based on the provided context from uploaded documents.

Context from documents:
{context}

Question: {question}

Please provide a comprehensive answer based on the context above. If the context doesn't contain enough information to answer the question, please say so. Do not make up information that isn't in the context."""

        # Generate answer using OpenAI
        try:
            response = self.openai_client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions based on provided document context."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            answer = response.choices[0].message.content
            
            # Extract unique source filenames
            sources = list(set([meta.get("filename", "unknown") for meta in metadatas]))
            
            return {
                "answer": answer,
                "sources": sources,
                "question": question
            }
        except Exception as e:
            raise ValueError(f"Error generating answer: {str(e)}")
    
    def list_documents(self) -> List[Dict]:
        """
        List all uploaded documents.
        
        Returns:
            List of document metadata dictionaries
        """
        # Refresh metadata from collection
        self._load_documents_metadata()
        return list(self.documents_metadata.values())
    
    def delete_document(self, document_id: str) -> bool:
        """
        Delete a document and all its chunks from the vector database.
        
        Args:
            document_id: ID of the document to delete
            
        Returns:
            True if document was deleted, False otherwise
        """
        try:
            # Get all chunks for this document
            results = self.collection.get(
                where={"document_id": document_id}
            )
            
            if results and results.get("ids"):
                # Delete all chunks
                self.collection.delete(ids=results["ids"])
                
                # Remove from metadata
                if document_id in self.documents_metadata:
                    del self.documents_metadata[document_id]
                
                return True
            return False
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False


# Global RAG service instance (lazy initialization)
_rag_service_instance = None

def get_rag_service() -> RAGService:
    """Get or create the global RAG service instance."""
    global _rag_service_instance
    if _rag_service_instance is None:
        _rag_service_instance = RAGService()
    return _rag_service_instance

# For backward compatibility, create a property-like access
class RAGServiceProxy:
    """Proxy to lazy-load the RAG service."""
    def __getattr__(self, name):
        return getattr(get_rag_service(), name)

rag_service = RAGServiceProxy()
