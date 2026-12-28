#!/usr/bin/env python3
"""Simple demo server for Hybrid Layer."""

from flask import Flask, request, jsonify
app = Flask(__name__)

@app.route('/')
def home():
    return '<h1>Hybrid Layer Demo Server Running!</h1><p>Access the main interface at: /api/config</p>'

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "time": str(__import__('datetime').datetime.now())})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
