# HybridRAG Chatbot

A production-ready full-stack chatbot that intelligently combines document search with web search using a hybrid RAG approach.

## 🚀 Features

- **Hybrid RAG**: Searches documents first, falls back to web search automatically
- **Streaming Responses**: Real-time response streaming with Server-Sent Events
- **Multi-format Support**: PDF, TXT, DOCX document upload
- **Smart Fallback**: LLM judges document relevance before web search
- **Source Attribution**: Shows whether response came from documents or web
- **Dark Mode**: Toggle between light and dark themes
- **Conversation Memory**: Maintains context for up to 10 message exchanges
- **Responsive Design**: Works on desktop and mobile

## 🏗️ Architecture

**Backend**: FastAPI + LangChain + Ollama (llama3) + FAISS + Tavily Search API
**Frontend**: React + Vite + Tailwind CSS + Axios
**Database**: SQLite for chat history (easily upgradeable to PostgreSQL)

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- Docker & Docker Compose
- Tavily API Key (free at https://app.tavily.com)

## 🛠️ Quick Setup

### 1. Clone and Setup Environment

```bash
git clone <your-repo>
cd RagChat

# Create environment file
cp .env.example .env
# Edit .env and add your TAVILY_API_KEY
```

### 2. Start Ollama Service

```bash
# Start Ollama with Docker
docker-compose up -d

# Pull the llama3 model (wait for Ollama to be ready)
docker exec ollama ollama pull llama3
```

### 3. Setup Backend

```bash
cd backend
pip install -r requirements.txt

# Start FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Setup Frontend

```bash
cd frontend
npm install
npm run dev
```

### 5. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 🔧 Configuration

### Environment Variables

```env
# Required: Get free API key from https://app.tavily.com
TAVILY_API_KEY=your_tavily_api_key_here

# Optional: Ollama model (default: llama3)
OLLAMA_MODEL=llama3
```

### Supported File Types

- PDF (.pdf)
- Text files (.txt)
- Word documents (.docx)

## 🎯 How It Works

1. **Document Upload**: Files are chunked and embedded using HuggingFace embeddings, stored in FAISS
2. **Query Processing**: User questions first search the document store
3. **Relevance Judgment**: LLM evaluates if retrieved documents can answer the question
4. **Fallback Logic**: If documents are insufficient, automatically searches the web via Tavily
5. **Response Generation**: Streams responses with proper source attribution

## 📡 API Endpoints

- `POST /upload` - Upload and index documents
- `POST /chat` - Chat with streaming responses
- `POST /clear` - Clear conversation history
- `GET /health` - Health check

## 🚀 Deployment

### Backend (Render)

1. Connect your GitHub repo to Render
2. Set environment variables in Render dashboard
3. Deploy as Web Service

### Frontend (Vercel)

1. Connect repo to Vercel
2. Set build command: `npm run build`
3. Set output directory: `dist`
4. Update API_BASE URL to your deployed backend

## 🔍 Troubleshooting

### Ollama Issues
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
docker-compose restart ollama

# Pull model manually
docker exec ollama ollama pull llama3
```

### FAISS Index Issues
```bash
# Clear FAISS index if corrupted
rm -rf backend/faiss_index*
```

### Frontend Connection Issues
- Ensure backend is running on port 8000
- Check CORS settings in main.py
- Verify API_BASE URL in Chatbot.jsx

## 📊 Performance Tips

- Use GPU-enabled Ollama for faster responses
- Adjust chunk size in vectorstore.py for your documents
- Tune similarity search threshold for better relevance
- Consider PostgreSQL for production chat history

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Support

- Check the troubleshooting section
- Review API documentation at /docs
- Open GitHub issues for bugs
- Tavily API docs: https://docs.tavily.com

---

**Get your free Tavily API key**: https://app.tavily.com (includes $5 free credits)