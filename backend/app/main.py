import os
import io
from datetime import datetime
from typing import List
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
import PyPDF2
from docx import Document as DocxDocument
import json

from .models import ChatRequest, ChatResponse, UploadResponse, ClearRequest, HealthResponse
from .rag.hybrid_rag import HybridRAG

# Load environment variables
load_dotenv()

app = FastAPI(title="HybridRAG Chatbot API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize RAG system
rag_system = HybridRAG()

def extract_text_from_file(file: UploadFile) -> str:
    """Extract text from uploaded file"""
    content = file.file.read()
    
    if file.filename.endswith('.pdf'):
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text() + "\n"
        return text
    
    elif file.filename.endswith('.docx'):
        doc = DocxDocument(io.BytesIO(content))
        text = ""
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"
        return text
    
    elif file.filename.endswith('.txt'):
        return content.decode('utf-8')
    
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type")

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(status="healthy", timestamp=datetime.now())

@app.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload and index document"""
    try:
        text = extract_text_from_file(file)
        metadata = {"source": file.filename, "type": "document"}
        chunks_count = rag_system.add_documents([text], [metadata])
        
        return UploadResponse(
            message="Document uploaded and indexed successfully",
            filename=file.filename,
            chunks_count=chunks_count
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """Chat endpoint with streaming response"""
    async def generate():
        try:
            response_text = ""
            async for chunk in rag_system.chat(request.query, request.chat_id):
                response_text += chunk
                # Send SSE format
                yield f"data: {json.dumps({'chunk': chunk, 'done': False})}\n\n"
            
            # Get source information
            source_info = rag_system.get_last_source(request.chat_id)
            
            # Send final message with source info
            final_data = {
                'chunk': '',
                'done': True,
                'response': response_text,
                'source': source_info['source'],
                'urls': source_info['urls'],
                'chat_id': request.chat_id
            }
            yield f"data: {json.dumps(final_data)}\n\n"
            
        except Exception as e:
            error_data = {
                'chunk': '',
                'done': True,
                'error': str(e)
            }
            yield f"data: {json.dumps(error_data)}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream"
        }
    )

@app.post("/clear")
async def clear_conversation(request: ClearRequest):
    """Clear conversation history"""
    try:
        rag_system.clear_conversation(request.chat_id)
        return {"message": "Conversation cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)