"""
Models Router - Integration with various LLM providers.
Handles API calls for OpenAI, Anthropic (Claude), Alibaba Cloud (Qwen), and local models.
"""

from typing import Optional, Dict, Any
import requests

class ModelRouter:
    """Central router for calling different LLM providers."""
    
    def __init__(self, config: Optional[Dict[str, str]] = None):
        self.config = config or {}
        self.openai_api_key = self.config.get('OPENAI_API_KEY', '')
        self.claude_api_key = self.config.get('ANTHROPIC_API_KEY', '')
        self.qwen_api_key = self.config.get('DASHSCOPE_API_KEY', '')
        
    def call_openai(self, messages: list, temperature: float = 0.7) -> Dict[str, Any]:
        """Call OpenAI GPT models."""
        if not self.openai_api_key:
            raise RuntimeError("OpenAI API key not configured")
            
        url = "https://api.openai.com/v1/chat/completions"
        
        payload = {
            "model": "gpt-4o",
            "messages": messages,
            "temperature": temperature
        }
        
        try:
            response = requests.post(url, json=payload, headers={
                "Authorization": f"Bearer {self.openai_api_key}",
                "Content-Type": "application/json"
            }, timeout=60)
            
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            raise RuntimeError(f"OpenAI call failed: {str(e)}")
    
    def call_claude(self, messages: list, temperature: float = 0.7) -> Dict[str, Any]:
        """Call Anthropic Claude models."""
        if not self.claude_api_key:
            raise RuntimeError("Anthropic API key not configured")
            
        url = "https://api.anthropic.com/v1/messages"
        
        payload = {
            "model": "claude-3-5-sonnet-20240620",
            "messages": messages,
            "temperature": temperature
        }
        
        try:
            response = requests.post(url, json=payload, headers={
                "x-api-key": self.claude_api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }, timeout=60)
            
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            raise RuntimeError(f"Claude call failed: {str(e)}")
    
    def call_qwen(self, prompt: str, temperature: float = 0.7) -> Dict[str, Any]:
        """Call Alibaba Cloud Qwen models."""
        if not self.qwen_api_key:
            raise RuntimeError("Qwen API key not configured")
            
        url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
        
        payload = {
            "model": "qwen-max",
            "input": {"prompt": prompt},
            "parameters": {"temperature": temperature}
        }
        
        try:
            response = requests.post(url, json=payload, headers={
                "Authorization": f"Bearer {self.qwen_api_key}",
                "Content-Type": "application/json"
            }, timeout=60)
            
            response.raise_for_status()
            data = response.json()
            return {"choices": [{"message": {"content": data.get("output", {}).get("text", "")}}]}
            
        except Exception as e:
            raise RuntimeError(f"Qwen call failed: {str(e)}")
    
    def call_local_ollama(self, prompt: str, model: str = "llama3", temperature: float = 0.7) -> Dict[str, Any]:
        """Call local Ollama instance."""
        host = self.config.get('LOCAL_LLM_HOST', 'http://localhost:11434')
        
        try:
            response = requests.post(f"{host}/api/generate", json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            }, timeout=60)
            
            response.raise_for_status()
            return response.json()
            
        except Exception as e:
            raise RuntimeError(f"Local Ollama call failed: {str(e)}")
