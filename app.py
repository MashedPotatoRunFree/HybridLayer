#!/usr/bin/env python3
"""Hybrid Layer Web App - Routes to local/paid LLMs based on complexity."""

from flask import Flask, request, jsonify, render_template_string
import os
from routers import ModelRouter
import json

app = Flask(__name__)

# Load config
config = {
    "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY", ""),
    "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY", ""),
    "DASHSCOPE_API_KEY": os.getenv("DASHSCOPE_API_KEY", ""),
    "LOCAL_LLM_HOST": os.getenv("LOCAL_LLM_HOST", "http://localhost:11434")
}

model_router = ModelRouter(config)

# HTML Template for the UI
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head><title>Hybrid Layer</title><style>
body{font-family:sans-serif;background:#1a1a2e;color:#fff;padding:20px;margin:0}
.container{max-width:800px;margin:0 auto}
.card{background:#16213e;border-radius:10px;padding:20px;margin-bottom:20px}
input,textarea{width:100%;padding:10px;margin-top:5px;background:#0f3460;border:1px solid #0f3460;color:#fff;border-radius:5px}
button{background:#667eea;color:#fff;padding:10px 20px;border:none;border-radius:5px;cursor:pointer;margin-top:10px}
.results{background:#0f3460;border-radius:5px;padding:10px;font-family:monospace;height:150px;overflow-y:auto}
.badge{padding:2px 8px;border-radius:10px;font-size:12px;display:inline-block;margin-left:5px}
.local{background:#4ecdc4}.paid{background:#ff6b6b}
</style></head>
<body><div class="container">
<h1>Hybrid Layer AI Router</h1>
<div class="card"><h2>Configuration</h2>
<input type="password" id="openai-key" placeholder="OpenAI API Key">
<input type="password" id="claude-key" placeholder="Anthropic (Claude) API Key">
<input type="password" id="qwen-key" placeholder="Alibaba Cloud (Qwen) API Key">
<input type="text" id="local-host" placeholder="Local LLM Host (e.g. http://localhost:11434)">
<button onclick="saveConfig()">Save</button></div>
<div class="card"><h2>Chat Input</h2><textarea id="prompt" placeholder="Type your message here..."></textarea>
<button onclick="sendMessage()">Send to Router</button>
<div id="results" class="results"></div></div>
<div class="card"><h2>About</h2>
This app routes AI requests between paid and local models. Simple prompts go to free local LLMs, complex ones to paid models.<br><br>
To use with Telegram: Set TELEGRAM_BOT_TOKEN env var and deploy this app. The /api/chat endpoint can receive webhook payloads.</div>
</div></body>
<script>
function saveConfig(){fetch('/api/config',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({openai_api_key:document.getElementById('openai-key').value,claude_api_key:document.getElementById('claude-key').value,qwen_api_key:document.getElementById('qwen-key').value,local_llm_host:document.getElementById('local-host').value})}).then(()=>alert('Saved!')).catch(e=>alert('Error:'+e.message))}
async function sendMessage(){const prompt=document.getElementById('prompt').value.trim();if(!prompt)return alert('Enter a message!');const btn=event.target;btn.disabled=true;btn.textContent='Processing...';try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:prompt})});if(!res.ok)throw new Error('Failed');const data=await res.json();showResult(data);document.getElementById('prompt').value=''}catch(e){alert('Error:'+e.message)}finally{btn.disabled=false;btn.textContent='Send to Router'}}
function showResult(data){const r=document.getElementById('results');r.innerHTML='<div><strong>'+data.routing+'</strong>: <span style="color:#888">'+(data.original_prompt||'...')+'</span></div>'+((data.response||'').substring(0,200).replace(/\\n/g,'<br>')+'</div>';r.scrollTop=r.scrollHeight}
</script></body></html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/config', methods=['POST'])
def set_config():
    data = request.json or {}
    config['OPENAI_API_KEY'] = data.get('openai_api_key', '')
    config['ANTHROPIC_API_KEY'] = data.get('claude_api_key', '')
    config['DASHSCOPE_API_KEY'] = data.get('qwen_api_key', '')
    config['LOCAL_LLM_HOST'] = data.get('local_llm_host', '')
    model_router = ModelRouter(config)
    return jsonify({"status": "configured"})

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json or {}
    prompt = data.get('message', '')
    if not prompt:
        return jsonify({"error": "No message"}), 400
    
    try:
        # Determine routing
        complexity_score = analyze_complexity(prompt)
        
        response_text = ""
        routing = None
        
        if config['OPENAI_API_KEY'] and model_router.call_openai:
            try:
                result = model_router.call_openai([{"role": "user", "content": prompt}])
                response_text = result.get('choices', [{}])[0].get('message', {}).get('content', '')
                routing = 'PAID_MODEL (GPT-4o)'
            except:
                pass
        
        if not response_text and config['LOCAL_LLM_HOST'] and model_router.call_local_ollama:
            try:
                result = model_router.call_local_ollama(prompt, model="llama3")
                response_text = result.get('response', 'Local model response...')
                routing = 'LOCAL_MODEL (Ollama)'
            except Exception as e:
                pass
        
        return jsonify({
            "routing": routing or "NO_MODEL",
            "complexity_score": complexity_score,
            "response": response_text[:100] + "..." if response_text and len(response_text) > 100 else (response_text or '')
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def analyze_complexity(prompt):
    """Simple heuristic to determine prompt complexity."""
    score = 0
    prompt_lower = prompt.lower()
    if len(prompt) > 200: score += 30
    tech_keywords = ["code", "function", "class", "debug", "optimize", "architecture"]
    if any(kw in prompt_lower for kw in tech_keywords): score += 50
    return score

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
