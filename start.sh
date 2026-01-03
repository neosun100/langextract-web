#!/bin/bash
# LangExtract 一键启动脚本

set -e

cd "$(dirname "$0")"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}🚀 LangExtract 启动脚本${NC}"
echo "================================"

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker 未安装${NC}"
    exit 1
fi

# 加载环境变量
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# 设置默认端口
PORT=${PORT:-8600}

# 检查端口是否被占用
if ss -tlnp 2>/dev/null | grep -q ":${PORT} "; then
    echo -e "${YELLOW}⚠️  端口 ${PORT} 已被占用，尝试使用其他端口...${NC}"
    for p in 8601 8602 8603 8604 8605; do
        if ! ss -tlnp 2>/dev/null | grep -q ":${p} "; then
            PORT=$p
            break
        fi
    done
fi

export PORT

echo -e "${GREEN}📦 构建 Docker 镜像...${NC}"
docker compose build

echo -e "${GREEN}🔄 启动服务...${NC}"
docker compose up -d

# 等待服务启动
echo -n "等待服务启动"
for i in {1..30}; do
    if curl -s "http://localhost:${PORT}/health" > /dev/null 2>&1; then
        echo ""
        break
    fi
    echo -n "."
    sleep 1
done

echo ""
echo "================================"
echo -e "${GREEN}✅ LangExtract 已启动${NC}"
echo ""
echo -e "🌐 UI 界面:     http://0.0.0.0:${PORT}"
echo -e "📚 API 文档:    http://0.0.0.0:${PORT}/docs"
echo -e "🔧 健康检查:    http://0.0.0.0:${PORT}/health"
echo ""
echo -e "${YELLOW}MCP 配置:${NC}"
echo '{'
echo '  "mcpServers": {'
echo '    "langextract": {'
echo '      "command": "docker",'
echo '      "args": ["exec", "-i", "langextract", "python", "mcp_server.py"]'
echo '    }'
echo '  }'
echo '}'
echo ""
echo -e "停止服务: ${YELLOW}docker compose down${NC}"
