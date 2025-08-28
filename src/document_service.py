"""
Document Service module for Foresight Corporate Strategy Co-pilot
Handles PDF processing, text extraction, and ChromaDB vector storage
"""

import asyncio
import logging
import os
from typing import List, Dict, Any, Optional
import PyPDF2
import chromadb
from chromadb.config import Settings
from config.settings import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DocumentService:
    """Service class for document processing and vector database operations"""
    
    def __init__(self):
        """Initialize document service with ChromaDB"""
        self.chroma_client = None
        self.collection = None
        
        self._initialize_chroma_db()
    
    def _initialize_chroma_db(self):
        """Initialize ChromaDB client and collection"""
        try:
            # Create ChromaDB directory if it doesn't exist
            os.makedirs(config.CHROMA_DB_PATH, exist_ok=True)
            
            # Initialize ChromaDB client
            self.chroma_client = chromadb.PersistentClient(
                path=config.CHROMA_DB_PATH,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Get or create collection for legal documents
            self.collection = self.chroma_client.get_or_create_collection(
                name="legal_documents",
                metadata={"description": "IPC and legal document embeddings"}
            )
            
            logger.info("ChromaDB initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize ChromaDB: {str(e)}")
            raise
    
    def split_text_into_chunks(self, text: str, source: str = "unknown", chunk_size: int = 1000, chunk_overlap: int = 200) -> List[Dict[str, Any]]:
        """Split text into chunks suitable for embedding"""
        try:
            # Simple text splitting implementation
            chunks = []
            words = text.split()
            
            for i in range(0, len(words), chunk_size - chunk_overlap):
                chunk_words = words[i:i + chunk_size]
                chunk_text = ' '.join(chunk_words)
                
                if chunk_text.strip():  # Only process non-empty chunks
                    doc = {
                        "content": chunk_text,
                        "metadata": {
                            "source": source,
                            "chunk_id": len(chunks),
                            "chunk_size": len(chunk_text),
                            "word_count": len(chunk_words)
                        }
                    }
                    chunks.append(doc)
            
            logger.info(f"Split text into {len(chunks)} chunks from {source}")
            return chunks
            
        except Exception as e:
            logger.error(f"Error splitting text into chunks: {str(e)}")
            raise
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            if not os.path.exists(pdf_path):
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
            text = ""
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        page_text = page.extract_text()
                        if page_text.strip():  # Only add non-empty pages
                            text += f"\n\n--- Page {page_num + 1} ---\n\n"
                            text += page_text
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num + 1}: {str(e)}")
                        continue
            
            if not text.strip():
                raise ValueError("No text could be extracted from the PDF")
            
            logger.info(f"Successfully extracted {len(text)} characters from {pdf_path}")
            return text
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF {pdf_path}: {str(e)}")
            raise
    
    async def process_and_store_pdf(self, pdf_path: str, ai_service) -> Dict[str, Any]:
        """Process PDF and store embeddings in ChromaDB"""
        try:
            # Extract text from PDF
            text = self.extract_text_from_pdf(pdf_path)
            
            # Split into chunks
            documents = self.split_text_into_chunks(text, pdf_path)
            
            # Generate embeddings
            texts = [doc["content"] for doc in documents]
            embeddings = await ai_service.generate_embeddings(texts)
            
            # Prepare data for ChromaDB
            ids = [f"{pdf_path}_chunk_{i}" for i in range(len(documents))]
            metadatas = [doc["metadata"] for doc in documents]
            
            # Store in ChromaDB
            await asyncio.to_thread(
                self.collection.add,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            result = {
                "pdf_path": pdf_path,
                "total_chunks": len(documents),
                "total_characters": len(text),
                "embedding_dimensions": len(embeddings[0]) if embeddings else 0,
                "status": "success"
            }
            
            logger.info(f"Successfully processed and stored PDF: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error processing PDF {pdf_path}: {str(e)}")
            return {
                "pdf_path": pdf_path,
                "status": "error",
                "error": str(e)
            }
    
    async def search_documents(self, query: str, ai_service, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search for relevant documents using vector similarity"""
        try:
            # Generate query embedding
            query_embedding = await ai_service.generate_query_embedding(query)
            
            # Search in ChromaDB
            results = await asyncio.to_thread(
                self.collection.query,
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            # Convert results to document dictionaries
            documents = []
            if results["documents"]:
                for i, (doc_text, metadata, distance) in enumerate(
                    zip(results["documents"][0], results["metadatas"][0], results["distances"][0])
                ):
                    # Add similarity score to metadata
                    metadata["similarity_score"] = 1 - distance  # Convert distance to similarity
                    metadata["search_rank"] = i + 1
                    
                    document = {
                        "content": doc_text,
                        "metadata": metadata
                    }
                    documents.append(document)
            
            logger.info(f"Found {len(documents)} relevant documents for query: {query[:100]}...")
            return documents
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    async def initialize_legal_knowledge_base(self, ai_service) -> Dict[str, Any]:
        """Initialize the legal knowledge base by processing the IPC PDF"""
        try:
            ipc_path = config.IPC_PDF_PATH
            
            # Check if IPC PDF exists
            if not os.path.exists(ipc_path):
                return {
                    "status": "error",
                    "message": f"IPC PDF not found at {ipc_path}. Please place the IPC PDF file in the data/ directory."
                }
            
            # Check if documents are already stored
            collection_count = await asyncio.to_thread(self.collection.count)
            if collection_count > 0:
                return {
                    "status": "already_initialized",
                    "message": f"Legal knowledge base ready with {collection_count} document chunks from IPC PDF ✅",
                    "document_count": collection_count
                }
            
            # Process and store the PDF
            logger.info("Initializing legal knowledge base from IPC PDF...")
            result = await self.process_and_store_pdf(ipc_path, ai_service)
            
            if result["status"] == "success":
                return {
                    "status": "initialized",
                    "message": f"Legal knowledge base initialized successfully with {result['total_chunks']} document chunks ✅",
                    "details": result
                }
            else:
                return {
                    "status": "error",
                    "message": "Failed to initialize legal knowledge base",
                    "error": result.get("error", "Unknown error")
                }
                
        except Exception as e:
            logger.error(f"Error initializing legal knowledge base: {str(e)}")
            return {
                "status": "error",
                "message": f"Failed to initialize legal knowledge base: {str(e)}"
            }
    
    async def get_legal_context(self, query: str, ai_service) -> List[Dict[str, Any]]:
        """Get relevant legal context for a query"""
        # Enhance query for better legal document retrieval
        legal_query = f"IPC Indian Penal Code {query} law legal provision section"
        return await self.search_documents(legal_query, ai_service, n_results=3)
    
    def get_database_stats(self) -> Dict[str, Any]:
        """Get statistics about the document database"""
        try:
            if not self.collection:
                return {"error": "Collection not initialized"}
            
            count = self.collection.count()
            return {
                "total_documents": count,
                "collection_name": self.collection.name,
                "database_path": config.CHROMA_DB_PATH,
                "status": "active"
            }
        except Exception as e:
            logger.error(f"Error getting database stats: {str(e)}")
            return {"error": str(e)}
    
    def reset_database(self) -> Dict[str, Any]:
        """Reset the document database (use with caution)"""
        try:
            if self.collection:
                self.chroma_client.delete_collection(self.collection.name)
                self.collection = self.chroma_client.create_collection(
                    name="legal_documents",
                    metadata={"description": "IPC and legal document embeddings"}
                )
            return {"status": "Database reset successfully"}
        except Exception as e:
            logger.error(f"Error resetting database: {str(e)}")
            return {"error": str(e)}

# Global document service instance
document_service = None

def get_document_service() -> DocumentService:
    """Get or create the global document service instance"""
    global document_service
    if document_service is None:
        document_service = DocumentService()
    return document_service
