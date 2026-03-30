# TradingAgents MCP Server - 部署指南

## 1. 概述

本文档介绍 TradingAgents MCP Server 的部署方式，包括本地开发部署、生产环境部署和发布到 PyPI。

## 2. 环境要求

### 2.1 系统要求

- Python >= 3.10
- pip >= 21.0
- 内存 >= 4GB (推荐 8GB)
- 磁盘 >= 1GB 可用空间

### 2.2 依赖包

```
tradingagents>=0.1.0
mcp>=1.0.0
starlette>=0.27.0
uvicorn>=0.25.0
pydantic>=2.0.0
```

## 3. 安装方式

### 3.1 从 PyPI 安装 (推荐，待发布)

```bash
pip install tradingagents-mcp
```

### 3.2 从 GitHub 安装 (当前可用)

```bash
pip install git+https://github.com/vinceyang/tradingagents-mcp.git
```

### 3.3 本地开发安装

```bash
# 克隆仓库
git clone https://github.com/vinceyang/tradingagents-mcp.git
cd tradingagents-mcp

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"
```

### 3.4 使用 uv 安装 (快速)

```bash
# 安装 uv: https://github.com/astral-sh/uv
uv pip install git+https://github.com/vinceyang/tradingagents-mcp.git
```

### 3.6 配置环境变量

```bash
# 选择 LLM Provider
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# 可选配置
export TRADINGAGENTS_RESULTS_DIR=~/tradingagents_results
```

### 3.7 运行测试

```bash
python -m pytest tests/ -v
```

### 3.8 启动 MCP Server

```bash
python -m tradingagents_mcp.server
```

## 4. 生产部署

### 4.1 使用 pip 安装 (推荐)

```bash
# 方式 1: 从 PyPI 安装 (待发布)
pip install tradingagents-mcp

# 方式 2: 从 GitHub 安装 (当前可用)
pip install git+https://github.com/vinceyang/tradingagents-mcp.git

# 方式 3: 使用 uv
uv pip install git+https://github.com/vinceyang/tradingagents-mcp.git
```

### 4.2 系统服务配置 (Linux)

创建 systemd 服务文件 `/etc/systemd/system/tradingagents-mcp.service`:

```ini
[Unit]
Description=TradingAgents MCP Server
After=network.target

[Service]
Type=simple
User=trading
Environment="TRADINGAGENTS_LLM_PROVIDER=deepseek"
Environment="OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx"
Environment="TRADINGAGENTS_RESULTS_DIR=/var/lib/tradingagents/results"
ExecStart=/usr/local/bin/python -m tradingagents_mcp.server
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务:

```bash
sudo systemctl daemon-reload
sudo systemctl enable tradingagents-mcp
sudo systemctl start tradingagents-mcp
```

### 4.3 Docker 部署

#### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY pyproject.toml .
RUN pip install --no-cache-dir tradingagents-mcp

# 设置环境变量
ENV TRADINGAGENTS_LLM_PROVIDER=deepseek
ENV TRADINGAGENTS_RESULTS_DIR=/app/results

# 创建结果目录
RUN mkdir -p /app/results

# 运行 MCP Server
CMD ["python", "-m", "tradingagents_mcp.server"]
```

#### docker-compose.yml

```yaml
version: '3.8'

services:
  tradingagents-mcp:
    build: .
    environment:
      - TRADINGAGENTS_LLM_PROVIDER=${TRADINGAGENTS_LLM_PROVIDER}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - TRADINGAGENTS_RESULTS_DIR=/app/results
    volumes:
      - ./results:/app/results
    restart: unless-stopped
```

#### 构建和运行

```bash
docker-compose up -d
```

## 5. OpenClaw 配置

### 5.1 添加 MCP Server

```bash
# 方式1: 直接添加
openclaw mcp add tradingagents python -m tradingagents_mcp.server

# 方式2: 使用环境变量文件
openclaw mcp add tradingagents --env-file .env python -m tradingagents_mcp.server
```

### 5.2 环境变量文件 (.env)

```bash
TRADINGAGENTS_LLM_PROVIDER=deepseek
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
TRADINGAGENTS_RESULTS_DIR=~/tradingagents_results
```

### 5.3 验证配置

```bash
openclaw mcp list
# 应显示 tradingagents 在列表中
```

## 6. 发布到 PyPI

### 6.1 准备工作

```bash
# 安装构建工具
pip install build twine

# 更新版本号
# 编辑 src/tradingagents_mcp/__init__.py 和 pyproject.toml
```

### 6.2 构建包

```bash
# 清理旧构建
rm -rf dist/ build/ *.egg-info

# 构建 wheel 和 sdist
python -m build
```

### 6.3 测试上传 (TestPyPI)

```bash
python -m twine upload --repository testpypi dist/*
```

### 6.4 正式上传 (PyPI)

```bash
python -m twine upload dist/*
```

### 6.5 验证安装

```bash
pip install tradingagents-mcp
```

## 7. 监控与日志

### 7.1 日志配置

MCP Server 输出到 stderr，可重定向到日志文件:

```bash
python -m tradingagents_mcp.server 2>&1 | tee /var/log/tradingagents-mcp.log
```

### 7.2 健康检查

```bash
# 检查进程
pgrep -f "tradingagents_mcp.server"

# 检查日志
tail -f /var/log/tradingagents-mcp.log
```

## 8. 故障排除

### 8.1 启动失败

| 症状 | 原因 | 解决 |
|------|------|------|
| ImportError | tradingagents 未安装 | pip install tradingagents |
| Config error | API Key 未设置 | 检查环境变量 |
| Port in use | 端口被占用 | 检查其他 MCP Server |

### 8.2 运行时错误

| 症状 | 原因 | 解决 |
|------|------|------|
| API timeout | 网络问题 | 检查网络连接 |
| Rate limit | API 限制 | 降低请求频率 |
| Memory error | 内存不足 | 增加内存或降低并发 |

## 9. 性能优化

### 9.1 缓存配置

```bash
# 启用数据缓存
export TRADINGAGENTS_CACHE_DIR=~/.cache/tradingagents
```

### 9.2 并发控制

```bash
# 限制并发分析数
export TRADINGAGENTS_MAX_CONCURRENT=2
```

## 10. 安全最佳实践

- API Keys 使用环境变量，不硬编码
- 定期轮换 API Keys
- 使用只读 API Keys 进行数据分析
- 限制服务器访问权限
- 启用日志审计

## 11. 备份与恢复

### 11.1 备份配置

```bash
tar czf tradingagents-backup.tar.gz \
  ~/.tradingagents_results \
  ~/.config/tradingagents
```

### 11.2 恢复配置

```bash
tar xzf tradingagents-backup.tar.gz -C ~
```
