# Quick Start Guide

Get the Candidate RAG System up and running in minutes!

## Prerequisites Check

Before starting, ensure you have:

- ✅ Python 3.9 or higher
- ✅ Podman or Docker installed
- ✅ Ollama installed and running
- ✅ Resume files in the `resumes/` folder

## Step-by-Step Setup

### 1. Run the Setup Script

```bash
./setup.sh
```

This will:
- Create a Python virtual environment
- Install all dependencies
- Start PostgreSQL with pgvector
- Create the database schema
- Check for required Ollama models

### 2. Pull Ollama Models (if needed)

If the setup script indicates missing models:

```bash
# Pull embedding model
ollama pull granite-embedding:30m

# Pull LLM model
ollama pull granite4:latest
```

### 3. Start the Application

```bash
./run.sh
```

Or manually:

```bash
source venv/bin/activate
streamlit run app.py
```

The app will open at `http://localhost:8501`

## First Time Usage

### Load Resume Data

1. Go to the **"📤 Load Data"** tab
2. Click **"🔄 Load All Resumes"**
3. Wait for processing to complete (this may take a few minutes)

### Start Chatting

1. Go to the **"💬 Chat"** tab
2. Ask questions like:
   - "What programming languages does John Smith know?"
   - "Which candidate has the most experience?"
   - "Tell me about Sarah Johnson's education"

### View Candidates

1. Go to the **"📋 Candidates"** tab
2. See all candidates and their resume loading status

## Troubleshooting

### PostgreSQL Not Starting

```bash
# Check container status
podman ps -a

# View logs
podman logs candidates_db

# Restart
podman-compose restart
```

### Ollama Connection Error

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Start Ollama (if needed)
ollama serve
```

### Module Import Errors

```bash
# Reinstall dependencies
source venv/bin/activate
pip install -r requirements.txt --force-reinstall
```

### Resume Processing Fails

- Ensure resume files exist in `resumes/` folder
- Check file permissions
- Verify file formats (PDF, DOCX supported)

## Stopping the Application

1. Press `Ctrl+C` in the terminal running Streamlit
2. Stop PostgreSQL:

```bash
podman-compose down
```

## Next Steps

- Add your own resume files to `resumes/` folder
- Update candidate records in the database
- Customize chunking parameters in `.env`
- Experiment with different Ollama models

## Need Help?

Check the full [README.md](README.md) for detailed documentation.