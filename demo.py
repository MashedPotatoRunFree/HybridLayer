#!/usr/bin/env python3
"""
Simple Python HTTP server for Hybrid Layer demo.
Open this in a new terminal window: cd .\HybridLayer && python demo.py
"""

import http.server
import socketserver
import json
from datetime import datetime

PORT = 5000

HTML = """<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Hybrid Layer Demo</title>
<style>body{font-family:sans-serif;margin:40px;background:#1a1a2e;color:#fff}
h1{color:#4ecdc4}.status{background:#0f3460;padding:20px;border-radius:8px;margin-top:20px}
button{padding:10px 20px;cursor:pointer;background:#667eea;color:#fff;border:none;border-radius:5px;margin:5px}</style>
</head><body><div style="max-width:800px"><h1>✅ Hybrid Layer Demo Server Running!</h1><p class="status">Status: <span id="s">READY</span></p>
<div id="out"></div><br><button onclick="test()">Test /api/health</button>
<button onclick="window.location.href='/api/config'">Go to Config</button>
<hr><p>Endpoints:<a href="/"><b>/</b> Home</a> | <a href="/api/health"><b>/api/health</b> Health Check</a></p></div></body></html>"""

class DemoHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send(200, {'Content-Type':'text/html'}, HTML.encode())
        elif '/api/health' in self.path:
            data = json.dumps({"status":"ok","time":datetime.now().isoformat()})
            self.send(200, {'Content-Type':'application/json'}, data.encode())
        else:
            self.send(200, {'Content-Type':'text/plain'}, b"Hybrid Layer Server\nEndpoints: /  /api/health")

    def do_POST(self):
        if '/api/chat' in self.path:
            print(f"Chat received: {self.rfile.read(int(self.headers.get('Content-Length',0))).decode()[:50]}...")
            resp = json.dumps({"routing":"demo","message":"Demo response"})
            self.send(200, {'Content-Type':'application/json'}, resp.encode())
        else:
            self.send(404, {'Content-Type':'text/plain'}, b"Not found")

    def log_message(self, *a): pass  # Suppress logging

if __name__ == '__main__':
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('0.0.0.0', PORT), DemoHandler) as httpd:
        print(f"\n✅ Server running at:")
        print(f"   Local:   http://127.0.0.1:{PORT}")
        print(f"   Network: http://{httpd.server_address[0]}:{PORT}")
        print("Press Ctrl+C to stop\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down...")
