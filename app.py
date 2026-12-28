#!/usr/bin/env python3
"""
Hybrid Layer - Main Web Application with Telegram Integration.

Routes AI requests between paid and local models based on complexity scoring.
Supports Telegram webhook for chatbot functionality.
"""

from flask import Flask, request, jsonify, render_template, current_app
import os
from routers import ModelRouter
from telegram_handler import TelegramHandler
from datetime import datetime

app = Flask(__name__, template_folder="templates")

# Load configuration from environment or defaults
config = {
    "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", ""),
    "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
    "DASHSCOPE_API_KEY": os.getenv("DASHSCOPE_API_KEY", ""),
    "LOCAL_LLM_HOST": os.getenv("LOCAL_LLM_HOST", "http://localhost:11434"),
    "TELEGRAM_BOT_TOKEN": os.getenv("TELEGRAM_BOT_TOKEN", ""),
    "TELEGRAM_WEBHOOK_URL": os.getenv("TELEGRAM_WEBHOOK_URL", ""),
}

# Initialize components
model_router = ModelRouter(config)

@app.route('/')
def index():
    """Main web UI."""
    return render_template('index.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration (keys masked)."""
    return jsonify({
        "openai_enabled": bool(config['OPENAI_API_KEY']),
        "claude_enabled": bool(config['ANTHROPIC_API_KEY']),
        "qwen_enabled": bool(config['DASHSCOPE_API_KEY']),
        "local_llm_host": config['LOCAL_LLM_HOST']
    })

@app.route('/api/config', methods=['POST'])
def set_config():
    """Update configuration with API keys."""
    data = request.json or {}
    
    if 'openai_api_key' in data:
        config['OPENAI_API_KEY'] = data['openai_api_key']
    if 'claude_api_key' in data:
        config['ANTHROPIC_API_KEY'] = data['claude_api_key']
    if 'qwen_api_key' in data:
        config['DASHSCOPE_API_KEY'] = data['qwen_api_key']
    if 'local_llm_host' in data:
        config['LOCAL_LLM_HOST'] = data['local_llm_host']

    model_router = ModelRouter(config)  # Rebuild router with new config
    return jsonify({"status": "configured", "models": list(model_router.available_models.keys())})

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main routing endpoint.
    Accepts JSON with 'message' field, routes to appropriate model.
    """
    data = request.json or {}
    prompt = data.get('message', '')
    
    if not prompt:
        return jsonify({"error": "No message provided"}), 400
    
    try:
        # Determine routing decision
        complexity_score = analyze_complexity(prompt)
        
        # Route based on score and available models
        if (complexity_score >= 60 and 
            config['OPENAI_API_KEY'] and 
            model_router.call_openai):
            
            # Call OpenAI (paid)
            result = model_router.call_openai([
                {"role": "user", "content": prompt}
            ])
            response_text = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            
        elif config['LOCAL_LLM_HOST']:
            # Call local model (free)
            result = model_router.call_local_ollama(prompt, model="llama3")
            response_text = result.get('response', 'Local model response...')
            
        else:
            # Fallback error
            return jsonify({"error": "No available models configured"}), 503
        
        return jsonify({
            "routing": "PAID_MODEL" if complexity_score >= 60 else "LOCAL_MODEL",
            "complexity_score": complexity_score,
            "response": response_text[:100] + "..." if len(response_text) > 100 else response_text
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Telegram webhook endpoint (for receiving messages from Telegram)
@app.route('/webhook', methods=['POST'])
def telegram_webhook():
    """Receive and process Telegram webhooks."""
    try:
        data = request.get_json() or {}
        
        # Validate signature if needed (in production)
        # ...
        
        prompt = data.get('text', '')
        if prompt:
            return handle_telegram_message(prompt)
            
        return jsonify({"status": "ok"}), 200
    
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({"error": str(e)}), 500

# Helper function to process Telegram messages
def handle_telegram_message(prompt):
    """Process incoming Telegram message and route."""
    try:
        # Determine routing and call appropriate model
        result = chat()
        
        # Send response back via webhook or store for later
        
        return jsonify({
            "status": "processed",
            **result
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
