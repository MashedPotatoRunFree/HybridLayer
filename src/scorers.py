from typing import List, Dict, Protocol
import enum
import json
import requests

class ScoringStrategy(Protocol):
    def score(self, prompt: str) -> Dict[str, float]:
        ...

class HeuristicScorer:
    """
    A rule-based scoring engine that analyzes prompt features.
    """
    def score(self, prompt: str) -> Dict[str, float]:
        prompt_lower = prompt.lower()
        scores = {
            "base_length": 0.0,
            "coding": 0.0,
            "architecture": 0.0,
            "creative": 0.0,
            "data": 0.0
        }

        # 1. Base Length Component
        scores["base_length"] = min(len(prompt) * 0.15, 30.0)

        # 2. Coding Logic Score
        coding_keywords = ["code", "function", "class", "refactor", "debug", "implement", "python", "javascript", "sql", "api", "variable", "loop", "dependency", "async", "type"]
        for word in coding_keywords:
            if word in prompt_lower:
                scores["coding"] += 12.0

        # 3. Architecture and Reasoning Score
        reasoning_keywords = ["architecture", "system", "explain", "why", "compare", "analyze", "strategy", "distributed", "microservice", "scalability", "pattern", "overhead"]
        for word in reasoning_keywords:
            if word in prompt_lower:
                scores["architecture"] += 18.0

        # 4. Creative/Stylistic Score
        creative_keywords = ["write a story", "poem", "persona", "style", "tone", "narrative", "character", "fiction", "creative"]
        for word in creative_keywords:
            if word in prompt_lower:
                scores["creative"] += 20.0

        # 5. Data/Extraction Score
        data_keywords = ["extract", "json", "csv", "table", "summary", "format", "list", "parse", "convert"]
        for word in data_keywords:
            if word in prompt_lower:
                scores["data"] += 10.0

        return scores

class ModelScorer:
    """
    An LLM-based scoring engine that uses a local model to 
    classify the complexity of a prompt.
    """
    def __init__(self, model_name: str = "llama3", host: str = "http://localhost:11434"):
        self.model_name = model_name
        self.host = host

    def score(self, prompt: str) -> Dict[str, float]:
        """
        Calls a local Ollama instance to classify the prompt complexity.
        """
        print(f"DEBUG: ModelScorer({self.model_name}) calling {self.host}...")
        
        payload = {
            "model": self.model_name,
            "prompt": f"Analyze the following prompt and return a JSON object with scores (0-100) for: base_length, coding, architecture, creative, data. Only return the JSON. Prompt: {prompt}",
            "stream": False,
            "format": "json"
        }

        try:
            response = requests.post(f"{self.host}/api/generate", json=payload, timeout=10)
            response.raise_for_status()
            data = json.loads(response.text)
            result = json.loads(data["response"])
            return result
        except Exception as e:
            print(f"ERROR: ModelScorer failed to call local LLM: {e}")
            # Fallback to heuristic scoring on failure
            return HeuristicScorer().score(prompt)
