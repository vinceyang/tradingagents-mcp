# TradingAgents MCP Server 文档

欢迎来到 TradingAgents MCP Server 文档中心。

## 文档导航

### 快速开始
- [快速开始指南](usage/QUICKSTART.md) - 5 分钟上手
- [使用指南](usage/GUIDE.md) - 详细使用说明
- [工具详解](usage/TOOLS.md) - 所有工具详细介绍
- [Skill 安装指南](usage/SKILL_INSTALL.md) - OpenClaw/Claude Code 安装方法

### 架构设计
- [设计文档](architecture/DESIGN.md) - 系统架构和设计决策

### API 文档
- [API 参考](api/API.md) - 完整的 API 接口文档

### 部署运维
- [部署指南](deployment/DEPLOY.md) - 各种部署方式

## 项目概述

TradingAgents MCP Server 是一个将 TradingAgents 多 Agent 股票分析框架封装为 MCP (Model Context Protocol) 服务的项目。

### 核心特性

- **12 个工具**: 分层设计满足不同场景
- **多 LLM 支持**: DeepSeek、千问、MiniMax、OpenAI、Anthropic、Google
- **开箱即用**: 环境变量配置，无需代码修改
- **独立部署**: 可独立安装运行

### 支持的 LLM Provider

| Provider | 配置值 | 特点 |
|----------|--------|------|
| DeepSeek | `deepseek` | 高性价比推理模型 |
| 千问 | `qianwen` | 阿里通义千问 |
| MiniMax | `minimax` | MiniMax 模型 |
| OpenAI | `openai` | GPT-4o/o 系列 |
| Anthropic | `anthropic` | Claude 系列 |
| Google | `google` | Gemini 系列 |

## 快速示例

```bash
# 1. 安装
pip install tradingagents-mcp

# 2. 配置 (以 DeepSeek 为例)
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# 3. 添加到 OpenClaw
openclaw mcp add tradingagents python -m tradingagents_mcp.server

# 4. 使用
# 在 OpenClaw 中: "分析一下苹果股票"
# → 自动调用 analyze_stock_full(ticker="AAPL")
```

## 工具层次

```
Layer 3: analyze_stock_full
    ↓ 一键完整分析
Layer 2: run_analyst_team, run_research_debate, run_trading, run_risk_debate
    ↓ 分阶段分析
Layer 1: get_market_data, get_stock_news, get_technical_indicators, ...
    ↓ 原子数据获取
```

## 贡献

欢迎提交 Issue 和 PR。

## 许可证

Apache-2.0
