# Candidate RAG System Architecture

## System Overview

The Candidate RAG System is a Retrieval-Augmented Generation application that enables intelligent querying of candidate resumes using vector similarity search and local LLM inference.

## High-Level Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UI[Streamlit Web App]
    end
    
    subgraph "Application Layer"
        APP[app.py]
        RAG[RAG Service]
        DL[Data Loader]
    end
    
    subgraph "Processing Layer"
        DOC[Document Processor<br/>Docling]
        EMB[Embedding Service<br/>Ollama]
        DB[Database Service<br/>PostgreSQL]
    end
    
    subgraph "Storage Layer"
        PG[(PostgreSQL<br/>with pgvector)]
        FILES[Resume Files<br/>PDF/DOCX]
    end
    
    subgraph "AI Models"
        EMBED[granite-embedding:30m]
        LLM[granite4:latest]
    end
    
    UI --> APP
    APP --> RAG
    APP --> DL
    APP --> DB
    
    RAG --> EMB
    RAG --> DB
    RAG --> LLM
    
    DL --> DOC
    DL --> EMB
    DL --> DB
    
    DOC --> FILES
    EMB --> EMBED
    DB --> PG
    
    style UI fill:#e1f5ff
    style PG fill:#fff3e0
    style EMBED fill:#f3e5f5
    style LLM fill:#f3e5f5
```

## Data Flow

### 1. Document Ingestion Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant DL as Data Loader
    participant DOC as Document Processor
    participant EMB as Embedding Service
    participant DB as Database Service
    participant PG as PostgreSQL
    participant OL as Ollama

    User->>UI: Click "Load Resumes"
    UI->>DL: load_all_resumes()
    
    loop For each candidate
        DL->>DB: get_candidate_by_id()
        DB->>PG: SELECT candidate
        PG-->>DB: candidate data
        DB-->>DL: candidate info
        
        DL->>DOC: process_document(resume_path)
        DOC->>DOC: Convert PDF/DOCX
        DOC->>DOC: Hierarchical chunking
        DOC-->>DL: chunks[]
        
        DL->>EMB: generate_embeddings(chunks)
        EMB->>OL: Request embeddings
        OL-->>EMB: embedding vectors
        EMB-->>DL: embeddings[]
        
        DL->>DB: insert_resume_chunks()
        DB->>PG: INSERT chunks with vectors
        PG-->>DB: Success
        DB-->>DL: Success
    end
    
    DL-->>UI: Results
    UI-->>User: Display status
```

### 2. RAG Query Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as Streamlit UI
    participant RAG as RAG Service
    participant EMB as Embedding Service
    participant DB as Database Service
    participant PG as PostgreSQL
    participant LLM as Ollama LLM

    User->>UI: Enter query
    UI->>RAG: chat(query, filters)
    
    RAG->>EMB: generate_embedding(query)
    EMB->>EMB: Call Ollama
    EMB-->>RAG: query_embedding
    
    RAG->>DB: search_similar_chunks(embedding, top_k)
    DB->>PG: Vector similarity search
    Note over PG: SELECT ... ORDER BY<br/>embedding <=> query_vector
    PG-->>DB: Similar chunks
    DB-->>RAG: context_chunks[]
    
    RAG->>RAG: Build context prompt
    RAG->>LLM: Generate response
    Note over LLM: granite4:latest<br/>with context
    LLM-->>RAG: Generated answer
    
    RAG-->>UI: Response + context
    UI-->>User: Display answer
```

## Component Architecture

### Application Components

```mermaid
graph LR
    subgraph "src/"
        CONFIG[config.py<br/>Configuration]
        DB_SVC[database_service.py<br/>DB Operations]
        DOC_PROC[document_processor.py<br/>Docling Integration]
        EMB_SVC[embedding_service.py<br/>Ollama Embeddings]
        RAG_SVC[rag_service.py<br/>RAG Pipeline]
        LOADER[data_loader.py<br/>Data Orchestration]
    end
    
    CONFIG --> DB_SVC
    CONFIG --> EMB_SVC
    CONFIG --> RAG_SVC
    
    LOADER --> DOC_PROC
    LOADER --> EMB_SVC
    LOADER --> DB_SVC
    
    RAG_SVC --> EMB_SVC
    RAG_SVC --> DB_SVC
    
    style CONFIG fill:#fff9c4
    style LOADER fill:#c8e6c9
    style RAG_SVC fill:#b3e5fc
```

### Database Schema

```mermaid
erDiagram
    CANDIDATES ||--o{ RESUME_CHUNKS : has
    
    CANDIDATES {
        int id PK
        varchar firstname
        varchar lastname
        date date_of_birth
        varchar resume_path
        timestamp created_at
    }
    
    RESUME_CHUNKS {
        int id PK
        int candidate_id FK
        text chunk_text
        int chunk_index
        vector embedding
        jsonb metadata
        timestamp created_at
    }
```

## Technology Stack

### Core Technologies

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Streamlit | Web UI and user interaction |
| **Backend** | Python 3.9+ | Application logic |
| **Database** | PostgreSQL 16 | Data storage |
| **Vector Search** | pgvector | Similarity search |
| **Document Processing** | Docling | PDF/DOCX parsing and chunking |
| **Embeddings** | Ollama (granite-embedding:30m) | Text vectorization |
| **LLM** | Ollama (granite4:latest) | Response generation |
| **Container** | Podman/Docker | Database deployment |

### Python Dependencies

```mermaid
graph TD
    APP[Application]
    
    APP --> DOCLING[docling>=2.7.0]
    APP --> PSYCOPG[psycopg2-binary]
    APP --> PGVECTOR[pgvector]
    APP --> OLLAMA[ollama>=0.4.0]
    APP --> STREAMLIT[streamlit>=1.31.0]
    APP --> PANDAS[pandas]
    
    style APP fill:#4caf50
    style DOCLING fill:#2196f3
    style OLLAMA fill:#ff9800
    style STREAMLIT fill:#e91e63
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Local Machine"
        subgraph "Python Environment"
            STREAMLIT[Streamlit App<br/>Port 8501]
            PYTHON[Python Services]
        end
        
        subgraph "Podman Container"
            POSTGRES[PostgreSQL + pgvector<br/>Port 5432]
        end
        
        subgraph "Ollama Service"
            OLLAMA_SVC[Ollama Server<br/>Port 11434]
            MODELS[Models:<br/>granite-embedding:30m<br/>granite4:latest]
        end
    end
    
    STREAMLIT --> PYTHON
    PYTHON --> POSTGRES
    PYTHON --> OLLAMA_SVC
    OLLAMA_SVC --> MODELS
    
    style STREAMLIT fill:#e1f5ff
    style POSTGRES fill:#fff3e0
    style OLLAMA_SVC fill:#f3e5f5
```

## Security Considerations

1. **Environment Variables**: Sensitive configuration stored in `.env` file
2. **Database Access**: Local-only PostgreSQL access (localhost:5432)
3. **API Keys**: No external API keys required (fully local)
4. **Data Privacy**: All data processing happens locally

## Scalability Considerations

1. **Vector Index**: IVFFlat index for efficient similarity search
2. **Chunking Strategy**: Hierarchical chunking preserves document structure
3. **Batch Processing**: Embeddings generated in batches
4. **Connection Pooling**: Database connections managed efficiently

## Performance Optimization

1. **Caching**: Streamlit resource caching for service initialization
2. **Vector Dimensions**: 384-dimensional embeddings (granite-embedding:30m)
3. **Top-K Search**: Configurable number of retrieved chunks
4. **Index Tuning**: IVFFlat with 100 lists for optimal search speed

## Future Enhancements

1. **Multi-user Support**: Add authentication and user management
2. **Advanced Filters**: Filter by skills, experience, education
3. **Batch Upload**: Support multiple resume uploads
4. **Export Features**: Export search results and conversations
5. **Analytics Dashboard**: Track usage and query patterns
6. **Model Switching**: Support for different Ollama models
7. **Hybrid Search**: Combine vector and keyword search