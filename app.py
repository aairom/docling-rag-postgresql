"""Streamlit GUI application for Candidate RAG system."""
import streamlit as st
import logging
from datetime import datetime
import pandas as pd
from pathlib import Path

from src.config import config
from src.database_service import DatabaseService
from src.document_processor import DocumentProcessor
from src.embedding_service import EmbeddingService
from src.rag_service import RAGService
from src.data_loader import DataLoader

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Candidate RAG System",
    page_icon="👔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .candidate-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #e3f2fd;
    }
    .assistant-message {
        background-color: #f5f5f5;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def initialize_services():
    """Initialize all services (cached)."""
    try:
        db_service = DatabaseService()
        doc_processor = DocumentProcessor(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP
        )
        embedding_service = EmbeddingService()
        rag_service = RAGService(
            db_service=db_service,
            embedding_service=embedding_service
        )
        data_loader = DataLoader(
            db_service=db_service,
            doc_processor=doc_processor,
            embedding_service=embedding_service
        )
        return db_service, doc_processor, embedding_service, rag_service, data_loader
    except Exception as e:
        st.error(f"Failed to initialize services: {e}")
        logger.error(f"Service initialization error: {e}")
        return None, None, None, None, None


def display_candidates_table(db_service):
    """Display candidates in a table."""
    st.subheader("📋 Candidate Database")
    
    try:
        candidates = db_service.get_all_candidates()
        
        if not candidates:
            st.info("No candidates found in the database.")
            return
        
        # Convert to DataFrame
        df = pd.DataFrame(candidates)
        df['date_of_birth'] = pd.to_datetime(df['date_of_birth']).dt.strftime('%Y-%m-%d')
        df['created_at'] = pd.to_datetime(df['created_at']).dt.strftime('%Y-%m-%d %H:%M')
        
        # Add chunk count
        chunk_counts = []
        for candidate in candidates:
            count = db_service.get_candidate_chunks_count(candidate['id'])
            chunk_counts.append(count)
        df['chunks_loaded'] = chunk_counts
        
        # Display table
        st.dataframe(
            df[['id', 'firstname', 'lastname', 'date_of_birth', 'resume_path', 'chunks_loaded']],
            use_container_width=True,
            hide_index=True
        )
        
        # Statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Candidates", len(candidates))
        with col2:
            loaded = sum(1 for c in chunk_counts if c > 0)
            st.metric("Resumes Loaded", loaded)
        with col3:
            total_chunks = sum(chunk_counts)
            st.metric("Total Chunks", total_chunks)
            
    except Exception as e:
        st.error(f"Error displaying candidates: {e}")
        logger.error(f"Display error: {e}")


def load_resumes_section(data_loader, db_service):
    """Section for loading resumes."""
    st.subheader("📤 Load Resumes")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🔄 Load All Resumes", use_container_width=True):
            with st.spinner("Processing resumes..."):
                results = data_loader.load_all_resumes()
                
                successful = sum(1 for v in results.values() if v)
                total = len(results)
                
                if successful == total:
                    st.success(f"✅ Successfully loaded all {total} resumes!")
                else:
                    st.warning(f"⚠️ Loaded {successful}/{total} resumes. Check logs for errors.")
    
    with col2:
        candidates = db_service.get_all_candidates()
        if candidates:
            candidate_options = {
                f"{c['firstname']} {c['lastname']} (ID: {c['id']})": c['id']
                for c in candidates
            }
            selected = st.selectbox("Select candidate to reload:", list(candidate_options.keys()))
            
            if st.button("🔄 Reload Selected Resume", use_container_width=True):
                candidate_id = candidate_options[selected]
                with st.spinner(f"Reloading resume for {selected}..."):
                    success = data_loader.reload_candidate_resume(candidate_id)
                    if success:
                        st.success(f"✅ Successfully reloaded resume for {selected}")
                    else:
                        st.error(f"❌ Failed to reload resume for {selected}")


def chat_interface(rag_service, db_service):
    """Chat interface for RAG queries."""
    st.subheader("💬 Chat with Candidate Database")
    
    # Initialize chat history
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Sidebar filters
    with st.sidebar:
        st.header("🔍 Search Filters")
        
        # Candidate filter
        candidates = db_service.get_all_candidates()
        candidate_options = {"All Candidates": None}
        candidate_options.update({
            f"{c['firstname']} {c['lastname']}": c['id']
            for c in candidates
        })
        selected_candidate = st.selectbox(
            "Filter by candidate:",
            list(candidate_options.keys())
        )
        candidate_id = candidate_options[selected_candidate]
        
        # Top K results
        top_k = st.slider("Number of context chunks:", 1, 10, config.TOP_K_RESULTS)
        
        # Clear chat button
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            # Display context if available
            if message["role"] == "assistant" and "context" in message:
                with st.expander("📚 View Retrieved Context"):
                    for i, chunk in enumerate(message["context"], 1):
                        st.markdown(f"**Context {i}** - {chunk['firstname']} {chunk['lastname']} (Similarity: {chunk.get('similarity', 0):.2f})")
                        st.text(chunk['chunk_text'][:300] + "..." if len(chunk['chunk_text']) > 300 else chunk['chunk_text'])
                        st.divider()
    
    # Chat input
    if prompt := st.chat_input("Ask a question about the candidates..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    result = rag_service.chat(
                        query=prompt,
                        candidate_id=candidate_id,
                        top_k=top_k
                    )
                    
                    response = result["response"]
                    context_chunks = result["context_chunks"]
                    
                    st.markdown(response)
                    
                    # Display context
                    if context_chunks:
                        with st.expander("📚 View Retrieved Context"):
                            for i, chunk in enumerate(context_chunks, 1):
                                st.markdown(f"**Context {i}** - {chunk['firstname']} {chunk['lastname']} (Similarity: {chunk.get('similarity', 0):.2f})")
                                st.text(chunk['chunk_text'][:300] + "..." if len(chunk['chunk_text']) > 300 else chunk['chunk_text'])
                                st.divider()
                    
                    # Add assistant message
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "context": context_chunks
                    })
                    
                except Exception as e:
                    error_msg = f"Error generating response: {e}"
                    st.error(error_msg)
                    logger.error(error_msg)


def main():
    """Main application."""
    # Header
    st.markdown('<div class="main-header">👔 Candidate RAG System</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Initialize services
    db_service, doc_processor, embedding_service, rag_service, data_loader = initialize_services()
    
    if not all([db_service, doc_processor, embedding_service, rag_service, data_loader]):
        st.error("Failed to initialize services. Please check your configuration and ensure PostgreSQL and Ollama are running.")
        st.stop()
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "📋 Candidates", "📤 Load Data"])
    
    with tab1:
        chat_interface(rag_service, db_service)
    
    with tab2:
        display_candidates_table(db_service)
    
    with tab3:
        load_resumes_section(data_loader, db_service)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            <p>Powered by Docling, PostgreSQL (pgvector), and Ollama</p>
            <p>Models: granite-embedding:30m (embeddings) | granite4:latest (LLM)</p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()

# Made with Bob
