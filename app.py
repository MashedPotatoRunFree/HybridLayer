#!/usr/bin/env python3
"""
Hybrid Layer - AI Routing Web Application
Routes requests between paid and local models based on complexity scoring.
Integrates with Telegram webhook for chatbot functionality.
"""

from flask import Flask, request, jsonify, render_template
import json
import os
from src.models import ModelRegistry, ModelConfig, ModelType
from src.router import Router
from src.telemetry import Telemetry
from datetime import datetime

app = Flask(__name__, template_folder="templates")

# Initialize components
registry = ModelRegistry()
registry.add_model(ModelConfig("gpt-4o", ModelType.PAID, "https://api.openai.com/v1/chat/completions", 5.0))
registry.add_model(ModelConfig("claude-3.5", ModelType.PAID, "https://api.anthropic.com/v1/messages", 8.0))
registry.add_model(ModelConfig("qwen-max", ModelType.PAID, "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation", 2.5))
registry.add_model(ModelConfig("llama-3-70b", ModelType.LOCAL, "http://localhost:11434/api/generate", 0.0))

# Load config from environment or defaults
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
CLAUDE_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
QWEN_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# Initialize telemetry
telemetry = Telemetry("logs/telemetry.jsonl")

@app.route("/")
def index():
    """Main web UI"""
    return render_template('index.html')

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration (API keys displayed masked)"""
    return jsonify({
        "openai_enabled": bool(OPENAI_API_KEY),
        "claude_enabled": bool(CLAUDE_API_KEY),
        "qwen_enabled": bool(QWEN_API_KEY),
        "local_llm_host": os.getenv("LOCAL_LLM_HOST", "http://localhost:11434")
    })

@app.route('/api/config', methods=['POST'])
def set_config():
    """Update configuration with API keys"""
    data = request.json or {}
    
    # Only update if user provides a value
    if 'openai_api_key' in data:
        OPENAI_API_KEY = data['openai_api_key']
    if 'claude_api_key' in data:
        CLAUDE_API_KEY = data['claude_api_key']
    if 'qwen_api_key' in data:
        QWEN_API_KEY = data['qwen_api_key']
    if 'local_llm_host' in data:
        os.environ['LOCAL_LLM_HOST'] = data['local_llm_host']

    return jsonify({"status": "configured"})

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Main routing endpoint.
    Accepts JSON with 'message' field, optionally 'from_telegram' flag.
    Routes to appropriate model based on complexity scoring.
    """
    data = request.json or {}
    prompt = data.get('message', '')
    
    if not prompt:
        return jsonify({"error": "No message provided"}), 400
    
    try:
        # Initialize router if needed
        if not hasattr(app, 'router'):
            app.router = Router(registry)
        
        # Analyze complexity and route
        result = app.router.route(prompt)
        
        # In production, this would actually call the model
        # For now, we return routing decision + mock response
        
        telemetry.log_request(
            prompt=prompt,
            model_config=registry.get_all_models().get('gpt-4o' if 'paid' in result else 'llama-3-70b', ModelConfig("local", ModelType.LOCAL, "", 0.0)),
            latency=0,
            status="routed"
        )
        
        return jsonify({
            "routing": result.split(":")[0],
            "message": f"Processing with {result.split(':')[1].strip()}...",
            "original_prompt": prompt[:50] + "..." if len(prompt) > 50 else prompt
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/telemetry', methods=['GET'])
def get_telemetry():
    """Get recent telemetry data"""
    log_file = app.config.get('TELEMETRY_LOG_FILE', 'logs/telemetry.jsonl')
    try:
        with open(log_file, 'r') as f:
            lines = f.readlines()[-10:]  # Last 10 entries
        return jsonify([json.loads(line) for line in lines if line.strip()])
    except FileNotFoundError:
        return jsonify([])

if __name__ == '__main__':
    app.config['TELEMETRY_LOG_FILE'] = 'logs/telemetry.jsonl'
    app.run(host='0.0.0.0', port=5000, debug=True)
