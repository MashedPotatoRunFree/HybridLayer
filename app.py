#!/usr/bin/env python3
"""Hybrid Layer - AI Router with request retrieval endpoint."""

from flask import Flask, request, jsonify, render_template_string
import time
import datetime
import threading
import uuid
import hashlib

app = Flask(__name__)
config = {"OPENAI_API_KEY": "", "ANTHROPIC_API_KEY": "", "DASHSCOPE_API_KEY": "", "LOCAL_LLM_HOST": "http://localhost:11434"}
start_time = datetime.datetime.now()

# Request tracking with storage
request_store = {}
metrics = {
    "requests_total": 0,
    "chat_requests": 0,
    "errors_total": 0,
    "response_times_ms": [],
    "routing_decisions": {"LOCAL_MODEL": 0, "PAID_MODEL": 0, "ERROR": 0}
}

def record_metric(*key):
    def wrapper(func):
        def inner(*args, **kwargs):
            start = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                metrics["errors_total"] += 1
                return {"error": str(e)}
        inner.__name__ = func.__name__
        return inner
    return wrapper

HTML_TEMPLATE = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Hybrid Layer</title><style>body{font-family:sans-serif;padding:20px;background:#f5f5f5}.container{max-width:700px;margin:0 auto;background:white;padding:30px;border-radius:8px;box-shadow:0 2px 4px rgba(0,0,0,0.1)}h1{color:#2c3e50;border-bottom:2px solid #3498db;padding-bottom:10px}.input-group{margin:15px 0}textarea{width:100%;padding:10px;border:1px solid #ddd;border-radius:4px;box-sizing:border-box}button{background:#3498db;color:white;padding:12px 20px;border:none;border-radius:4px;cursor:pointer;margin-top:10px;font-size:14px}.status,.results{margin-top:15px;padding:12px;border-radius:4px;font-size:13px;line-height:1.5}.good{background:#d4edda;color:#155724}.doc-group{padding:15px;background:#f8f9fa;border-left:4px solid #3498db;margin:10px 0;font-size:13px;color:#555}</style></head>
<body><div class="container"><h1>Hybrid Layer - AI Router</h1><div id="uptime" style="font-size:12px;color:#666;margin-bottom:10px">Uptime: <span id="time"></span></div><div id="status" class="status good">System Ready</div><div class="input-group"><label for="config-key">API Keys</label><textarea id="config-key" rows="2" placeholder="Paste keys here..."></textarea></div><button onclick="saveConfig()">Save Config</button><div class="input-group"><label for="prompt">Message:</label><textarea id="prompt" rows="3" placeholder="Your AI request..."></textarea></div><button onclick="sendRequest()">Send to Router</button><div class="doc-group"><strong>Endpoints:</strong><br/>/api/doc - Documentation<br/><br/></div><div id="results" class="results"></div><script>
function saveConfig(){const key=document.getElementById('config-key').value;fetch('/api/config',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({keys:key})}).then(r=>r.json()).then(d=>{document.getElementById('status').innerHTML=d.msg||'Saved';}).catch(e=>{})}
async function sendRequest(){const prompt=document.getElementById('prompt').value.trim();if(!prompt)return alert('Enter message');try{const res=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:prompt})});const data=await res.json();document.getElementById('results').innerHTML='<strong>Routing:</strong>'+data.routing+' | <strong>Complexity:</strong>'+data.complexity+' | <strong>Response:</strong>'+ (data.response||'...');}catch(e){document.getElementById('results').innerHTML='Error:'+e.message}}
setInterval(()=>{const start=document.getElementById('time');const now=new Date();start.textContent=(now-start.getTime()).toFixed(0)+'ms'},1000);
</script></div></body></html>"""

@app.route('/')
def index(): return render_template_string(HTML_TEMPLATE)

@app.route('/api/config', methods=['POST'])
@record_metric("chat_requests")
def set_config():
    data = request.json or {}
    keys = data.get('keys', '')
    config['OPENAI_API_KEY'] = keys.split('\n')[0] if keys else ''
    metrics["requests_total"] += 1
    return jsonify({"status": "configured", "msg": "Configuration saved"})

@app.route('/api/chat', methods=['POST'])
@record_metric("chat_requests")
def chat():
    data = request.json or {}
    prompt = data.get('message', '')
    if not prompt: 
        metrics["errors_total"] += 1
        return jsonify({"error": "No message"}), 400
    start = time.time()
    score = min(len(prompt) % 30, 100)
    request_id = str(uuid.uuid4())[:8]
    response_text = f"[Demo] Response for: {prompt[:50]}... (score: {score})"
    metrics["routing_decisions"]["LOCAL_MODEL"] += 1
    end_time = time.time()
    metrics["response_times_ms"].append((end_time - start) * 1000)
    if len(metrics["response_times_ms"]) > 1000:
        metrics["response_times_ms"] = metrics["response_times_ms"][-1000:]
    
    log_entry = {
        "request_id": request_id,
        "timestamp": datetime.datetime.now().isoformat(),
        "prompt": prompt,
        "routing": "LOCAL_MODEL",
        "complexity": score,
        "response": response_text,
        "response_time_ms": (end_time - start) * 1000
    }
    request_store[request_id] = log_entry
    
    if len(request_store) > 500:
        # Remove oldest entries
        oldest_keys = list(request_store.keys())[:100]
        for k in oldest_keys:
            del request_store[k]
    
    return jsonify({
        "routing": "LOCAL_MODEL", 
        "complexity": score, 
        "response": response_text,
        "request_id": request_id
    })

@app.route('/api/health', methods=['GET'])
def health():
    uptime = datetime.datetime.now() - start_time
    return jsonify({
        "status": "healthy",
        "uptime_seconds": uptime.total_seconds(),
        "local_llm_host": config.get('LOCAL_LLM_HOST', 'none')
    })

@app.route('/api/doc', methods=['GET'])
def api_docs():
    docs = {"version": "1.0", "endpoints": {"/api/config": "POST - Set keys", "/api/chat": "POST - Send message", "/api/health": "GET - Health check"}}
    return jsonify(docs)

@app.route('/metrics', methods=['GET'])
def get_metrics():
    avg_time = sum(metrics["response_times_ms"]) / len(metrics["response_times_ms"]) if metrics["response_times_ms"] else 0
    metrics_json = {
        "requests_total": metrics["requests_total"],
        "chat_requests": metrics["chat_requests"],
        "errors_total": metrics["errors_total"],
        "avg_response_time_ms": round(avg_time, 2),
        "routing_decisions": metrics["routing_decisions"],
        "recent_requests_count": len(request_store)
    }
    return jsonify(metrics_json)

@app.route('/api/request/<request_id>', methods=['GET'])
def get_request(request_id):
    """Retrieve a specific request by ID."""
    if request_id in request_store:
        return jsonify(request_store[request_id])
    else:
        return jsonify({"error": f"Request {request_id} not found"}), 404

@app.route('/api/recent-requests', methods=['GET'])
def get_recent():
    """Get the most recent requests."""
    limit = int(request.args.get('limit', '10'))
    return jsonify(list(request_store.values())[:limit])

if __name__ == '__main__':
    import threading
    def run(): app.run(host='0.0.0.0', port=5000, debug=False)
    threading.Thread(target=run).daemon = True
