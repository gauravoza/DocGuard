import argparse
import logging
import sys
from pathlib import Path
from typing import Optional

from .config import Config
from .embedder import DocumentEmbedder
from .ingest import DocumentIngestor
from .vector_store import VectorStore
from .query_engine import QueryEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class OfflineDocQA:
    def __init__(self, config_path: str = "config.yaml"):
        self.config = Config(config_path)
        self.embedder = None
        self.vector_store = None
        self.query_engine = None
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize all components"""
        try:
            # Initialize embedder
            model_name = self.config.get('embedding.model_name')
            self.embedder = DocumentEmbedder(model_name)
            
            # Initialize vector store
            persist_dir = self.config.get('vector_store.persist_directory')
            collection_name = self.config.get('vector_store.collection_name')
            self.vector_store = VectorStore(persist_dir, collection_name)
            
            # Initialize query engine
            llm_path = self.config.get('llm.model_path')
            if Path(llm_path).exists():
                self.query_engine = QueryEngine(
                    llm_model_path=llm_path,
                    embedder=self.embedder,
                    vector_store=self.vector_store,
                    max_tokens=self.config.get('llm.max_tokens'),
                    temperature=self.config.get('llm.temperature')
                )
            else:
                logger.warning(f"LLM model not found at {llm_path}. Query functionality disabled.")
                
        except Exception as e:
            logger.error(f"Failed to initialize components: {e}")
            raise
    
    def ingest_documents(self, directory_path: Optional[str] = None):
        """Ingest documents from directory"""
        if directory_path is None:
            directory_path = self.config.get('documents.input_directory')
        
        supported_formats = self.config.get('documents.supported_formats')
        chunk_size = self.config.get('embedding.chunk_size')
        chunk_overlap = self.config.get('embedding.chunk_overlap')
        
        logger.info(f"Starting document ingestion from: {directory_path}")
        
        # Process documents
        ingestor = DocumentIngestor(chunk_size, chunk_overlap)
        chunks = ingestor.process_directory(directory_path, supported_formats)
        
        if not chunks:
            logger.warning("No documents processed")
            return
        
        # Generate embeddings
        logger.info(f"Generating embeddings for {len(chunks)} chunks...")
        texts = [chunk.content for chunk in chunks]
        embeddings = self.embedder.embed_batch(texts)
        
        # Store in vector database
        logger.info("Storing chunks in vector database...")
        self.vector_store.add_chunks(chunks, embeddings)
        
        logger.info(f"Successfully ingested {len(chunks)} chunks from {len(set(c.metadata['filename'] for c in chunks))} files")
    
    def query_documents(self, question: str):
        """Query the document collection"""
        if not self.query_engine:
            print("❌ LLM not available. Please check your model path in config.yaml")
            return
        
        print(f"\n🔍 **Question:** {question}")
        print("⏳ Processing query...")
        
        # Get answer
        top_k = self.config.get('retrieval.top_k')
        score_threshold = self.config.get('retrieval.score_threshold')
        
        result = self.query_engine.query(question, top_k, score_threshold)
        
        # Display results
        print(f"\n📝 **Answer:**")
        print(result['answer'])
        
        if result['sources']:
            print(f"\n📚 **Sources Used:** ({len(result['sources'])} chunks)")
            for i, source in enumerate(result['sources'], 1):
                filename = source['metadata']['filename']
                score = source['similarity_score']
                print(f"  {i}. {filename} (similarity: {score:.3f})")
        
        print(f"\n🎯 **Confidence:** {result['confidence']:.3f}")
        print("-" * 60)
    
    def interactive_mode(self):
        """Start interactive Q&A session"""
        if not self.query_engine:
            print("❌ LLM not available. Please check your model path in config.yaml")
            return
        
        stats = self.vector_store.get_stats()
        print(f"\n🤖 **Offline Document Q&A Assistant**")
        print(f"📊 Loaded {stats.get('total_chunks', 0)} document chunks")
        print("💡 Type 'quit' or 'exit' to stop\n")
        
        while True:
            try:
                question = input("❓ Ask a question: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                
                if not question:
                    continue
                
                self.query_documents(question)
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error in interactive mode: {e}")

def main():
    parser = argparse.ArgumentParser(description="Offline Document Q&A Assistant")
    parser.add_argument('--config', default='config.yaml', help='Configuration file path')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Ingest command
    ingest_parser = subparsers.add_parser('ingest', help='Ingest documents')
    ingest_parser.add_argument('--directory', help='Directory containing documents')
    
    # Query command
    query_parser = subparsers.add_parser('query', help='Query documents')
    query_parser.add_argument('question', help='Question to ask')
    
    # Interactive command
    subparsers.add_parser('interactive', help='Start interactive mode')
    
    # Stats command
    subparsers.add_parser('stats', help='Show database statistics')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        app = OfflineDocQA(args.config)
        
        if args.command == 'ingest':
            app.ingest_documents(args.directory)
        elif args.command == 'query':
            app.query_documents(args.question)
        elif args.command == 'interactive':
            app.interactive_mode()
        elif args.command == 'stats':
            stats = app.vector_store.get_stats()
            print(f"Total chunks: {stats.get('total_chunks', 0)}")
            print(f"Collection: {stats.get('collection_name', 'N/A')}")
    
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
