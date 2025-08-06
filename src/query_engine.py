from llama_cpp import Llama
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from .embedder import DocumentEmbedder
from .vector_store import VectorStore

logger = logging.getLogger(__name__)

class QueryEngine:
    def __init__(self, 
                 llm_model_path: str,
                 embedder: DocumentEmbedder,
                 vector_store: VectorStore,
                 max_tokens: int = 2048,
                 temperature: float = 0.1):
        
        self.embedder = embedder
        self.vector_store = vector_store
        self.max_tokens = max_tokens
        self.temperature = temperature
        
        # Initialize LLM
        try:
            self.llm = Llama(
                model_path=llm_model_path,
                n_ctx=4096,
                verbose=False
            )
            logger.info(f"Loaded LLM model: {llm_model_path}")
        except Exception as e:
            logger.error(f"Failed to load LLM: {e}")
            raise
    
    def query(self, question: str, top_k: int = 5, score_threshold: float = 0.7) -> Dict[str, Any]:
        """Process a user query and return an answer with citations"""
        try:
            # Embed the question
            question_embedding = self.embedder.embed_text(question)
            
            # Retrieve relevant chunks
            search_results = self.vector_store.search(question_embedding, top_k)
            
            # Filter by score threshold
            relevant_chunks = [
                result for result in search_results 
                if result['similarity_score'] >= score_threshold
            ]
            
            if not relevant_chunks:
                return {
                    'answer': "I couldn't find relevant information to answer your question.",
                    'sources': [],
                    'confidence': 0.0
                }
            
            # Create context from relevant chunks
            context = self._build_context(relevant_chunks)
            
            # Generate prompt
            prompt = self._create_prompt(question, context)
            
            # Generate answer
            response = self.llm(
                prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                stop=["Human:", "User:", "\n\n---"]
            )
            
            answer = response['choices'][0]['text'].strip()
            
            return {
                'answer': answer,
                'sources': relevant_chunks,
                'confidence': self._calculate_confidence(relevant_chunks),
                'context_used': len(relevant_chunks)
            }
            
        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            return {
                'answer': f"Error processing query: {str(e)}",
                'sources': [],
                'confidence': 0.0
            }
    
    def _build_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Build context string from relevant chunks"""
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            filename = chunk['metadata'].get('filename', 'Unknown')
            content = chunk['content']
            context_parts.append(f"[Source {i} - {filename}]\n{content}\n")
        
        return "\n".join(context_parts)
    
    def _create_prompt(self, question: str, context: str) -> str:
        """Create a structured prompt for the LLM"""
        prompt_template = """You are a helpful AI assistant that answers questions based on provided document context. Follow these guidelines:

1. Answer the question using ONLY the information provided in the context
2. If the question asks for "how to" or step-by-step instructions, provide a clear numbered list
3. Cite your sources by referencing the source numbers (e.g., "According to Source 1...")
4. If you cannot answer the question based on the context, say so clearly
5. Be concise but comprehensive in your response

Context:
{context}

Question: {question}

Answer:"""
        
        return prompt_template.format(context=context, question=question)
    
    def _calculate_confidence(self, chunks: List[Dict[str, Any]]) -> float:
        """Calculate confidence score based on similarity scores"""
        if not chunks:
            return 0.0
        
        scores = [chunk['similarity_score'] for chunk in chunks]
        return sum(scores) / len(scores)
