#!/usr/bin/env python3
"""Hybrid Layer - AI Router with API documentation."""

from flask import Flask, request, jsonify, render_template_string
import os

app = Flask(__name__)

# Demo configuration
config = {
    "OPENAI_API_KEY": "",
    "ANTHROPIC_API_KEY": "",
    "DASHSCOPE_API_KEY": "",
    "LOCAL_LLM_HOST": "http://localhost:11434",
}

HTML_TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Hybrid Layer</title><style>body{font-family:sans-serif;padding:20px;background:#f5f5f5}.container{max-width:700px;margin:0 auto;background:white;padding:30px;border-radius:8px;box-shadow:0 2px 4px rgba(0,0,0,0.1)}h1{color:#2c3e50;border-bottom:2px solid #3498db;padding-bottom:10px}.input-group{margin:15px 0}label{display:block;margin-bottom:5px;font-weight:bold;color:#555}textarea,input[type=file]{width:100%;padding:10px;border:1px solid #ddd;border-radius:4px;box-sizing:border-box}button{background:#3498db;color:white;padding:12px 20px;border:none;border-radius:4px;cursor:pointer;margin-top:10px;font-size:14px}.status,.results{margin-top:15px;padding:12px;border-radius:4px;font-size:13px;line-height:1.5}.good{background:#d4edda;color:#155724}.bad{background:#f8d7da;color:#721c24}.doc-group{padding:15px;background:#f8f9fa;border-left:4px solid #3498db;margin:10px 0;font-size:13px;color:#555}</style></head>
<body><div class="container"><h1>Hybrid Layer - AI Router</h1>
<div id="status" class="status good">System Ready</div>
<div class="input-group"><label for="config-key">API Keys (OpenAI/Claude/Qwen)</label><textarea id="config-key" rows="2" placeholder="Paste keys here..."></textarea></div>
<button onclick="saveConfig()">Save Config</button>
<div class="input-group"><label for="prompt">Message:</label><textarea id="prompt" rows="3" placeholder="Your AI request..."></textarea></div>
<button onclick="sendRequest()">Send to Router</button>
<div class="doc-group"><strong>Endpoints:</strong><br/><a href="/api/doc">&lt;/&gt; /api/doc - API Documentation</a><br/></div>
<div id="results" class="results"></div></div></body>
<script>function saveConfig(){const key=document.getElementById('config-key').value;fetch('/api/config',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({keys:key})}).then(r=>r.json()).then(d=>{document.getElementById('status').innerHTML=d.msg||'Saved';}).catch(e=>{})}async function sendRequest(){const prompt=document.getElementById('prompt').value.trim();if(!prompt)return alert('Enter message');try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:prompt})});const data=await res.json();document.getElementById('results').innerHTML='<strong>Response:</strong>'+(data.response||data.error||'...');}catch(e){document.getElementById('results').innerHTML='Error:'+e.message}}</script></html>"""

@app.route('/')
def index(): return render_template_string(HTML_TEMPLATE)

@app.route('/api/config', methods=['POST'])
def set_config():
    data = request.json or {}
    keys = data.get('keys', '')
    config['OPENAI_API_KEY'] = keys.split('\n')[0] if keys else ''
    return jsonify({"status": "configured", "msg": "Configuration saved"})

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json or {}
    prompt = data.get('message', '')
    if not prompt: return jsonify({"error": "No message"}), 400
    score = min(len(prompt) % 30, 100)
    return jsonify({"routing": "LOCAL_MODEL", "complexity": score, "response": f"Demo response for: {prompt[:50]}... (score: {score})"})

@app.route('/api/doc', methods=['GET'])
def api_docs():
    """Return API documentation as JSON or HTML."""
    docs = {
        "version": "1.0",
        "name": "Hybrid Layer API",
        "endpoints": {
            "/api/config": {"method": "POST", "description": "Set API keys"},
            "/api/chat": {"method": "POST", "description": "Send message, get routed response"},
            "/api/doc": {"method": "GET", "description": "View this documentation"}
        },
        "routing": "Simple prompts → local Ollama (free), Complex → paid models"
    }
    return jsonify(docs)

if __name__ == '__main__':
    import threading
    def run(): app.run(host='0.0.0.0', port=5000, debug=False)
    threading.Thread(target=run).daemon = True
