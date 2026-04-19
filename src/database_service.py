# database_service.py
"""Database service for PostgreSQL operations."""
import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import date
import psycopg2
from psycopg2.extras import RealDictCursor, execute_values
import json

from src.config import config

logger = logging.getLogger(__name__)


class DatabaseService:
    """Manage PostgreSQL database operations."""
    
    def __init__(self):
        """Initialize database service."""
        self.connection = None
        self.connect()
    
    def connect(self):
        """Establish database connection."""
        try:
            self.connection = psycopg2.connect(
                host=config.DB_HOST,
                port=config.DB_PORT,
                database=config.DB_NAME,
                user=config.DB_USER,
                password=config.DB_PASSWORD
            )
            logger.info("Database connection established")
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")
    
    def get_all_candidates(self) -> List[Dict[str, Any]]:
        """Get all candidates from database.
        
        Returns:
            List of candidate records
        """
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT id, firstname, lastname, date_of_birth, resume_path, created_at
                    FROM candidates
                    ORDER BY id
                """)
                candidates = cursor.fetchall()
                return [dict(row) for row in candidates]
        except Exception as e:
            logger.error(f"Error fetching candidates: {e}")
            raise
    
    def get_candidate_by_id(self, candidate_id: int) -> Optional[Dict[str, Any]]:
        """Get candidate by ID.
        
        Args:
            candidate_id: Candidate ID
            
        Returns:
            Candidate record or None
        """
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT id, firstname, lastname, date_of_birth, resume_path, created_at
                    FROM candidates
                    WHERE id = %s
                """, (candidate_id,))
                result = cursor.fetchone()
                return dict(result) if result else None
        except Exception as e:
            logger.error(f"Error fetching candidate {candidate_id}: {e}")
            raise
    
    def insert_resume_chunks(
        self,
        candidate_id: int,
        chunks: List[Dict[str, Any]],
        embeddings: List[List[float]]
    ):
        """Insert resume chunks with embeddings.
        
        Args:
            candidate_id: Candidate ID
            chunks: List of chunk dictionaries
            embeddings: List of embedding vectors
        """
        try:
            with self.connection.cursor() as cursor:
                # Delete existing chunks for this candidate
                cursor.execute(
                    "DELETE FROM resume_chunks WHERE candidate_id = %s",
                    (candidate_id,)
                )
                
                # Prepare data for insertion
                data = [
                    (
                        candidate_id,
                        chunk['text'],
                        chunk['index'],
                        embedding,
                        json.dumps(chunk.get('metadata', {}))
                    )
                    for chunk, embedding in zip(chunks, embeddings)
                ]
                
                # Insert chunks
                execute_values(
                    cursor,
                    """
                    INSERT INTO resume_chunks 
                    (candidate_id, chunk_text, chunk_index, embedding, metadata)
                    VALUES %s
                    """,
                    data,
                    template="(%s, %s, %s, %s::vector, %s::jsonb)"
                )
                
                self.connection.commit()
                logger.info(f"Inserted {len(chunks)} chunks for candidate {candidate_id}")
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Error inserting resume chunks: {e}")
            raise
    
    def search_similar_chunks(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        candidate_id: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar chunks using vector similarity.
        
        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            candidate_id: Optional candidate ID to filter results
            
        Returns:
            List of similar chunks with metadata
        """
        try:
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                if candidate_id:
                    query = """
                        SELECT 
                            rc.id,
                            rc.candidate_id,
                            rc.chunk_text,
                            rc.chunk_index,
                            rc.metadata,
                            c.firstname,
                            c.lastname,
                            1 - (rc.embedding <=> %s::vector) as similarity
                        FROM resume_chunks rc
                        JOIN candidates c ON rc.candidate_id = c.id
                        WHERE rc.candidate_id = %s
                        ORDER BY rc.embedding <=> %s::vector
                        LIMIT %s
                    """
                    cursor.execute(query, (query_embedding, candidate_id, query_embedding, top_k))
                else:
                    query = """
                        SELECT 
                            rc.id,
                            rc.candidate_id,
                            rc.chunk_text,
                            rc.chunk_index,
                            rc.metadata,
                            c.firstname,
                            c.lastname,
                            1 - (rc.embedding <=> %s::vector) as similarity
                        FROM resume_chunks rc
                        JOIN candidates c ON rc.candidate_id = c.id
                        ORDER BY rc.embedding <=> %s::vector
                        LIMIT %s
                    """
                    cursor.execute(query, (query_embedding, query_embedding, top_k))
                
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Error searching similar chunks: {e}")
            raise
    
    def get_candidate_chunks_count(self, candidate_id: int) -> int:
        """Get number of chunks for a candidate.
        
        Args:
            candidate_id: Candidate ID
            
        Returns:
            Number of chunks
        """
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COUNT(*) FROM resume_chunks WHERE candidate_id = %s",
                    (candidate_id,)
                )
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Error counting chunks: {e}")
            raise
    
    def delete_candidate_chunks(self, candidate_id: int):
        """Delete all chunks for a candidate.
        
        Args:
            candidate_id: Candidate ID
        """
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM resume_chunks WHERE candidate_id = %s",
                    (candidate_id,)
                )
                self.connection.commit()
                logger.info(f"Deleted chunks for candidate {candidate_id}")
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Error deleting chunks: {e}")
            raise

# Made with Bob
