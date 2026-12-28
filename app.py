#!/usr/bin/env python3
"""Hybrid Layer - AI Router with file upload support."""

from flask import Flask, request, jsonify, render_template_string
import os
import io
from routers import ModelRouter
import base64

app = Flask(__name__)
config = {"OPENAI_API_KEY": "", "ANTHROPIC_API_KEY": "", "DASHSCOPE_API_KEY": "", "LOCAL_LLM_HOST": "http://localhost:11434"}
model_router = ModelRouter(config)

HTML_TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Hybrid Layer</title><style>body{font-family:sans-serif;padding:20px;background:#f5f5f5}.container{max-width:700px;margin:0 auto;background:white;padding:30px;border-radius:8px;box-shadow:0 2px 4px rgba(0,0,0,0.1)}h1{color:#2c3e50;border-bottom:2px solid #3498db;padding-bottom:10px}.input-group{margin:15px 0}label{display:block;margin-bottom:5px;font-weight:bold;color:#555}input[type=file]{padding:5px;border:1px solid #ddd;border-radius:4px}.status,.results{margin-top:15px;padding:12px;border-radius:4px;font-size:13px}.good{background:#d4edda;color:#155724}.bad{background:#f8d7da;color:#721c24}button{background:#3498db;color:white;padding:10px 15px;border:none;border-radius:4px;cursor:pointer;margin-top:5px}</style></head>
<body><div class="container"><h1>Hybrid Layer - AI Router</h1>
<div id="status" class="status good">Ready</div>
<div class="input-group"><label>Upload File (PDF, TXT, etc.)</label><input type="file" id="file" accept=".txt,.pdf,.md,.json"></div>
<div class="input-group"><label for="config-key">API Keys</label><textarea id="config-key" rows="2" placeholder="OpenAI API key (leave empty for local)"></textarea></div>
<button onclick="saveConfig()">Save Config</button>
<div class="input-group"><label for="prompt">Message:</label><textarea id="prompt" rows="3" placeholder="Your request..."></textarea></div>
<button onclick="processRequest()">Process Request</button>
<div id="results" class="results"></div><hr style="margin-top:20px;color:#999;font-size:11px">File upload enabled for document analysis routing.</div></body>
<script>function saveConfig(){const key=document.getElementById('config-key').value;fetch('/api/config',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({keys:key})}).then(r=>r.json()).then(d=>{document.getElementById('status').innerHTML=d.msg||'Saved';}).catch(e=>{})}async function processRequest(){const prompt=document.getElementById('prompt').value.trim();if(!prompt)return alert('Enter message');const file=document.getElementById('file').files[0];const fd=new FormData();fd.append('message',prompt);fd.append('file',file);const res=await fetch('/api/chat',{method:'POST',body:fd});const data=await res.json();showResult(data);}</script></html>"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/config', methods=['POST'])
def set_config():
    data = request.json or {}
    keys = data.get('keys', '')
    config['OPENAI_API_KEY'] = keys.split('\n')[0] if keys else ''
    model_router = ModelRouter(config)
    return jsonify({"status": "configured", "msg": "Configuration saved"})

@app.route('/api/chat', methods=['POST'])
def chat():
    fd = request.form if 'message' in request.files else None
    prompt = fd.get('message', '') if fd else (request.json and request.json.get('message', ''))
    file = fd.get('file') if fd else None
    file_content = None
    
    if file:
        # Simple text extraction for demo
        try:
            content = file.read().decode()
            prompt = prompt + "\n\nFile content:\n" + content[:500]
            file_content = content  # Store for later use
        except:
            pass
    
    if not prompt:
        return jsonify({"error": "No message"}), 400
    
    try:
        score = analyze_complexity(prompt)
        
        # Check local model first (free tier)
        if config['LOCAL_LLM_HOST']:
            response = f"[Demo] Local routing decision - Complexity score: {score}"
            return jsonify({"routing": "LOCAL_MODEL", "complexity": score, "response": response})
        
        # Fall back to paid models
        return jsonify({"routing": "NO_LOCAL_MODEL", "complexity": score, "response": "No local LLM configured - use API keys"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def analyze_complexity(prompt):
    """Score request complexity for model routing."""
    score = 0
    if len(prompt) > 150: score += 25
    technical = ["code", "function", "algorithm", "debug", "optimize", "refactor"]
    if any(t in prompt.lower() for t in technical): score += 40
    if file_content and len(file_content) > 100: score += 20
    return min(score, 100)

@app.route('/api/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file"}), 400
    f = request.files['file']
    if f.filename:
        try:
            content = f.read().decode()
            # Store or process file here
            return jsonify({"status": "uploaded", "filename": f.filename, "size": len(content)})
        except Exception as e:
            return jsonify({"error": str(e)}), 500
    return jsonify({"error": "Invalid upload"}), 400

if __name__ == '__main__':
    import threading
    def run(): app.run(host='0.0.0.0', port=5000, debug=False)
    threading.Thread(target=run).daemon = True
    threading.Thread().start()
