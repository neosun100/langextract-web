"""LangExtract Web Service - 完整版 UI + API"""
import os
import json
import uuid
import requests
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flasgger import Swagger
import langextract as lx

app = Flask(__name__)
CORS(app)

swagger_config = {
    "headers": [],
    "specs": [{"endpoint": "apispec", "route": "/apispec.json"}],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs"
}
swagger = Swagger(app, config=swagger_config, template={
    "info": {
        "title": "LangExtract API",
        "description": """
## 什么是 LangExtract？

LangExtract 是 Google 开源的**结构化信息提取库**，使用 LLM 从非结构化文本中提取结构化数据。

### 核心能力
- **精确源文定位**: 每个提取结果映射回原文精确位置，支持高亮可视化
- **Few-shot 学习**: 只需几个示例即可定义提取任务，无需微调
- **长文档优化**: 分块处理 + 多轮提取，解决"大海捞针"问题
- **多模型支持**: Gemini、OpenAI、Claude、Ollama 本地模型

### 典型应用
- 临床报告信息提取（药物、剂量、症状）
- 文学作品分析（人物、情感、关系）
- 合同/法律文档结构化
- 任意领域的实体关系抽取
        """,
        "version": "1.2.0"
    }
})

UPLOAD_DIR = "/tmp/langextract"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def fetch_url_content(url: str) -> str:
    """从 URL 获取文本内容"""
    headers = {"User-Agent": "Mozilla/5.0 (compatible; LangExtract/1.0)"}
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    
    content_type = resp.headers.get("content-type", "")
    if "text/html" in content_type:
        from html.parser import HTMLParser
        class TextExtractor(HTMLParser):
            def __init__(self):
                super().__init__()
                self.text = []
                self.skip = False
            def handle_starttag(self, tag, attrs):
                if tag in ('script', 'style', 'nav', 'footer', 'header'):
                    self.skip = True
            def handle_endtag(self, tag):
                if tag in ('script', 'style', 'nav', 'footer', 'header'):
                    self.skip = False
            def handle_data(self, data):
                if not self.skip and data.strip():
                    self.text.append(data.strip())
        parser = TextExtractor()
        parser.feed(resp.text)
        return "\n".join(parser.text)
    return resp.text


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/health")
def health():
    """健康检查
    ---
    tags: [System]
    responses:
      200:
        description: 服务正常
    """
    return jsonify({"status": "healthy", "version": "1.2.0"})


@app.route("/api/fetch-url", methods=["POST"])
def api_fetch_url():
    """从 URL 获取文本内容
    ---
    tags: [Utility]
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [url]
          properties:
            url:
              type: string
              description: 要获取的 URL
    responses:
      200:
        description: 获取成功
    """
    try:
        data = request.get_json()
        url = data.get("url")
        if not url:
            return jsonify({"error": "URL is required"}), 400
        content = fetch_url_content(url)
        return jsonify({"status": "success", "content": content, "length": len(content)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/upload", methods=["POST"])
def api_upload():
    """上传文件获取文本内容
    ---
    tags: [Utility]
    consumes:
      - multipart/form-data
    parameters:
      - in: formData
        name: file
        type: file
        required: true
        description: 文本文件 (.txt, .md, .html, .json)
    responses:
      200:
        description: 上传成功
    """
    try:
        if "file" not in request.files:
            return jsonify({"error": "No file provided"}), 400
        file = request.files["file"]
        content = file.read().decode("utf-8", errors="ignore")
        return jsonify({"status": "success", "content": content, "filename": file.filename, "length": len(content)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/extract", methods=["POST"])
def api_extract():
    """结构化信息提取 (完整参数版)
    
    从文本中提取结构化信息，支持所有 LangExtract 核心参数。
    ---
    tags: [Extraction]
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [text, prompt, examples]
          properties:
            text:
              type: string
              description: 待提取的文本内容或 URL
            prompt:
              type: string
              description: 提取指令描述，定义要提取什么
            examples:
              type: array
              description: Few-shot 示例，指导模型如何提取
              items:
                type: object
                properties:
                  text:
                    type: string
                    description: 示例文本
                  extractions:
                    type: array
                    description: 该文本的提取结果示例
            model_id:
              type: string
              default: gemini-2.5-flash
              description: 模型ID (gemini-2.5-flash/pro, gpt-4o, claude-3-5-sonnet, 或 LiteLLM 格式)
            api_key:
              type: string
              description: API Key (留空使用环境变量)
            base_url:
              type: string
              description: 自定义 API 端点 (LiteLLM/OpenAI 兼容)
            max_char_buffer:
              type: integer
              default: 1000
              description: 每次推理的最大字符数。较小值增加 API 调用次数但提高准确性
            extraction_passes:
              type: integer
              default: 1
              description: 提取轮数。多轮可提高召回率，但增加 API 成本
            max_workers:
              type: integer
              default: 10
              description: 并行工作线程数，加速处理但不增加 token 成本
            batch_length:
              type: integer
              default: 10
              description: 每批处理的文本块数。batch_length >= max_workers 时并行效率最高
            temperature:
              type: number
              default: 0.0
              description: 采样温度。0=确定性输出，越高越随机
            fence_output:
              type: boolean
              default: true
              description: 是否使用代码块包裹输出 (```json)
            use_schema_constraints:
              type: boolean
              default: true
              description: 是否使用 schema 约束 (Gemini 支持结构化输出)
            additional_context:
              type: string
              description: 附加上下文，会添加到提示词中
            context_window_chars:
              type: integer
              description: 跨块上下文字符数，帮助解决指代消解问题
            enable_fuzzy_alignment:
              type: boolean
              default: true
              description: 启用模糊匹配，提高召回但可能降低精度
            fuzzy_alignment_threshold:
              type: number
              default: 0.75
              description: 模糊匹配阈值 (0.0-1.0)
            debug:
              type: boolean
              default: false
              description: 启用调试日志
    responses:
      200:
        description: 提取成功
        schema:
          type: object
          properties:
            status:
              type: string
            extractions:
              type: array
            count:
              type: integer
            model:
              type: string
      400:
        description: 参数错误
      500:
        description: 服务器错误
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        text = data.get("text")
        prompt = data.get("prompt")
        examples_data = data.get("examples", [])

        if not text or not prompt or not examples_data:
            return jsonify({"error": "Missing required fields: text, prompt, examples"}), 400

        # 构建 examples
        examples = []
        for ex in examples_data:
            extractions = [
                lx.data.Extraction(
                    extraction_class=e.get("extraction_class", "entity"),
                    extraction_text=e.get("extraction_text", ""),
                    attributes=e.get("attributes", {})
                ) for e in ex.get("extractions", [])
            ]
            examples.append(lx.data.ExampleData(text=ex.get("text", ""), extractions=extractions))

        # 获取所有参数
        model_id = data.get("model_id", "gemini-2.5-flash")
        api_key = data.get("api_key") or os.environ.get("LANGEXTRACT_API_KEY") or os.environ.get("OPENAI_API_KEY")
        base_url = data.get("base_url")
        
        params = {
            "text_or_documents": text,
            "prompt_description": prompt,
            "examples": examples,
            "model_id": model_id,
            "max_char_buffer": data.get("max_char_buffer", 1000),
            "extraction_passes": data.get("extraction_passes", 1),
            "max_workers": data.get("max_workers", 10),
            "batch_length": data.get("batch_length", 10),
            "show_progress": False,
            "debug": data.get("debug", False),
        }
        
        # 可选参数
        if data.get("temperature") is not None:
            params["temperature"] = data["temperature"]
        if data.get("fence_output") is not None:
            params["fence_output"] = data["fence_output"]
        if data.get("use_schema_constraints") is not None:
            params["use_schema_constraints"] = data["use_schema_constraints"]
        if data.get("additional_context"):
            params["additional_context"] = data["additional_context"]
        if data.get("context_window_chars"):
            params["context_window_chars"] = data["context_window_chars"]
        if api_key:
            params["api_key"] = api_key
        if base_url:
            params["model_url"] = base_url
            
        # resolver 参数
        resolver_params = {}
        if data.get("enable_fuzzy_alignment") is not None:
            resolver_params["enable_fuzzy_alignment"] = data["enable_fuzzy_alignment"]
        if data.get("fuzzy_alignment_threshold") is not None:
            resolver_params["fuzzy_alignment_threshold"] = data["fuzzy_alignment_threshold"]
        if resolver_params:
            params["resolver_params"] = resolver_params
            
        # Ollama 本地模型自动配置
        if model_id.startswith(("gemma", "llama", "mistral", "qwen")) and not base_url:
            params["model_url"] = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
            params["fence_output"] = False
            params["use_schema_constraints"] = False

        result = lx.extract(**params)

        # 转换结果
        extractions = []
        if hasattr(result, "extractions"):
            for ext in result.extractions:
                extractions.append({
                    "extraction_class": ext.extraction_class,
                    "extraction_text": ext.extraction_text,
                    "attributes": ext.attributes,
                    "start_index": getattr(ext, "start_index", None),
                    "end_index": getattr(ext, "end_index", None)
                })

        return jsonify({
            "status": "success",
            "extractions": extractions,
            "count": len(extractions),
            "model": model_id,
            "text_length": len(text)
        })

    except Exception as e:
        import traceback
        return jsonify({"error": str(e), "traceback": traceback.format_exc()}), 500


@app.route("/api/visualize", methods=["POST"])
def api_visualize():
    """生成交互式可视化 HTML
    
    将提取结果生成可交互的 HTML 可视化，支持高亮显示提取实体在原文中的位置。
    ---
    tags: [Visualization]
    parameters:
      - in: body
        name: body
        schema:
          type: object
          required: [text, extractions]
          properties:
            text:
              type: string
              description: 原始文本
            extractions:
              type: array
              description: 提取结果
    responses:
      200:
        description: HTML 内容
    """
    try:
        data = request.get_json()
        extractions = data.get("extractions", [])
        text = data.get("text", "")

        task_id = str(uuid.uuid4())[:8]
        jsonl_path = os.path.join(UPLOAD_DIR, f"{task_id}.jsonl")
        
        doc = {"text": text, "extractions": extractions}
        with open(jsonl_path, "w") as f:
            f.write(json.dumps(doc) + "\n")

        html_content = lx.visualize(jsonl_path)
        if hasattr(html_content, "data"):
            html_content = html_content.data

        return jsonify({"status": "success", "html": html_content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/models")
def api_models():
    """获取支持的模型列表
    ---
    tags: [System]
    responses:
      200:
        description: 模型列表及说明
    """
    models = [
        {"id": "gemini-2.5-flash", "name": "Gemini 2.5 Flash", "provider": "google", "recommended": True, 
         "description": "推荐默认，速度快成本低，支持结构化输出"},
        {"id": "gemini-2.5-pro", "name": "Gemini 2.5 Pro", "provider": "google",
         "description": "复杂任务首选，推理能力强"},
        {"id": "gpt-4o", "name": "GPT-4o", "provider": "openai",
         "description": "OpenAI 旗舰模型"},
        {"id": "gpt-4o-mini", "name": "GPT-4o Mini", "provider": "openai",
         "description": "OpenAI 轻量版，性价比高"},
        {"id": "claude-3-5-sonnet-20241022", "name": "Claude 3.5 Sonnet", "provider": "anthropic",
         "description": "Anthropic 旗舰模型"},
        {"id": "gemma2:2b", "name": "Gemma2 2B", "provider": "ollama",
         "description": "本地模型，需要 Ollama"},
        {"id": "llama3.2:3b", "name": "Llama 3.2 3B", "provider": "ollama",
         "description": "本地模型，需要 Ollama"},
        {"id": "custom", "name": "自定义模型", "provider": "custom",
         "description": "支持 LiteLLM 格式: provider/model-name"},
    ]
    return jsonify({"models": models})


@app.route("/api/params")
def api_params():
    """获取所有可用参数说明
    ---
    tags: [System]
    responses:
      200:
        description: 参数说明
    """
    params = {
        "core": {
            "text": "待提取的文本内容或 URL",
            "prompt": "提取指令，定义要提取什么类型的信息",
            "examples": "Few-shot 示例，指导模型如何提取"
        },
        "model": {
            "model_id": "模型标识符",
            "api_key": "API 密钥",
            "base_url": "自定义 API 端点 (LiteLLM 兼容)"
        },
        "extraction": {
            "max_char_buffer": "每次推理的字符数 (默认 1000)，较小值提高准确性但增加调用次数",
            "extraction_passes": "提取轮数 (默认 1)，多轮提高召回率但增加成本",
            "max_workers": "并行线程数 (默认 10)，加速处理不增加 token 成本",
            "batch_length": "每批处理块数 (默认 10)，>= max_workers 时效率最高",
            "context_window_chars": "跨块上下文字符数，帮助解决指代消解"
        },
        "generation": {
            "temperature": "采样温度 (默认 0)，0=确定性，越高越随机",
            "fence_output": "使用代码块包裹输出 (默认 true)",
            "use_schema_constraints": "使用 schema 约束 (默认 true，Gemini 支持)"
        },
        "alignment": {
            "enable_fuzzy_alignment": "启用模糊匹配 (默认 true)",
            "fuzzy_alignment_threshold": "模糊匹配阈值 (默认 0.75)"
        },
        "other": {
            "additional_context": "附加上下文信息",
            "debug": "启用调试日志"
        }
    }
    return jsonify(params)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8600))
    app.run(host="0.0.0.0", port=port, debug=False)
