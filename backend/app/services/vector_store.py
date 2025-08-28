import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class VectorStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.chroma_persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection_name = "healthcare_documents"
        self.collection = self._get_or_create_collection()
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def _get_or_create_collection(self):
        """Get or create the document collection"""
        try:
            collection = self.client.get_collection(name=self.collection_name)
            logger.info(f"Retrieved existing collection: {self.collection_name}")
        except Exception:
            collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Healthcare document embeddings"}
            )
            logger.info(f"Created new collection: {self.collection_name}")
        return collection
    
    def add_documents(self, chunks: List[Dict[str, any]]) -> bool:
        """Add document chunks to the vector store"""
        try:
            documents = []
            metadatas = []
            ids = []
            
            for chunk in chunks:
                documents.append(chunk['content'])
                metadatas.append({
                    'source': chunk['source'],
                    'chunk_index': chunk['chunk_index'],
                    'total_chunks': chunk['total_chunks']
                })
                ids.append(chunk['chunk_id'])
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(documents).tolist()
            
            # Add to collection
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            
            logger.info(f"Added {len(chunks)} document chunks to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {str(e)}")
            return False
    
    def search_documents(self, query: str, n_results: int = 5, min_similarity: float = 0.1) -> List[Dict[str, any]]:
        """Search for relevant documents based on query"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()[0]
            
            # Search in collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Process results
            relevant_docs = []
            if results['documents'] and results['documents'][0]:
                for i, (doc, metadata, distance) in enumerate(zip(
                    results['documents'][0],
                    results['metadatas'][0],
                    results['distances'][0]
                )):
                    # Convert distance to similarity (ChromaDB uses cosine distance)
                    similarity = 1 - distance
                    
                    if similarity >= min_similarity:
                        relevant_docs.append({
                            'content': doc,
                            'source': metadata['source'],
                            'chunk_index': metadata['chunk_index'],
                            'similarity': similarity,
                            'rank': i + 1
                        })
            
            logger.info(f"Found {len(relevant_docs)} relevant documents for query")
            return relevant_docs
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    def get_collection_stats(self) -> Dict[str, any]:
        """Get statistics about the document collection"""
        try:
            count = self.collection.count()
            return {
                'total_documents': count,
                'collection_name': self.collection_name
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {str(e)}")
            return {'total_documents': 0, 'collection_name': self.collection_name}
    
    def delete_documents_by_source(self, source: str) -> bool:
        """Delete all documents from a specific source"""
        try:
            # Get all documents from the source
            results = self.collection.get(
                where={"source": source},
                include=['ids']
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} documents from source: {source}")
                return True
            else:
                logger.info(f"No documents found for source: {source}")
                return True
                
        except Exception as e:
            logger.error(f"Error deleting documents from source {source}: {str(e)}")
            return False