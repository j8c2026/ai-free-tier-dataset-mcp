# 用途：Glama 构建评分与容器运行（stdio MCP 服务端，零依赖）
# 输入：dataset_mcp.py + pricing.json 快照；输出：启动即进入 MCP stdio 服务
FROM python:3.12-slim
WORKDIR /app
COPY dataset_mcp.py pricing.json ./
CMD ["python3", "dataset_mcp.py"]
