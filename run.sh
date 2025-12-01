#!/bin/bash

# Function to kill background processes on exit
cleanup() {
    echo "Stopping servers..."
    kill $(jobs -p) 2>/dev/null
}

trap cleanup EXIT

echo "Starting Travel Itinerary Cost Analyzer..."

# Check if .venv exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r backend/requirements.txt
    pip install -U langchain-openai langchain-core langchain-community langgraph sse-starlette firecrawl-py
else
    source .venv/bin/activate
fi

# Start Backend (which now serves the frontend too)
echo "Starting Application (Backend + Frontend)..."
python -m backend.main

# Wait for backend to finish
wait
