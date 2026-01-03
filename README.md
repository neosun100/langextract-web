[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<p align="center">
  <img src="docs/_static/logo.svg" alt="LangExtract Logo" width="128" />
</p>

# LangExtract Web

[![Docker](https://img.shields.io/badge/docker-neosun%2Flangextract-blue?logo=docker)](https://hub.docker.com/r/neosun/langextract)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-blue?logo=python)](https://python.org)

> 🔍 **Extract structured information from text using LLMs** — A web UI + API + MCP wrapper for Google's LangExtract library.

![UI Screenshot](docs/_static/ui-screenshot.png)

## ✨ Features

- 🎯 **Precise Source Grounding** — Every extraction maps back to exact text positions
- 📚 **Few-shot Learning** — Define extraction tasks with just a few examples, no fine-tuning needed
- 📄 **Long Document Optimization** — Chunking + multi-pass extraction for high recall
- 🌐 **Web UI** — Modern, responsive interface with dark mode and i18n support
- 🔌 **REST API** — Full Swagger documentation at `/docs`
- 🤖 **MCP Support** — Model Context Protocol for AI assistant integration
- 🔧 **LiteLLM Compatible** — Use any LLM provider (Gemini, OpenAI, Claude, Ollama, etc.)
- 📁 **File Upload** — Drag & drop files or fetch from URL

## 🚀 Quick Start

### Docker (Recommended)

```bash
docker run -d -p 8600:8600 \
  -e LANGEXTRACT_API_KEY=your-gemini-api-key \
  neosun/langextract:latest
```

Open http://localhost:8600

### Docker Compose

```yaml
services:
  langextract:
    image: neosun/langextract:latest
    ports:
      - "8600:8600"
    environment:
      - LANGEXTRACT_API_KEY=${LANGEXTRACT_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OLLAMA_HOST=http://host.docker.internal:11434
    volumes:
      - /tmp/langextract:/tmp/langextract
    extra_hosts:
      - "host.docker.internal:host-gateway"
```

```bash
docker compose up -d
```

## 📦 Installation

### From Source

```bash
git clone https://github.com/neosun100/langextract-web.git
cd langextract-web

# Install dependencies
pip install -e .
pip install flask flask-cors flasgger gunicorn

# Run
python app.py
```

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `LANGEXTRACT_API_KEY` | Gemini API Key | Yes (for Gemini) |
| `OPENAI_API_KEY` | OpenAI API Key | For OpenAI models |
| `OLLAMA_HOST` | Ollama server URL | For local models |
| `PORT` | Server port (default: 8600) | No |

## 🎮 Usage

### Web UI

1. Open http://localhost:8600
2. Enter text or drag & drop a file / paste URL
3. Define extraction prompt and few-shot examples
4. Select model and configure parameters
5. Click "Extract" and view results with visualization

### REST API

```bash
# Health check
curl http://localhost:8600/health

# Extract
curl -X POST http://localhost:8600/api/extract \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Lady Juliet gazed at the stars, her heart aching for Romeo.",
    "prompt": "Extract characters and emotions",
    "examples": [{
      "text": "ROMEO spoke softly",
      "extractions": [{"extraction_class": "character", "extraction_text": "ROMEO"}]
    }],
    "model_id": "gemini-2.5-flash"
  }'
```

Full API documentation: http://localhost:8600/docs

### MCP Integration

```json
{
  "mcpServers": {
    "langextract": {
      "command": "docker",
      "args": ["exec", "-i", "langextract", "python", "mcp_server.py"]
    }
  }
}
```

## ⚙️ Configuration

### Extraction Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_char_buffer` | 1000 | Characters per inference chunk |
| `extraction_passes` | 1 | Number of extraction rounds (higher = better recall) |
| `max_workers` | 10 | Parallel workers for speed |
| `batch_length` | 10 | Chunks per batch |
| `temperature` | 0 | Sampling temperature (0 = deterministic) |
| `context_window_chars` | - | Cross-chunk context for coreference |

### Supported Models

| Provider | Models |
|----------|--------|
| Google | `gemini-2.5-flash` ⭐, `gemini-2.5-pro` |
| OpenAI | `gpt-4o`, `gpt-4o-mini` |
| Anthropic | `claude-3-5-sonnet-20241022` |
| Ollama | `gemma2:2b`, `llama3.2:3b`, etc. |
| LiteLLM | Any `provider/model` format |

## 🏗️ Tech Stack

- **Backend**: Flask, Gunicorn
- **Core**: [LangExtract](https://github.com/google/langextract) by Google
- **LLM**: Google Gemini, OpenAI, Anthropic, Ollama
- **Container**: Docker

## 📝 Changelog

### v1.2.0
- ✨ File drag & drop upload
- ✨ URL content fetching
- ✨ Custom model support (LiteLLM)
- ✨ Full parameter exposure in UI
- ✨ Project introduction section

### v1.0.0
- 🎉 Initial release with Web UI + API + MCP

## 🤝 Contributing

Contributions welcome! Please read the [Contributing Guide](CONTRIBUTING.md).

## 📄 License

Apache 2.0 - See [LICENSE](LICENSE)

Based on [LangExtract](https://github.com/google/langextract) by Google.

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/langextract-web&type=Date)](https://star-history.com/#neosun100/langextract-web)

## 📱 Follow Us

![WeChat](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
