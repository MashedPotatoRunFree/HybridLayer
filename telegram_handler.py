#!/usr/bin/env python3
"""
Telegram Webhook Integration Handler.
Receives messages via Telegram webhook, parses prompts, and routes to appropriate model.
"""

import json
import logging
from flask import Flask, request, jsonify
from routers import ModelRouter

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelegramHandler:
    """Handle incoming Telegram webhooks and route requests."""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.router = ModelRouter()
        self.webhook_url = f"https://your-domain.com/webhook"  # Replace with actual
    
    def validate_webhook(self, update) -> bool:
        """Validate Telegram webhook signature if needed."""
        # In production, validate webhook signature using verify_signature method from python-telegram-bot
        return True
    
    def parse_message(self, update) -> str:
        """Extract message text from Telegram update."""
        try:
            chat_type = update.get('message', {}).get('chat', {}).get('type', '')
            
            # Only process messages, not forwarded/channel posts if needed
            if chat_type != 'private' and chat_type != 'supergroup':
                logger.warning(f"Skipping non-DM message from {chat_type}")
                return None
                
            text = update.get('message', {}).get('text', '')
            if text:
                return text.strip()
                
        except Exception as e:
            logger.error(f"Error parsing Telegram message: {e}")
            
        return None
    
    def handle_message(self, prompt: str) -> str:
        """
        Main routing logic.
        Analyze prompt complexity and call appropriate model.
        Returns response text + metadata.
        """
        if not prompt:
            return "No message received."
        
        try:
            # Simple heuristic for demonstration - in production use complex scoring
            prompt_lower = prompt.lower()
            
            # Determine best model based on content
            complexity_score = 0
            
            # Check for complex technical terms
            tech_keywords = ["code", "function", "class", "debug", "optimize", "architecture", "deploy"]
            if any(kw in prompt_lower for kw in tech_keywords):
                complexity_score += 50
            
            # Long prompts suggest need for sophisticated reasoning
            if len(prompt) > 200:
                complexity_score += 30
            
            # Code snippets or technical questions = paid model
            if complexity_score >= 50:
                self._call_paid_model(prompt)
            else:
                self._call_local_model(prompt)
                
        except Exception as e:
            logger.error(f"Routing error: {e}")
            return f"Error processing request: {str(e)}"
    
    def _call_paid_model(self, prompt: str) -> str:
        """Try paid models in priority order."""
        models_to_try = [
            ("GPT-4o", self.router.call_openai),
            ("Claude 3.5", self.router.call_claude),
            ("Qwen-Max", self.router.call_qwen)
        ]
        
        for model_name, call_fn in models_to_try:
            if not getattr(self.router, f"{model_name.split()[0].lower()}") and not hasattr(self.router, 'call_openai'):
                continue
                
            try:
                # Simplified - would need proper request structure
                result = self._execute_call(model_name, prompt)
                return f"Response from {model_name}:\n{result.get('choices', [{}])[0].get('message', {}).get('content', '')}"
                
            except Exception as e:
                logger.warning(f"{model_name} failed, trying next...")
        
        return "All models unavailable."
    
    def _call_local_model(self, prompt: str) -> str:
        """Call local LLM (Ollama)."""
        try:
            result = self.router.call_local_ollama(prompt, model="llama3")
            return f"Response from local Ollama:\n{result.get('response', '')}"
        except Exception as e:
            logger.error(f"Local model failed: {e}")
            return "Falling back to paid API..."
    
    def _execute_call(self, model_name: str, prompt: str) -> dict:
        """Execute actual API call with proper request structure."""
        # This is a simplified example - would need proper conversation history management
        messages = [
            {"role": "system", "content": "You are a helpful AI assistant."},
            {"role": "user", "content": prompt}
        ]
        
        return self.router.call_openai(messages)

# Global handler instance (initialized by Flask)
telegram_handler = None

if __name__ == "__main__":
    # Test runner
    print("Telegram Handler module loaded.")