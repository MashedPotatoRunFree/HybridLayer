#!/usr/bin/env python3
"""Simple HTTP server for Hybrid Layer demo - runs reliably on Windows."""

import http.server
import socketserver
import json
from datetime import datetime

PORT = 5000

HTML = """<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Hybrid Layer</title></head>
<body style="font-family:sans-serif;margin:40px;background:#1a1a2e;color:#fff;">
<h1>Server running successfully!</h1>
<div id="status" style="background:#0f3460;padding:15px;border-radius:8px;margin-top:20px;">Status: ACTIVE</div>
<p>Endpoints:<br><a href="/">Home</a> | <a href="/api/health">Health Check</a></p>
<hr>
<div id="out" style="background:#0f3460;padding:15px;border-radius:8px;margin-top:20px;"></div>
<script>document.getElementById('status').innerHTML='Status: ACTIVE';document.getElementById('out').innerText='Demo server is running at http://'+window.location.href;</script>
</body>
</html>"""

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.end_headers()
            self.wfile.write(HTML.encode())
        elif '/api/health' in self.path:
            data = json.dumps({"status":"ok","time":datetime.now().isoformat()})
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.end_headers()
            self.wfile.write(data.encode())
        else:
            self.send_error(404)

    def do_POST(self):
        if '/api/chat' in self.path:
            print("Chat received")
            resp = json.dumps({"routing":"demo","response":"Demo response"})
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.end_headers()
            self.wfile.write(resp.encode())
        else:
            self.send_error(404)

    def log_message(self, *args): pass

if __name__ == '__main__':
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(('0.0.0.0', PORT), Handler) as httpd:
        print("Server running at:")
        print("  Local:   http://127.0.0.1:" + str(PORT))
        print("  Network: http://" + httpd.server_address[0] + ":" + str(PORT))
        print()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
