#!/bin/bash

# Setup script for Candidate RAG System

echo "🚀 Setting up Candidate RAG System..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.9 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Check if Podman is installed
if ! command -v podman &> /dev/null; then
    echo "⚠️  Podman not found. Checking for Docker..."
    if ! command -v docker &> /dev/null; then
        echo "❌ Neither Podman nor Docker is installed. Please install one of them."
        exit 1
    else
        echo "✅ Docker found: $(docker --version)"
        CONTAINER_CMD="docker"
    fi
else
    echo "✅ Podman found: $(podman --version)"
    CONTAINER_CMD="podman"
fi

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "❌ Ollama is not installed. Please install Ollama from https://ollama.ai"
    exit 1
fi

echo "✅ Ollama found: $(ollama --version)"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ .env file created. You can edit it if needed."
else
    echo "✅ .env file already exists."
fi

# Start PostgreSQL container
echo "🐘 Starting PostgreSQL container..."
if [ "$CONTAINER_CMD" = "podman" ]; then
    podman-compose up -d
else
    docker-compose up -d
fi

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 10

# Check if PostgreSQL is running
if [ "$CONTAINER_CMD" = "podman" ]; then
    if podman ps | grep -q candidates_db; then
        echo "✅ PostgreSQL is running"
    else
        echo "❌ PostgreSQL failed to start"
        exit 1
    fi
else
    if docker ps | grep -q candidates_db; then
        echo "✅ PostgreSQL is running"
    else
        echo "❌ PostgreSQL failed to start"
        exit 1
    fi
fi

# Check Ollama models
echo "🤖 Checking Ollama models..."

if ollama list | grep -q "granite-embedding:30m"; then
    echo "✅ granite-embedding:30m model found"
else
    echo "⚠️  granite-embedding:30m model not found"
    echo "   Run: ollama pull granite-embedding:30m"
fi

if ollama list | grep -q "granite4:latest"; then
    echo "✅ granite4:latest model found"
else
    echo "⚠️  granite4:latest model not found"
    echo "   Run: ollama pull granite4:latest"
fi

echo ""
echo "✨ Setup complete!"
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run the app: streamlit run app.py"
echo ""
echo "To stop PostgreSQL:"
if [ "$CONTAINER_CMD" = "podman" ]; then
    echo "  podman-compose down"
else
    echo "  docker-compose down"
fi
echo ""

# Made with Bob
