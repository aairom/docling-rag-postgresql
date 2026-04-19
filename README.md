# Candidate RAG System with PostgreSQL and Ollama

![Architecture](./Docs/Architecture.md)

A Retrieval-Augmented Generation (RAG) application for querying candidate resumes using PostgreSQL with pgvector, Docling for document processing, and Ollama for embeddings and LLM inference.

## Features

- 📄 **Document Processing**: Extract and chunk resume content using Docling
- 🔍 **Vector Search**: Store and search embeddings in PostgreSQL with pgvector
- 🤖 **Local AI**: Use Ollama for embeddings (granite-embedding:30m) and chat (granite4:latest)
- 💬 **Interactive Chat**: Query candidate information through a Streamlit GUI
- 📊 **Database Management**: View and manage candidate records

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Resumes   │────▶│   Docling    │────▶│   Chunks    │
│ (PDF/DOCX)  │     │  Processing  │     │             │
└─────────────┘     └──────────────┘     └──────┬──────┘
                                                 │
                                                 ▼
                    ┌──────────────┐     ┌─────────────┐
                    │    Ollama    │────▶│ PostgreSQL  │
                    │  Embeddings  │     │  (pgvector) │
                    └──────────────┘     └──────┬──────┘
                                                 │
                                                 ▼
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│    User     │────▶│   Streamlit  │────▶│   Ollama    │
│   Query     │     │     GUI      │     │     LLM     │
└─────────────┘     └──────────────┘     └─────────────┘
```

## Prerequisites

- Python 3.9+
- Podman (or Docker)
- Ollama with models:
  - `granite-embedding:30m` (for embeddings)
  - `granite4:latest` (for chat)

## Installation

### 1. Quick Setup

```bash
# Navigate to project directory
cd docling-rag-postgresql

# Run the setup script
./scripts/setup.sh
```

This will automatically:
- Create a Python virtual environment
- Install all dependencies
- Start PostgreSQL with pgvector
- Create the database schema
- Check for required Ollama models

### 2. Setup PostgreSQL with Podman

```bash
# Start PostgreSQL with pgvector
podman-compose up -d

# Verify it's running
podman ps
```

The database will be initialized with:
- Database: `candidates_rag`
- User: `postgres`
- Password: `postgres`
- Port: `5432`

### 3. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env if needed (default values should work)
```

### 4. Verify Ollama Models

```bash
# Check if models are available
ollama list

# Pull models if needed
ollama pull granite-embedding:30m
ollama pull granite4:latest
```

## Usage

### Start the Application

```bash
# Using the run script
./scripts/run.sh

# Or manually
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Application Tabs

#### 1. 💬 Chat Tab
- Ask questions about candidates
- Filter by specific candidate or search all
- Adjust number of context chunks
- View retrieved context for each response

Example queries:
- "What programming languages does John Smith know?"
- "Which candidate has experience with Python?"
- "Tell me about Sarah Johnson's education"
- "Compare the skills of all candidates"

#### 2. 📋 Candidates Tab
- View all candidates in the database
- See resume loading status
- Check number of chunks per candidate

#### 3. 📤 Load Data Tab
- Load all resumes at once
- Reload individual candidate resumes
- Process documents and generate embeddings

## Database Schema

### Candidates Table
```sql
CREATE TABLE candidates (
    id SERIAL PRIMARY KEY,
    firstname VARCHAR(100),
    lastname VARCHAR(100),
    date_of_birth DATE,
    resume_path VARCHAR(255),
    created_at TIMESTAMP
);
```

### Resume Chunks Table
```sql
CREATE TABLE resume_chunks (
    id SERIAL PRIMARY KEY,
    candidate_id INTEGER REFERENCES candidates(id),
    chunk_text TEXT,
    chunk_index INTEGER,
    embedding vector(384),  -- granite-embedding:30m dimension
    metadata JSONB,
    created_at TIMESTAMP
);
```

## Sample Data

The system includes 4 sample candidates:
1. **John Smith** (1990-05-15) - resume1.docx
2. **Sarah Johnson** (1988-08-22) - resume2.docx
3. **Michael Williams** (1992-03-10) - resume3.docx
4. **Emily Brown** (1995-11-30) - resume4.pdf

## Project Structure

```
docling-rag-postgresql/
├── app.py                      # Streamlit GUI application
├── docker-compose.yml          # PostgreSQL setup
├── init.sql                    # Database initialization
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── README.md                  # This file
├── Docs/                      # Documentation
│   ├── Architecture.md        # System architecture with Mermaid diagrams
│   └── QUICKSTART.md          # Quick start guide
├── scripts/                   # Utility scripts
│   ├── setup.sh              # Setup script
│   └── run.sh                # Run script
├── resumes/                   # Resume files
│   ├── resume1.docx
│   ├── resume2.docx
│   ├── resume3.docx
│   └── resume4.pdf
└── src/                       # Source code
    ├── __init__.py
    ├── config.py              # Configuration management
    ├── database_service.py    # PostgreSQL operations
    ├── document_processor.py  # Docling document processing
    ├── embedding_service.py   # Ollama embeddings
    ├── rag_service.py         # RAG pipeline
    └── data_loader.py         # Resume loading
```

For detailed architecture and workflow diagrams, see [Architecture.md](Docs/Architecture.md).

## Configuration

Edit `.env` to customize:

```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=candidates_rag
DB_USER=postgres
DB_PASSWORD=postgres

# Ollama
OLLAMA_HOST=http://localhost:11434
EMBEDDING_MODEL=granite-embedding:30m
LLM_MODEL=granite4:latest

# Application
CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K_RESULTS=5
```

## Troubleshooting

### PostgreSQL Connection Issues
```bash
# Check if container is running
podman ps

# View logs
podman logs candidates_db

# Restart container
podman-compose restart
```

### Ollama Connection Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama service
ollama serve
```

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Technologies Used

- **[Docling](https://github.com/docling-project/docling)**: Document parsing and chunking
- **[PostgreSQL](https://www.postgresql.org/)**: Database
- **[pgvector](https://github.com/pgvector/pgvector)**: Vector similarity search
- **[Ollama](https://ollama.ai/)**: Local LLM and embeddings
- **[Streamlit](https://streamlit.io/)**: Web interface
- **[Podman](https://podman.io/)**: Container management

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.