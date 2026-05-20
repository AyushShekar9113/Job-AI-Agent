"""Vector search service using FAISS and SentenceTransformers"""

from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from typing import List, Tuple
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


class VectorService:
    """Service for vector embeddings and similarity search"""
    
    def __init__(self):
        """Initialize embedding model"""
        self.model = SentenceTransformer(settings.embedding_model)
        self.dimension = settings.vector_dimension
        logger.info(f"Loaded embedding model: {settings.embedding_model}")
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text
        
        Args:
            text: Input text
        
        Returns:
            Embedding vector as list of floats
        """
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise
    
    def generate_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts
        
        Args:
            texts: List of input texts
        
        Returns:
            List of embedding vectors
        """
        try:
            embeddings = self.model.encode(texts, convert_to_numpy=True)
            return embeddings.tolist()
        
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise
    
    def calculate_similarity(
        self,
        embedding1: List[float],
        embedding2: List[float]
    ) -> float:
        """
        Calculate cosine similarity between two embeddings
        
        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector
        
        Returns:
            Similarity score (0-1)
        """
        try:
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)
            
            # Cosine similarity
            similarity = np.dot(vec1, vec2) / (
                np.linalg.norm(vec1) * np.linalg.norm(vec2)
            )
            
            # Convert to 0-1 range (from -1 to 1)
            similarity = (similarity + 1) / 2
            
            return float(similarity)
        
        except Exception as e:
            logger.error(f"Error calculating similarity: {e}")
            raise
    
    def create_faiss_index(
        self,
        embeddings: List[List[float]]
    ) -> faiss.IndexFlatL2:
        """
        Create FAISS index from embeddings
        
        Args:
            embeddings: List of embedding vectors
        
        Returns:
            FAISS index
        """
        try:
            embeddings_array = np.array(embeddings).astype('float32')
            
            # Create flat L2 index
            index = faiss.IndexFlatL2(self.dimension)
            index.add(embeddings_array)
            
            logger.info(f"Created FAISS index with {len(embeddings)} vectors")
            return index
        
        except Exception as e:
            logger.error(f"Error creating FAISS index: {e}")
            raise
    
    def search_similar(
        self,
        query_embedding: List[float],
        index: faiss.IndexFlatL2,
        k: int = 10
    ) -> Tuple[List[float], List[int]]:
        """
        Search for similar vectors in FAISS index
        
        Args:
            query_embedding: Query embedding vector
            index: FAISS index to search
            k: Number of results to return
        
        Returns:
            Tuple of (distances, indices)
        """
        try:
            query_array = np.array([query_embedding]).astype('float32')
            
            distances, indices = index.search(query_array, k)
            
            return distances[0].tolist(), indices[0].tolist()
        
        except Exception as e:
            logger.error(f"Error searching FAISS index: {e}")
            raise


# Global service instance
vector_service = VectorService()
