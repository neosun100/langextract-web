# LangExtract All-in-One Docker Image
# UI + API + MCP 三模式支持
FROM python:3.11-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制项目文件
COPY pyproject.toml README.md ./
COPY langextract/ ./langextract/

# 安装 Python 依赖
RUN pip install --no-cache-dir -e . && \
    pip install --no-cache-dir \
    flask>=3.0.0 \
    flask-cors>=4.0.0 \
    flasgger>=0.9.7 \
    gunicorn>=21.0.0 \
    fastmcp>=0.1.0

# 复制服务文件
COPY app.py mcp_server.py ./
COPY static/ ./static/
COPY templates/ ./templates/

# 创建临时目录
RUN mkdir -p /tmp/langextract

ENV PYTHONUNBUFFERED=1
ENV PORT=8600

EXPOSE 8600

CMD ["gunicorn", "-b", "0.0.0.0:8600", "-w", "2", "--timeout", "300", "app:app"]
