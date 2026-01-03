# LangExtract MCP 使用指南

## 概述

LangExtract 提供 MCP (Model Context Protocol) 接口，允许 AI 助手直接调用文本信息提取功能。

## 配置方法

### 方式一：Docker 容器内运行

```json
{
  "mcpServers": {
    "langextract": {
      "command": "docker",
      "args": ["exec", "-i", "langextract", "python", "mcp_server.py"],
      "env": {
        "LANGEXTRACT_API_KEY": "your-api-key"
      }
    }
  }
}
```

### 方式二：本地 Python 运行

```json
{
  "mcpServers": {
    "langextract": {
      "command": "python",
      "args": ["/path/to/langextract/mcp_server.py"],
      "env": {
        "LANGEXTRACT_API_KEY": "your-api-key"
      }
    }
  }
}
```

## 可用工具

### 1. extract_text

从文本中提取结构化信息。

**参数：**
| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| text | string | ✅ | - | 待提取的文本或URL |
| prompt | string | ✅ | - | 提取指令描述 |
| examples | list | ✅ | - | 示例数据 |
| model_id | string | ❌ | gemini-2.5-flash | 模型ID |
| api_key | string | ❌ | 环境变量 | API Key |
| max_char_buffer | int | ❌ | 1000 | 每次推理最大字符数 |
| extraction_passes | int | ❌ | 1 | 提取轮数 |
| max_workers | int | ❌ | 10 | 并行线程数 |

**示例：**
```python
result = await mcp.call_tool("extract_text", {
    "text": "Lady Juliet gazed at the stars, her heart aching for Romeo.",
    "prompt": "Extract characters and emotions",
    "examples": [{
        "text": "ROMEO spoke softly",
        "extractions": [
            {"extraction_class": "character", "extraction_text": "ROMEO"}
        ]
    }]
})
```

### 2. extract_from_url

从 URL 下载文本并提取（适合长文档）。

**参数：** 与 extract_text 相同，但 `text` 参数改为 `url`。

**示例：**
```python
result = await mcp.call_tool("extract_from_url", {
    "url": "https://www.gutenberg.org/files/1513/1513-0.txt",
    "prompt": "Extract characters and relationships",
    "examples": [...],
    "extraction_passes": 3,
    "max_workers": 20
})
```

### 3. list_models

获取支持的模型列表。

```python
models = await mcp.call_tool("list_models", {})
```

### 4. get_example_prompt

获取示例配置，快速上手。

```python
example = await mcp.call_tool("get_example_prompt", {})
# 返回可直接使用的 prompt、examples 和 sample_text
```

## 与 API 的区别

| 特性 | MCP | REST API |
|------|-----|----------|
| 调用方式 | AI 助手直接调用 | HTTP 请求 |
| 适用场景 | 自动化工作流 | Web 应用集成 |
| 认证 | 环境变量 | 请求参数或环境变量 |
| 响应格式 | Python dict | JSON |

## 支持的模型

- **Google Gemini**: `gemini-2.5-flash` (推荐), `gemini-2.5-pro`
- **OpenAI**: `gpt-4o`, `gpt-4o-mini`
- **Ollama (本地)**: `gemma2:2b`, `llama3.2:3b`, `mistral:7b`

## 错误处理

所有工具返回统一格式：

```python
# 成功
{"status": "success", "extractions": [...], "count": 5}

# 失败
{"status": "error", "error": "错误信息"}
```
