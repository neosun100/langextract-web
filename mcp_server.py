"""LangExtract MCP Server - Model Context Protocol 接口"""
import os
import json
from typing import Optional
from fastmcp import FastMCP

import langextract as lx

mcp = FastMCP("langextract")


@mcp.tool()
def extract_text(
    text: str,
    prompt: str,
    examples: list[dict],
    model_id: str = "gemini-2.5-flash",
    api_key: Optional[str] = None,
    max_char_buffer: int = 1000,
    extraction_passes: int = 1,
    max_workers: int = 10
) -> dict:
    """
    从文本中提取结构化信息
    
    Args:
        text: 待提取的文本内容或URL
        prompt: 提取指令描述
        examples: 示例数据列表，每个示例包含 text 和 extractions
        model_id: 模型ID (gemini-2.5-flash, gpt-4o, gemma2:2b 等)
        api_key: API Key (可选，优先使用环境变量)
        max_char_buffer: 每次推理的最大字符数
        extraction_passes: 提取轮数，增加可提高召回率
        max_workers: 并行工作线程数
    
    Returns:
        包含 status 和 extractions 的字典
    
    Example:
        >>> extract_text(
        ...     text="Lady Juliet gazed at the stars",
        ...     prompt="Extract characters and emotions",
        ...     examples=[{
        ...         "text": "ROMEO spoke softly",
        ...         "extractions": [{"extraction_class": "character", "extraction_text": "ROMEO"}]
        ...     }]
        ... )
    """
    try:
        # 构建 examples
        lx_examples = []
        for ex in examples:
            extractions = [
                lx.data.Extraction(
                    extraction_class=e.get("extraction_class", "entity"),
                    extraction_text=e.get("extraction_text", ""),
                    attributes=e.get("attributes", {})
                ) for e in ex.get("extractions", [])
            ]
            lx_examples.append(lx.data.ExampleData(text=ex.get("text", ""), extractions=extractions))

        # 获取 API Key
        key = api_key or os.environ.get("LANGEXTRACT_API_KEY") or os.environ.get("OPENAI_API_KEY")
        
        params = {
            "text_or_documents": text,
            "prompt_description": prompt,
            "examples": lx_examples,
            "model_id": model_id,
            "max_char_buffer": max_char_buffer,
            "extraction_passes": extraction_passes,
            "max_workers": max_workers,
            "show_progress": False
        }
        
        if key:
            params["api_key"] = key
            
        # Ollama 模型配置
        if model_id.startswith(("gemma", "llama", "mistral", "qwen")):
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

        return {"status": "success", "extractions": extractions, "count": len(extractions)}

    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def extract_from_url(
    url: str,
    prompt: str,
    examples: list[dict],
    model_id: str = "gemini-2.5-flash",
    api_key: Optional[str] = None,
    max_char_buffer: int = 1000,
    extraction_passes: int = 3,
    max_workers: int = 20
) -> dict:
    """
    从URL下载文本并提取结构化信息（适合长文档）
    
    Args:
        url: 文本URL (如 Project Gutenberg 链接)
        prompt: 提取指令描述
        examples: 示例数据列表
        model_id: 模型ID
        api_key: API Key (可选)
        max_char_buffer: 每次推理的最大字符数
        extraction_passes: 提取轮数 (长文档建议3)
        max_workers: 并行工作线程数 (长文档建议20)
    
    Returns:
        包含 status 和 extractions 的字典
    """
    return extract_text(
        text=url,
        prompt=prompt,
        examples=examples,
        model_id=model_id,
        api_key=api_key,
        max_char_buffer=max_char_buffer,
        extraction_passes=extraction_passes,
        max_workers=max_workers
    )


@mcp.tool()
def list_models() -> dict:
    """
    获取支持的模型列表
    
    Returns:
        包含可用模型信息的字典
    """
    return {
        "models": [
            {"id": "gemini-2.5-flash", "provider": "google", "description": "推荐，速度快成本低"},
            {"id": "gemini-2.5-pro", "provider": "google", "description": "复杂任务，推理能力强"},
            {"id": "gpt-4o", "provider": "openai", "description": "OpenAI 旗舰模型"},
            {"id": "gpt-4o-mini", "provider": "openai", "description": "OpenAI 轻量模型"},
            {"id": "gemma2:2b", "provider": "ollama", "description": "本地模型，需要 Ollama"},
            {"id": "llama3.2:3b", "provider": "ollama", "description": "本地模型，需要 Ollama"},
        ]
    }


@mcp.tool()
def get_example_prompt() -> dict:
    """
    获取示例提取任务配置
    
    Returns:
        包含示例 prompt 和 examples 的字典，可直接用于 extract_text
    """
    return {
        "prompt": "Extract characters, emotions, and relationships in order of appearance. Use exact text for extractions.",
        "examples": [{
            "text": "ROMEO. But soft! What light through yonder window breaks? It is the east, and Juliet is the sun.",
            "extractions": [
                {"extraction_class": "character", "extraction_text": "ROMEO", "attributes": {"emotional_state": "wonder"}},
                {"extraction_class": "emotion", "extraction_text": "But soft!", "attributes": {"feeling": "gentle awe"}},
                {"extraction_class": "relationship", "extraction_text": "Juliet is the sun", "attributes": {"type": "metaphor"}}
            ]
        }],
        "sample_text": "Lady Juliet gazed longingly at the stars, her heart aching for Romeo."
    }


if __name__ == "__main__":
    mcp.run()
