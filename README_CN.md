[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<p align="center">
  <img src="docs/_static/logo.svg" alt="LangExtract Logo" width="128" />
</p>

# LangExtract Web

[![Docker](https://img.shields.io/badge/docker-neosun%2Flangextract-blue?logo=docker)](https://hub.docker.com/r/neosun/langextract)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-blue?logo=python)](https://python.org)

> 🔍 **使用大语言模型从文本中提取结构化信息** — 基于 Google LangExtract 库的 Web UI + API + MCP 封装

![UI 截图](docs/_static/ui-screenshot.png)

## ✨ 功能特性

- 🎯 **精确源文定位** — 每个提取结果映射回原文精确位置
- 📚 **Few-shot 学习** — 只需几个示例即可定义提取任务，无需微调
- 📄 **长文档优化** — 分块处理 + 多轮提取，提高召回率
- 🌐 **Web 界面** — 现代化响应式设计，支持深色模式和多语言
- 🔌 **REST API** — 完整的 Swagger 文档 (`/docs`)
- 🤖 **MCP 支持** — Model Context Protocol，AI 助手集成
- 🔧 **LiteLLM 兼容** — 支持任意 LLM 提供商 (Gemini, OpenAI, Claude, Ollama 等)
- 📁 **文件上传** — 拖拽上传文件或从 URL 获取内容

## 🚀 快速开始

### Docker (推荐)

```bash
docker run -d -p 8600:8600 \
  -e LANGEXTRACT_API_KEY=你的-gemini-api-key \
  neosun/langextract:latest
```

打开 http://localhost:8600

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

## 📦 安装部署

### 从源码安装

```bash
git clone https://github.com/neosun100/langextract-web.git
cd langextract-web

# 安装依赖
pip install -e .
pip install flask flask-cors flasgger gunicorn

# 运行
python app.py
```

### 环境变量

| 变量 | 说明 | 必需 |
|------|------|------|
| `LANGEXTRACT_API_KEY` | Gemini API Key | 是 (使用 Gemini) |
| `OPENAI_API_KEY` | OpenAI API Key | 使用 OpenAI 模型时 |
| `OLLAMA_HOST` | Ollama 服务器地址 | 使用本地模型时 |
| `PORT` | 服务端口 (默认: 8600) | 否 |

## 🎮 使用方法

### Web 界面

1. 打开 http://localhost:8600
2. 输入文本或拖拽文件 / 粘贴 URL
3. 定义提取指令和 Few-shot 示例
4. 选择模型并配置参数
5. 点击"提取"查看结果和可视化

### REST API

```bash
# 健康检查
curl http://localhost:8600/health

# 提取
curl -X POST http://localhost:8600/api/extract \
  -H "Content-Type: application/json" \
  -d '{
    "text": "朱丽叶凝望星空，心中思念着罗密欧。",
    "prompt": "提取人物和情感",
    "examples": [{
      "text": "罗密欧轻声说道",
      "extractions": [{"extraction_class": "character", "extraction_text": "罗密欧"}]
    }],
    "model_id": "gemini-2.5-flash"
  }'
```

完整 API 文档: http://localhost:8600/docs

### MCP 集成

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

## ⚙️ 配置说明

### 提取参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `max_char_buffer` | 1000 | 每次推理的字符数 |
| `extraction_passes` | 1 | 提取轮数 (越高召回越好) |
| `max_workers` | 10 | 并行工作线程数 |
| `batch_length` | 10 | 每批处理的块数 |
| `temperature` | 0 | 采样温度 (0 = 确定性) |
| `context_window_chars` | - | 跨块上下文字符数 |

### 支持的模型

| 提供商 | 模型 |
|--------|------|
| Google | `gemini-2.5-flash` ⭐, `gemini-2.5-pro` |
| OpenAI | `gpt-4o`, `gpt-4o-mini` |
| Anthropic | `claude-3-5-sonnet-20241022` |
| Ollama | `gemma2:2b`, `llama3.2:3b` 等 |
| LiteLLM | 任意 `provider/model` 格式 |

## 🏗️ 技术栈

- **后端**: Flask, Gunicorn
- **核心**: [LangExtract](https://github.com/google/langextract) by Google
- **LLM**: Google Gemini, OpenAI, Anthropic, Ollama
- **容器**: Docker

## 📝 更新日志

### v1.2.0
- ✨ 文件拖拽上传
- ✨ URL 内容获取
- ✨ 自定义模型支持 (LiteLLM)
- ✨ UI 完整参数暴露
- ✨ 项目介绍区域

### v1.0.0
- 🎉 首次发布 Web UI + API + MCP

## 🤝 贡献指南

欢迎贡献！请阅读 [贡献指南](CONTRIBUTING.md)。

## 📄 许可证

Apache 2.0 - 查看 [LICENSE](LICENSE)

基于 Google 的 [LangExtract](https://github.com/google/langextract)。

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/langextract-web&type=Date)](https://star-history.com/#neosun100/langextract-web)

## 📱 关注公众号

![公众号](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
