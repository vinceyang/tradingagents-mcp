# TradingAgents MCP Server

MCP Server for TradingAgents - 股票分析与交易决策工具

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

## 支持的 LLM 模型

| Provider | Endpoint | 模型示例 | 说明 |
|----------|----------|----------|------|
| **DeepSeek** | `api.deepseek.com` | deepseek-reasoner | 高性价比推理模型 |
| **Qianwen** | `dashscope.aliyuncs.com` | qwq-32b / qwen-plus | 阿里通义千问 |
| **MiniMax** | `api.minimax.chat` | MiniMax-Text-01 | MiniMax 模型 |
| OpenAI | `api.openai.com` | o4-mini / gpt-4o-mini | 默认 |
| Anthropic | `api.anthropic.com` | claude-sonnet-4 | Claude 模型 |
| Google | `generativelanguage.googleapis.com` | gemini-2.5-pro | Gemini 模型 |
| Ollama | `localhost:11434` | llama3 | 本地模型 |
| OpenRouter | `openrouter.ai` | claude/sonnet-4 | 第三方模型聚合 |

## 安装

### 前置依赖

**重要**: `tradingagents-mcp` 依赖 `tradingagents` 核心包，需要先安装：

```bash
# 安装 tradingagents 核心包
pip install git+https://github.com/vinceyang/tradingagents.git
```

### 方式 1: 从 PyPI 安装 (推荐，待发布)

```bash
pip install tradingagents-mcp
```

### 方式 2: 从 GitHub 安装 (当前可用)

```bash
# 先安装依赖
git clone https://github.com/vinceyang/tradingagents.git
cd tradingagents
pip install -e .

# 再安装 MCP Server
cd ..
pip install git+https://github.com/vinceyang/tradingagents-mcp.git
```

### 方式 3: 本地安装 (开发模式)

```bash
git clone https://github.com/vinceyang/tradingagents-mcp.git
cd tradingagents-mcp
pip install -e ".[dev]"
```

## 快速开始

### 1. 选择 LLM Provider

```bash
# DeepSeek (推荐 - 高性价比)
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxx  # DeepSeek API Key
```

### 2. 配置 OpenClaw

```bash
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

### 3. 使用

在 OpenClaw 中：
```
用户: 分析一下苹果股票
→ AI 自动调用 analyze_stock_full(ticker="AAPL")
→ 返回决策、置信度、关键发现、报告文件
```

## 文档

- [快速开始指南](docs/usage/QUICKSTART.md)
- [使用指南](docs/usage/GUIDE.md)
- [工具详解](docs/usage/TOOLS.md)
- [API 文档](docs/api/API.md)
- [架构设计](docs/architecture/DESIGN.md)
- [部署指南](docs/deployment/DEPLOY.md)

## 配置

### LLM Provider (必需)

```bash
# DeepSeek (推荐)
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxx

# 阿里千问
export TRADINGAGENTS_LLM_PROVIDER=qianwen
export OPENAI_API_KEY=sk-xxxx

# MiniMax
export TRADINGAGENTS_LLM_PROVIDER=minimax
export OPENAI_API_KEY=xxxx

# OpenAI (默认)
export TRADINGAGENTS_LLM_PROVIDER=openai
export OPENAI_API_KEY=sk-xxxx

# Anthropic
export TRADINGAGENTS_LLM_PROVIDER=anthropic
export ANTHROPIC_API_KEY=sk-ant-xxxx

# Google
export TRADINGAGENTS_LLM_PROVIDER=google
export GOOGLE_API_KEY=xxxx
```

### 可选配置

```bash
# 自定义后端
export TRADINGAGENTS_BACKEND_URL=https://your-endpoint.com/v1

# 自定义模型
export TRADINGAGENTS_DEEP_MODEL=your-deep-model
export TRADINGAGENTS_QUICK_MODEL=your-quick-model

# 数据源
export FINNHUB_API_KEY=your_finnhub_key

# 在线/离线模式
export TRADINGAGENTS_ONLINE=true
```

## 工具列表

### Layer 3: 完整流程
- `analyze_stock_full` - 完整股票分析 (推荐)

### Layer 2: 阶段性工具
- `run_analyst_team` - 运行分析师团队
- `run_research_debate` - 运行研究辩论
- `run_trading` - 运行交易员
- `run_risk_debate` - 运行风险管理辩论

### Layer 1: 原子工具
- `get_market_data` - 获取市场数据
- `get_stock_news` - 获取股票新闻
- `get_technical_indicators` - 获取技术指标 (RSI/MACD/BOLL/...)
- `get_sentiment_data` - 获取情绪数据
- `get_fundamentals` - 获取基本面数据
- `get_news_research` - 新闻搜索
- `get_company_info` - 获取公司信息
- `get_news_research` - 搜索新闻

## 许可证

Apache-2.0
