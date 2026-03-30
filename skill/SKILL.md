---
name: trading-agents
description: >
  Use when user asks about stock analysis, trading decisions,
  financial research, market sentiment, investment recommendations,
  technical analysis, company fundamentals, or stock market trends.
  Examples: "分析一下苹果股票", "帮我看看特斯拉的走势", "哪家公司的基本面最好"
user-invocable: true
metadata:
  openclaw:
    emoji: "📈"
    skillKey: "trading-agents"
    requires:
      bins: ["python", "pip"]
      env:
        - "TRADINGAGENTS_LLM_PROVIDER"
        - "OPENAI_API_KEY"  # or ANTHROPIC_API_KEY / GOOGLE_API_KEY
---

# Trading Agents

股票分析和交易决策助手

## Overview

TradingAgents是一个多Agent股票分析框架，包含：
- **分析师团队**: 市场、技术、新闻、情绪、基本面分析
- **研究团队**: 多空辩论，得出投资结论
- **交易员**: 制定交易计划
- **风险管理**: 评估风险，给出最终决策

## LLM Provider 配置

### 支持的模型厂商

| Provider | 设置 | API Key | 模型 |
|----------|------|---------|------|
| **DeepSeek** | `TRADINGAGENTS_LLM_PROVIDER=deepseek` | `OPENAI_API_KEY` | deepseek-reasoner |
| **千问/Qianwen** | `TRADINGAGENTS_LLM_PROVIDER=qianwen` | `OPENAI_API_KEY` | qwq-32b |
| **MiniMax** | `TRADINGAGENTS_LLM_PROVIDER=minimax` | `OPENAI_API_KEY` | MiniMax-Text-01 |
| OpenAI | `TRADINGAGENTS_LLM_PROVIDER=openai` | `OPENAI_API_KEY` | o4-mini |
| Anthropic | `TRADINGAGENTS_LLM_PROVIDER=anthropic` | `ANTHROPIC_API_KEY` | claude-sonnet-4 |
| Google | `TRADINGAGENTS_LLM_PROVIDER=google` | `GOOGLE_API_KEY` | gemini-2.5-pro |

### 快速开始 - DeepSeek

```bash
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxxxxxxxxxx  # DeepSeek API Key
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

### 快速开始 - 阿里千问

```bash
export TRADINGAGENTS_LLM_PROVIDER=qianwen
export OPENAI_API_KEY=sk-xxxxxxxxxxxx  # 阿里云 API Key (dashscope key)
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

### 快速开始 - MiniMax

```bash
export TRADINGAGENTS_LLM_PROVIDER=minimax
export OPENAI_API_KEY=xxxxxxxxxxxxxxxx  # MiniMax API Key
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

## Setup

### 首次安装

#### 方式 1: 从 PyPI 安装 (推荐，待发布)

```bash
pip install tradingagents-mcp
```

#### 方式 2: 从 GitHub 安装 (当前可用)

```bash
pip install git+https://github.com/vinceyang/tradingagents-mcp.git
```

#### 方式 3: 本地开发安装

```bash
git clone https://github.com/vinceyang/tradingagents-mcp.git
cd tradingagents-mcp
pip install -e ".[dev]"
```

### 配置 LLM Provider

选择并配置 LLM 厂商：

```bash
# DeepSeek (推荐)
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=your_deepseek_key

# 阿里千问
export TRADINGAGENTS_LLM_PROVIDER=qianwen
export OPENAI_API_KEY=your_qianwen_key

# MiniMax
export TRADINGAGENTS_LLM_PROVIDER=minimax
export OPENAI_API_KEY=your_minimax_key

# OpenAI
export TRADINGAGENTS_LLM_PROVIDER=openai
export OPENAI_API_KEY=your_openai_key

# Anthropic
export TRADINGAGENTS_LLM_PROVIDER=anthropic
export ANTHROPIC_API_KEY=your_anthropic_key

# Google
export TRADINGAGENTS_LLM_PROVIDER=google
export GOOGLE_API_KEY=your_google_key
```

### 安装 Skill 到 OpenClaw

#### 方式 A: 使用 MCP Server (推荐)

```bash
# 添加 MCP Server 到 OpenClaw
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

#### 方式 B: 使用 Skill 文件

```bash
# 1. 复制 skill 文件到 OpenClaw skills 目录
cp skill/SKILL.md ~/.config/openclaw/skills/trading-agents.md

# 2. 编辑 skill 文件，更新路径配置
# 修改其中的命令路径为你的安装路径

# 3. 重启 OpenClaw
openclaw restart
```

#### 方式 C: 手动注册

在 `~/.config/openclaw/config.yaml` 中添加：

```yaml
skills:
  - name: trading-agents
    path: /path/to/tradingagents-mcp/skill/SKILL.md

mcp_servers:
  - name: tradingagents
    command: python -m tradingagents_mcp.server
    env:
      TRADINGAGENTS_LLM_PROVIDER: deepseek
      OPENAI_API_KEY: ${OPENAI_API_KEY}
```

### 验证安装

```bash
# 测试 MCP Server
python -m tradingagents_mcp.server

# 验证 Skill 已加载
openclaw skill list
# 应显示 trading-agents
```

### 完整安装示例

**DeepSeek + OpenClaw 完整安装:**

```bash
# 1. 安装包
pip install git+https://github.com/vinceyang/tradingagents-mcp.git

# 2. 配置环境变量
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# 3. 添加 MCP Server
openclaw mcp add tradingagents python -m tradingagents_mcp.server

# 4. 验证
openclaw mcp list
# 应显示: tradingagents
```

## 使用场景

### 场景1: 快速完整分析 (推荐)

当用户想要完整分析一只股票时：

```
用户: "分析一下苹果股票"
```

→ 调用 `analyze_stock_full(ticker="AAPL")`

→ 返回包含以下内容的JSON：
- `summary`: 简要总结
- `decision`: BUY/SELL/HOLD
- `confidence`: confidence level
- `key_points`: 关键发现
- `report_file`: 完整报告文件路径

→ 解读结果给用户：
1. 总结关键发现
2. 解释决策理由
3. 指出需要注意的风险
4. 提供后续建议

### 场景2: 分步调试

当用户想要分步执行或查看中间结果时：

```
用户: "先做技术分析"
```
→ 调用 `run_analyst_team(analysts=["market"])`

```
用户: "基于技术分析做研究"
```
→ 调用 `run_research_debate(analyst_reports=...)`

```
用户: "最后做风险管理"
```
→ 调用 `run_risk_debate(trader_plan=...)`

### 场景3: 单一数据查询

当用户只想获取特定数据时：

```
用户: "查看AAPL的技术指标"
```
→ 调用 `get_technical_indicators(ticker="AAPL", indicator="RSI")`

```
用户: "看看最近的新闻"
```
→ 调用 `get_stock_news(ticker="AAPL")`

## 工具参考

### Layer 3: 完整流程

| 工具 | 说明 | 返回 |
|------|------|------|
| `analyze_stock_full` | 完整分析流程 | 决策 + 报告 |

### Layer 2: 阶段性工具

| 工具 | 说明 |
|------|------|
| `run_analyst_team` | 运行分析师团队 |
| `run_research_debate` | 运行多空辩论 |
| `run_trading` | 生成交易计划 |
| `run_risk_debate` | 风险管理辩论 |

### Layer 1: 数据工具

| 工具 | 说明 |
|------|------|
| `get_market_data` | 市场数据 |
| `get_stock_news` | 股票新闻 |
| `get_technical_indicators` | 技术指标 |
| `get_sentiment_data` | 情绪数据 |
| `get_fundamentals` | 基本面数据 |
| `get_news_research` | 新闻搜索 |

## 结果解读指南

当MCP返回分析结果时，帮助用户理解：

1. **决策解释**
   - BUY: 建议买入，说明理由
   - SELL: 建议卖出，说明理由
   - HOLD: 建议观望，说明原因

2. **置信度**
   - high: 多个指标一致，置信度高
   - medium: 信号混杂，需要谨慎
   - low: 数据不足或信号矛盾

3. **风险提示**
   - 指出需要注意的风险因素
   - 建议仓位大小
   - 提示止损位

4. **后续建议**
   - 建议关注的指标
   - 建议的下次分析时间
   - 补充信息需求

## 注意事项

1. **投资风险**: 分析结果仅供参考，不构成实际投资建议
2. **数据局限**: 分析结果受数据质量和API限制
3. **模型能力**: LLM分析能力有限，建议结合专业判断
4. **市场变化**: 股市有风险，投资需谨慎

## 故障排除

### API Key未设置

```
错误: FINNHUB_API_KEY is required
解决: export FINNHUB_API_KEY=your_key
```

### 安装失败

```bash
# 确保Python版本 >= 3.10
python --version

# 使用pip安装
pip install --upgrade pip

# 方式1: 从GitHub安装
pip install git+https://github.com/vinceyang/tradingagents-mcp.git

# 方式2: 本地安装
git clone https://github.com/vinceyang/tradingagents-mcp.git
cd tradingagents-mcp
pip install -e ".[dev]"
```

### MCP Server不响应

```bash
# 重启OpenClaw
# 或手动启动测试
python -m tradingagents_mcp.server
```
