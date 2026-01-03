[English](README.md) | [简体中文](README_CN.md) | [繁體中文](README_TW.md) | [日本語](README_JP.md)

<p align="center">
  <img src="docs/_static/logo.svg" alt="LangExtract Logo" width="128" />
</p>

# LangExtract Web

[![Docker](https://img.shields.io/badge/docker-neosun%2Flangextract-blue?logo=docker)](https://hub.docker.com/r/neosun/langextract)
[![License](https://img.shields.io/badge/license-Apache%202.0-green)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-blue?logo=python)](https://python.org)

> 🔍 **LLMを使用してテキストから構造化情報を抽出** — Google LangExtractライブラリのWeb UI + API + MCPラッパー

![UIスクリーンショット](docs/_static/ui-screenshot.png)

## ✨ 機能

- 🎯 **正確なソース位置特定** — 各抽出結果を元テキストの正確な位置にマッピング
- 📚 **Few-shot学習** — 数例のサンプルで抽出タスクを定義、ファインチューニング不要
- 📄 **長文書最適化** — チャンク処理 + 複数パス抽出で高い再現率
- 🌐 **Web UI** — モダンでレスポンシブなインターフェース、ダークモード・多言語対応
- 🔌 **REST API** — `/docs`で完全なSwaggerドキュメント
- 🤖 **MCP対応** — Model Context Protocol、AIアシスタント統合
- 🔧 **LiteLLM互換** — 任意のLLMプロバイダー対応 (Gemini, OpenAI, Claude, Ollama等)
- 📁 **ファイルアップロード** — ドラッグ&ドロップまたはURLから取得

## 🚀 クイックスタート

### Docker (推奨)

```bash
docker run -d -p 8600:8600 \
  -e LANGEXTRACT_API_KEY=your-gemini-api-key \
  neosun/langextract:latest
```

http://localhost:8600 を開く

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

## 📦 インストール

### ソースから

```bash
git clone https://github.com/neosun100/langextract-web.git
cd langextract-web

# 依存関係をインストール
pip install -e .
pip install flask flask-cors flasgger gunicorn

# 実行
python app.py
```

### 環境変数

| 変数 | 説明 | 必須 |
|------|------|------|
| `LANGEXTRACT_API_KEY` | Gemini API Key | はい (Gemini使用時) |
| `OPENAI_API_KEY` | OpenAI API Key | OpenAIモデル使用時 |
| `OLLAMA_HOST` | OllamaサーバーURL | ローカルモデル使用時 |
| `PORT` | サーバーポート (デフォルト: 8600) | いいえ |

## 🎮 使用方法

### Web UI

1. http://localhost:8600 を開く
2. テキストを入力、またはファイルをドラッグ&ドロップ / URLを貼り付け
3. 抽出プロンプトとFew-shotサンプルを定義
4. モデルを選択しパラメータを設定
5. 「抽出」をクリックして結果と可視化を確認

### REST API

```bash
# ヘルスチェック
curl http://localhost:8600/health

# 抽出
curl -X POST http://localhost:8600/api/extract \
  -H "Content-Type: application/json" \
  -d '{
    "text": "ジュリエットは星を見つめ、ロミオを想っていた。",
    "prompt": "人物と感情を抽出",
    "examples": [{
      "text": "ロミオは静かに言った",
      "extractions": [{"extraction_class": "character", "extraction_text": "ロミオ"}]
    }],
    "model_id": "gemini-2.5-flash"
  }'
```

完全なAPIドキュメント: http://localhost:8600/docs

### MCP統合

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

## ⚙️ 設定

### 抽出パラメータ

| パラメータ | デフォルト | 説明 |
|-----------|---------|------|
| `max_char_buffer` | 1000 | 推論あたりの文字数 |
| `extraction_passes` | 1 | 抽出ラウンド数 (高いほど再現率向上) |
| `max_workers` | 10 | 並列ワーカー数 |
| `batch_length` | 10 | バッチあたりのチャンク数 |
| `temperature` | 0 | サンプリング温度 (0 = 決定的) |
| `context_window_chars` | - | チャンク間コンテキスト文字数 |

### 対応モデル

| プロバイダー | モデル |
|-------------|--------|
| Google | `gemini-2.5-flash` ⭐, `gemini-2.5-pro` |
| OpenAI | `gpt-4o`, `gpt-4o-mini` |
| Anthropic | `claude-3-5-sonnet-20241022` |
| Ollama | `gemma2:2b`, `llama3.2:3b` 等 |
| LiteLLM | 任意の `provider/model` 形式 |

## 🏗️ 技術スタック

- **バックエンド**: Flask, Gunicorn
- **コア**: [LangExtract](https://github.com/google/langextract) by Google
- **LLM**: Google Gemini, OpenAI, Anthropic, Ollama
- **コンテナ**: Docker

## 📝 変更履歴

### v1.2.0
- ✨ ファイルドラッグ&ドロップアップロード
- ✨ URLコンテンツ取得
- ✨ カスタムモデル対応 (LiteLLM)
- ✨ UI全パラメータ公開
- ✨ プロジェクト紹介セクション

### v1.0.0
- 🎉 Web UI + API + MCP 初回リリース

## 🤝 コントリビューション

貢献歓迎！[コントリビューションガイド](CONTRIBUTING.md)をお読みください。

## 📄 ライセンス

Apache 2.0 - [LICENSE](LICENSE)を参照

Googleの[LangExtract](https://github.com/google/langextract)に基づいています。

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/langextract-web&type=Date)](https://star-history.com/#neosun100/langextract-web)

## 📱 フォローする

![WeChat](https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png)
