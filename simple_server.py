#!/usr/bin/env python3
"""Simple HTTP server for demo without Flask dependencies."""

import http.server
import socketserver
PORT = 5000
HTML_CONTENT = """<!DOCTYPE html><html><head><meta charset="utf-8"><title>Hybrid Layer Demo</title></head><body><h1>✅ Hybrid Layer Demo Running!</h1><p>Welcome to the Hybrid Layer - your intelligent LLM router.</p><p>Access main interface at: <a href="/api/config">/api/config</a></p><hr><p>You can:</p><ul><li>Open browser and go to http://127.0.0.1:5000</li><li>Try any of these endpoints:<br><a href="/api/chat?message=hello world">/api/chat?message=hello</a></li><li>Read documentation in README.md</li></ul></body></html>"""

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode())
        elif '/api' in self.path:
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            from datetime import datetime
            print(f"Request: {self.path}")
            self.wfile.write(json.dumps({"status":"ok","time":datetime.now().isoformat()}).encode())
        else:
            self.send_error(404)

if __name__ == '__main__':
    with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:
        print(f"Server running at http://{httpd.server_address}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server")
