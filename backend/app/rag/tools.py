import os
import httpx
from typing import List, Dict, Any
from tavily import TavilyClient

class TavilySearch:
    def __init__(self):
        self.client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    
    def search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Search web using Tavily API"""
        try:
            response = self.client.search(
                query=query,
                search_depth="basic",
                max_results=k
            )
            return response.get("results", [])
        except Exception as e:
            print(f"Tavily search error: {e}")
            return []

class LLMJudge:
    def __init__(self, model_name: str = "llama3"):
        self.model_name = model_name
        self.base_url = "http://localhost:11434"
    
    async def judge_relevance(self, query: str, context: str) -> bool:
        """Judge if context is sufficient to answer query"""
        prompt = f"""Given the following context and question, determine if the context contains sufficient information to answer the question.

Context: {context}

Question: {query}

Answer with only YES or NO. If the context contains relevant information that can help answer the question, respond YES. If the context is insufficient or irrelevant, respond NO.

Answer:"""
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model_name,
                        "prompt": prompt,
                        "stream": False,
                        "options": {"temperature": 0.1}
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    answer = result.get("response", "").strip().upper()
                    return "YES" in answer
                return False
        except Exception as e:
            print(f"LLM judge error: {e}")
            return False