import os
import httpx
from typing import List, Dict, Any, AsyncGenerator, Tuple
from .vectorstore import VectorStore
from .tools import TavilySearch, LLMJudge

class HybridRAG:
    def __init__(self):
        self.vector_store = VectorStore()
        self.tavily_search = TavilySearch()
        self.llm_judge = LLMJudge()
        self.model_name = os.getenv("OLLAMA_MODEL", "llama3")
        self.base_url = "http://localhost:11434"
        self.conversations = {}  # In-memory conversation storage
    
    def add_documents(self, texts: List[str], metadatas: List[dict] = None) -> int:
        """Add documents to vector store"""
        return self.vector_store.add_documents(texts, metadatas)
    
    async def chat(self, query: str, chat_id: str) -> AsyncGenerator[str, None]:
        """Main hybrid RAG chat function with streaming"""
        # Get conversation history
        conversation = self.conversations.get(chat_id, [])
        
        # Try document retrieval first
        doc_results = self.vector_store.similarity_search(query, k=3)
        
        context = ""
        source = "From Web"
        urls = []
        
        if doc_results:
            # Check if documents are relevant
            doc_context = "\n".join([doc.page_content for doc, _ in doc_results])
            is_relevant = await self.llm_judge.judge_relevance(query, doc_context)
            
            if is_relevant:
                context = doc_context
                source = "From Documents"
            else:
                # Fallback to web search
                web_results = self.tavily_search.search(query, k=5)
                if web_results:
                    context = "\n".join([f"{r['title']}: {r['content']}" for r in web_results])
                    urls = [r['url'] for r in web_results]
        else:
            # No documents found, use web search
            web_results = self.tavily_search.search(query, k=5)
            if web_results:
                context = "\n".join([f"{r['title']}: {r['content']}" for r in web_results])
                urls = [r['url'] for r in web_results]
        
        # Build conversation context
        conv_context = ""
        if conversation:
            conv_context = "\n".join([f"Human: {h}\nAssistant: {a}" for h, a in conversation[-5:]])  # Last 5 exchanges
        
        # Generate response
        prompt = self._build_prompt(query, context, conv_context)
        
        response_text = ""
        async for chunk in self._stream_response(prompt):
            response_text += chunk
            yield chunk
        
        # Update conversation (keep last 10 messages)
        conversation.append((query, response_text))
        if len(conversation) > 10:
            conversation = conversation[-10:]
        self.conversations[chat_id] = conversation
        
        # Store source info for frontend
        self.conversations[f"{chat_id}_last_source"] = {"source": source, "urls": urls}
    
    def get_last_source(self, chat_id: str) -> Dict[str, Any]:
        """Get source info for last response"""
        return self.conversations.get(f"{chat_id}_last_source", {"source": "Unknown", "urls": []})
    
    def clear_conversation(self, chat_id: str):
        """Clear conversation history"""
        if chat_id in self.conversations:
            del self.conversations[chat_id]
        if f"{chat_id}_last_source" in self.conversations:
            del self.conversations[f"{chat_id}_last_source"]
    
    def _build_prompt(self, query: str, context: str, conversation: str) -> str:
        """Build prompt for LLM"""
        prompt = f"""You are a helpful AI assistant. Use the provided context to answer the user's question accurately and concisely.

Context:
{context}

"""
        if conversation:
            prompt += f"Previous conversation:\n{conversation}\n\n"
        
        prompt += f"Human: {query}\nAssistant:"
        return prompt
    
    async def _stream_response(self, prompt: str) -> AsyncGenerator[str, None]:
        """Stream response from Ollama"""
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model_name,
                        "prompt": prompt,
                        "stream": True,
                        "options": {"temperature": 0.7}
                    }
                ) as response:
                    if response.status_code == 200:
                        async for line in response.aiter_lines():
                            if line:
                                try:
                                    import json
                                    data = json.loads(line)
                                    if "response" in data:
                                        yield data["response"]
                                except json.JSONDecodeError:
                                    continue
        except Exception as e:
            yield f"Error generating response: {str(e)}"