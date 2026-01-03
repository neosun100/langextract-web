[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<p align="center">
  <img src="docs/_static/logo.svg" alt="LangExtract Logo" width="128" />
</p>

# LangExtract Web

[![Docker](https://img.shields.io/badge/docker-neosun%2Flangextract-blue?logo=docker)](https://hub.docker.com/r/neosun/langextract)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-blue?logo=python)](https://python.org)

> 🔍 **使用大型語言模型從文本中提取結構化資訊** — 基於 Google LangExtract 函式庫的 Web UI + API + MCP 封裝

![UI 截圖](docs/_static/ui-screenshot.png)

## ✨ 功能特性

- 🎯 **精確源文定位** — 每個提取結果映射回原文精確位置
- 📚 **Few-shot 學習** — 只需幾個範例即可定義提取任務，無需微調
- 📄 **長文檔優化** — 分塊處理 + 多輪提取，提高召回率
- 🌐 **Web 介面** — 現代化響應式設計，支援深色模式和多語言
- 🔌 **REST API** — 完整的 Swagger 文檔 (`/docs`)
- 🤖 **MCP 支援** — Model Context Protocol，AI 助手整合
- 🔧 **LiteLLM 相容** — 支援任意 LLM 提供商 (Gemini, OpenAI, Claude, Ollama 等)
- 📁 **檔案上傳** — 拖曳上傳檔案或從 URL 獲取內容

## 🚀 快速開始

### Docker (推薦)

```bash
docker run -d -p 8600:8600 \
  -e LANGEXTRACT_API_KEY=你的-gemini-api-key \
  neosun/langextract:latest
```

開啟 http://localhost:8600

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

## 📦 安裝部署

### 從原始碼安裝

```bash
git clone https://github.com/neosun100/langextract-web.git
cd langextract-web

# 安裝依賴
pip install -e .
pip install flask flask-cors flasgger gunicorn

# 執行
python app.py
```

### 環境變數

| 變數 | 說明 | 必需 |
|------|------|------|
| `LANGEXTRACT_API_KEY` | Gemini API Key | 是 (使用 Gemini) |
| `OPENAI_API_KEY` | OpenAI API Key | 使用 OpenAI 模型時 |
| `OLLAMA_HOST` | Ollama 伺服器位址 | 使用本地模型時 |
| `PORT` | 服務埠號 (預設: 8600) | 否 |

## 🎮 使用方法

### Web 介面

1. 開啟 http://localhost:8600
2. 輸入文本或拖曳檔案 / 貼上 URL
3. 定義提取指令和 Few-shot 範例
4. 選擇模型並配置參數
5. 點擊「提取」查看結果和視覺化

### REST API

```bash
# 健康檢查
curl http://localhost:8600/health

# 提取
curl -X POST http://localhost:8600/api/extract \
  -H "Content-Type: application/json" \
  -d '{
    "text": "茱麗葉凝望星空，心中思念著羅密歐。",
    "prompt": "提取人物和情感",
    "examples": [{
      "text": "羅密歐輕聲說道",
      "extractions": [{"extraction_class": "character", "extraction_text": "羅密歐"}]
    }],
    "model_id": "gemini-2.5-flash"
  }'
```

完整 API 文檔: http://localhost:8600/docs

### MCP 整合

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

## ⚙️ 配置說明

### 提取參數

| 參數 | 預設值 | 說明 |
|------|--------|------|
| `max_char_buffer` | 1000 | 每次推理的字元數 |
| `extraction_passes` | 1 | 提取輪數 (越高召回越好) |
| `max_workers` | 10 | 並行工作執行緒數 |
| `batch_length` | 10 | 每批處理的區塊數 |
| `temperature` | 0 | 取樣溫度 (0 = 確定性) |
| `context_window_chars` | - | 跨區塊上下文字元數 |

### 支援的模型

| 提供商 | 模型 |
|--------|------|
| Google | `gemini-2.5-flash` ⭐, `gemini-2.5-pro` |
| OpenAI | `gpt-4o`, `gpt-4o-mini` |
| Anthropic | `claude-3-5-sonnet-20241022` |
| Ollama | `gemma2:2b`, `llama3.2:3b` 等 |
| LiteLLM | 任意 `provider/model` 格式 |

## 🏗️ 技術棧

- **後端**: Flask, Gunicorn
- **核心**: [LangExtract](https://github.com/google/langextract) by Google
- **LLM**: Google Gemini, OpenAI, Anthropic, Ollama
- **容器**: Docker

## 📝 更新日誌

### v1.2.0
- ✨ 檔案拖曳上傳
- ✨ URL 內容獲取
- ✨ 自訂模型支援 (LiteLLM)
- ✨ UI 完整參數暴露
- ✨ 專案介紹區域

### v1.0.0
- 🎉 首次發布 Web UI + API + MCP

## 🤝 貢獻指南

歡迎貢獻！請閱讀 [貢獻指南](CONTRIBUTING.md)。

## 📄 授權條款

Apache 2.0 - 查看 [LICENSE](LICENSE)

基於 Google 的 [LangExtract](https://github.com/google/langextract)。

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/langextract-web&type=Date)](https://star-history.com/#neosun100/langextract-web)

## 📱 關注公眾號

![公眾號](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
