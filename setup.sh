#!/bin/bash

echo "🚀 Starting HybridRAG Chatbot Setup..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  Creating .env file from template..."
    cp .env.example .env
    echo "📝 Please edit .env and add your TAVILY_API_KEY"
    echo "🔗 Get free API key at: https://app.tavily.com"
    exit 1
fi

# Start Ollama
echo "🐳 Starting Ollama with Docker..."
docker-compose up -d

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama to start..."
sleep 10

# Pull llama3 model
echo "📥 Pulling llama3 model..."
docker exec ollama ollama pull llama3

echo "✅ Setup complete!"
echo ""
echo "🎯 Next steps:"
echo "1. Backend: cd backend && pip install -r requirements.txt && uvicorn app.main:app --reload"
echo "2. Frontend: cd frontend && npm install && npm run dev"
echo "3. Open: http://localhost:3000"