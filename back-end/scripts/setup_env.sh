#!/bin/bash

# Setup script for Market Analyst

echo "Setting up Market Analyst environment..."

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "uv not found. Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

# Install dependencies
echo "Installing dependencies with uv..."
uv sync

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env and add your API keys"
fi

# Check MongoDB
echo "Checking MongoDB..."
if ! command -v mongod &> /dev/null; then
    echo "WARNING: MongoDB not found. Please install MongoDB:"
    echo "  - macOS: brew install mongodb-community"
    echo "  - Linux: apt-get install mongodb"
fi

# Check Ollama
echo "Checking Ollama..."
if ! command -v ollama &> /dev/null; then
    echo "WARNING: Ollama not found. Please install Ollama:"
    echo "  Visit: https://ollama.ai"
else
    echo "Ollama found. Pulling model..."
    ollama pull llama3.1:8b
fi

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env and add your API keys"
echo "  2. Start MongoDB: mongod --config /usr/local/etc/mongod.conf"
echo "  3. Start Ollama: ollama serve"
echo "  4. Run the application: uv run uvicorn app.main:app --reload"
echo ""

