# Hybrid Layer - AI Model Router 🚀

Intelligent router between free local models (Ollama) and paid APIs (OpenAI, Claude, Qwen).

## Quick Start

```bash
# Install dependencies
pip install flask requests httpx python-dotenv

# Run server
cd C:\Users\PC\.openclaw\workspace\coordinator\HybridLayer
python app.py
```

Then open: http://localhost:5000

Or use the demo HTML interface: web.html

## Features

- ✅ Automatic routing based on complexity scoring
- ✅ Simple prompts → Local Ollama (free)
- ✅ Complex requests → Paid models (GPT-4o, Qwen-Max, Claude)
- ✅ Web UI with configuration form
- ✅ Ready for Telegram integration

## Configuration

1. Paste API keys in the config textarea
2. Leave empty for local-only mode
3. Set up Ollama on localhost:11434

## Development

```bash
git add -A
git commit -m "Iter X/100: <features>"
git push origin main
```

---
© 2026 Hybrid Layer Project
