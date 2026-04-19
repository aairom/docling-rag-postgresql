#!/bin/bash

# Quick start script for Candidate RAG System

echo "🚀 Starting Candidate RAG System..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Please run ./setup.sh first."
    exit 1
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if PostgreSQL is running
if command -v podman &> /dev/null; then
    if ! podman ps | grep -q candidates_db; then
        echo "🐘 Starting PostgreSQL..."
        podman-compose up -d
        sleep 5
    fi
elif command -v docker &> /dev/null; then
    if ! docker ps | grep -q candidates_db; then
        echo "🐘 Starting PostgreSQL..."
        docker-compose up -d
        sleep 5
    fi
fi

# Start Streamlit app
echo "🌐 Starting Streamlit application..."
streamlit run app.py

# Made with Bob
