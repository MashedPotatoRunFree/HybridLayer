#!/usr/bin/env python3
"""Hybrid Layer - Smart LLM Router with Web UI."""

from flask import Flask, request, jsonify, render_template_string
import os
from routers import ModelRouter
import json

app = Flask(__name__)

# Load environment config
config = {
    "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", ""),
    "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
    "DASHSCOPE_API_KEY": os.getenv("DASHSCOPE_API_KEY", ""),
    "LOCAL_LLM_HOST": os.getenv("LOCAL_LLM_HOST", "http://localhost:11434"),
}

model_router = ModelRouter(config)

# Simple HTML template with form input
HTML_TEMPLATE = """<!DOCTYPE html>
<html><head><title>Hybrid Layer</title><style>body{font-family:sans-serif;padding:20px;background:#f5f5f5}
.container{max-width:700px;margin:0 auto;background:white;padding:30px;border-radius:8px;box-shadow:0 2px 4px rgba(0,0,0,0.1)}
h1{color:#2c3e50;border-bottom:2px solid #3498db;padding-bottom:10px}.input-group{margin:15px 0}
label{display:block;margin-bottom:5px;font-weight:bold;color:#555}input,textarea{width:100%;padding:10px;margin-top:3px;border:1px solid #ddd;border-radius:4px;box-sizing:border-box}
button{background:#3498db;color:white;padding:12px 20px;border:none;border-radius:4px;cursor:pointer;font-size:14px;margin-top:10px}
button:hover{background:#2980b9}.results{margin-top:20px;padding:15px;background:#f8f9fa;border-left:4px solid #3498db}.status{padding:10px;margin:10px 0;border-radius:4px;font-size:13px}
.good{background:#d4edda;color:#155724}.bad{background:#f8d7da;color:#721c24}</style></head>
<body><div class="container"><h1>Hybrid Layer - AI Router</h1>
<div id="status" class="status good">Server Ready</div>
<div class="input-group"><label for="config-key">API Key (OpenAI / Claude / Qwen)</label>
<textarea id="config-key" rows="2" placeholder="Paste API keys here, or leave empty to use local model..."></textarea></div>
<div class="input-group"><button onclick="saveConfig()">Save Configuration</button></div>
<div class="input-group"><label for="prompt">Type your message here:</label>
<textarea id="prompt" rows="3" placeholder="Enter your AI request..."></textarea></div>
<div><button onclick="sendToAI()">Send to Router</button></div>
<div id="results" class="results"></div>
<div style="margin-top:20px;font-size:12px;color:#666">Routing logic will decide whether to use paid models or local Ollama based on complexity scoring.</div></div></body>
<script>
function saveConfig(){const key=document.getElementById('config-key').value;fetch('/api/config',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({keys:key})}).then(r=>r.json()).then(d=>{document.getElementById('status').innerHTML=d.msg||'Saved';}).catch(e=>{alert(e);document.getElementById('status').innerHTML='Error:'+e.message;document.getElementById('status').className='status bad'})}
async function sendToAI(){const prompt=document.getElementById('prompt').value.trim();if(!prompt)return alert('Enter a message');const btn=event.target;btn.disabled=true;try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:prompt})});const data=await res.json();showResult(data);document.getElementById('prompt').value=''}catch(e){alert('Error:'+e.message)}finally{btn.disabled=false}}
function showResult(data){const r=document.getElementById('results');r.innerHTML='<strong>Routing:</strong> '+(data.routing||'none')+'<br><strong>Response:</strong>'+(data.response||data.error||'...').substring(0,200)+'...';document.querySelector('.status').innerHTML='Processing complete'}
</script></body></html>"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/config', methods=['POST'])
def set_config():
    data = request.json or {}
    keys = data.get('keys', '')
    config['OPENAI_API_KEY'] = keys.split('\n')[0] if keys else ''
    config['ANTHROPIC_API_KEY'] = keys.split('\n')[1] if len(keys.split('\n'))>1 else ''
    model_router = ModelRouter(config)
    return jsonify({"status": "configured", "msg": "Configuration saved"})

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json or {}
    prompt = data.get('message', '')
    if not prompt:
        return jsonify({"error": "No message"}), 400
    
    try:
        score = analyze_complexity(prompt)
        
        # Try paid models first if available
        if config['OPENAI_API_KEY'] and model_router.call_openai:
            try:
                result = model_router.call_openai([{"role": "user", "content": prompt}])
                response = result.get('choices', [{}])[0].get('message', {}).get('content', '')
                return jsonify({"routing": "PAID_MODEL (GPT-4o)", "complexity": score, "response": response[:100]})
            except:
                pass
        
        # Fall back to local model
        if config['LOCAL_LLM_HOST'] and model_router.call_local_ollama:
            try:
                result = model_router.call_local_ollama(prompt, model="llama3")
                response = result.get('response', 'Local model response...')
                return jsonify({"routing": "LOCAL_MODEL (Ollama)", "complexity": score, "response": response[:100]})
            except Exception as e:
                return jsonify({"routing": "NO_MODEL_AVAILABLE", "complexity": score, "error": str(e)})
        
        return jsonify({"routing": "FALLBACK", "complexity": score, "response": f"Router demo - Score: {score}"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def analyze_complexity(prompt):
    """Score prompt complexity for routing decisions."""
    score = 0
    if len(prompt) > 100: score += 20
    tech_terms = ["code", "function", "class", "debug", "optimize", "algorithm"]
    if any(t in prompt.lower() for t in tech_terms): score += 30
    return min(score, 100)

if __name__ == '__main__':
    import threading
    def run_server():
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    t = threading.Thread(target=run_server)
    t.daemon = True
    t.start()
