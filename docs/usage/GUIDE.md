# TradingAgents MCP Server - 使用指南

## 1. 概述

本文档详细介绍 TradingAgents MCP Server 的使用方法，包括配置选项、工具使用场景和最佳实践。

## 2. 配置详解

### 2.1 环境变量总览

| 变量 | 必需 | 默认值 | 说明 |
|------|------|--------|------|
| `TRADINGAGENTS_LLM_PROVIDER` | 否 | `openai` | LLM 厂商: deepseek/qianwen/minimax/openai/anthropic/google |
| `OPENAI_API_KEY` | 条件 | - | OpenAI/DeepSeek/千问/MiniMax 的 API Key |
| `ANTHROPIC_API_KEY` | 条件 | - | Anthropic API Key |
| `GOOGLE_API_KEY` | 条件 | - | Google API Key |
| `TRADINGAGENTS_ONLINE` | 否 | `true` | 在线/离线模式 |
| `TRADINGAGENTS_RESULTS_DIR` | 否 | `~/tradingagents_results` | 报告保存目录 |
| `TRADINGAGENTS_BACKEND_URL` | 否 | - | 自定义 API 端点 |
| `TRADINGAGENTS_DEEP_MODEL` | 否 | - | 深度思考模型 |
| `TRADINGAGENTS_QUICK_MODEL` | 否 | - | 快速思考模型 |

### 2.2 Provider 配置矩阵

| Provider | 设置值 | 所需 API Key | 默认 Deep Model | 默认 Quick Model |
|----------|--------|--------------|-----------------|------------------|
| DeepSeek | `deepseek` | `OPENAI_API_KEY` | deepseek-reasoner | deepseek-chat |
| 千问 | `qianwen` | `OPENAI_API_KEY` | qwq-32b | qwen-plus |
| MiniMax | `minimax` | `OPENAI_API_KEY` | MiniMax-Text-01 | MiniMax-Text-01 |
| OpenAI | `openai` | `OPENAI_API_KEY` | o4-mini | gpt-4o-mini |
| Anthropic | `anthropic` | `ANTHROPIC_API_KEY` | claude-sonnet-4 | claude-haiku-4 |
| Google | `google` | `GOOGLE_API_KEY` | gemini-2.5-pro | gemini-2.0-flash |
| Ollama | `ollama` | - | llama3 | llama3 |
| OpenRouter | `openrouter` | `OPENAI_API_KEY` | anthropic/sonnet-4 | anthropic/haiku-4 |

### 2.3 配置示例

#### DeepSeek 完整配置

```bash
# 必需
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# 可选 - 自定义模型
export TRADINGAGENTS_DEEP_MODEL=deepseek-reasoner
export TRADINGAGENTS_QUICK_MODEL=deepseek-chat

# 可选 - 输出目录
export TRADINGAGENTS_RESULTS_DIR=~/Documents/trading_reports
```

#### 千问完整配置

```bash
# 必需
export TRADINGAGENTS_LLM_PROVIDER=qianwen
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx  # DashScope Key

# 可选 - 使用更强的模型
export TRADINGAGENTS_DEEP_MODEL=qwen-max
export TRADINGAGENTS_QUICK_MODEL=qwen-turbo
```

## 3. 工具使用场景

### 3.1 场景选择指南

```
用户想要什么？
    │
    ├─→ "分析一下某股票" ────────→ Layer 3: analyze_stock_full
    │
    ├─→ "看看技术指标" ──────────→ Layer 1: get_technical_indicators
    │
    ├─→ "最近有什么新闻" ────────→ Layer 1: get_stock_news
    │
    ├─→ "先做技术分析" ──────────→ Layer 2: run_analyst_team
    │
    └─→ "基于这些报告做研究" ────→ Layer 2: run_research_debate
```

### 3.2 Layer 3 - 完整分析

**适用场景**: 用户想要快速得到完整的股票分析结论

**工具**: `analyze_stock_full`

**参数**:
- `ticker` (必需): 股票代码，如 "AAPL", "TSLA", "NVDA"
- `date` (可选): 分析日期，格式 YYYY-MM-DD，默认今天
- `analysts` (可选): 分析师列表，默认全部 ["market", "news", "social", "fundamentals"]
- `depth` (可选): 分析深度，"shallow"/"medium"/"deep"，默认 "medium"

**示例对话**:

```
用户: 分析一下苹果股票
AI: 我来为您分析苹果公司(AAPL)...
→ 调用 analyze_stock_full(ticker="AAPL")

AI: 分析完成！以下是结果：

决策: BUY (买入)
置信度: high

关键发现:
- 技术分析显示上升趋势
- 新闻情绪正面
- 基本面稳健
- 风险调整后建议买入

完整报告已保存至: ~/tradingagents_results/report_AAPL_2025-03-30.md
```

**返回结构**:

```json
{
  "success": true,
  "summary": "AAPL analysis completed. Decision: BUY",
  "decision": "BUY",
  "confidence": "high",
  "key_points": ["Technical analysis completed", "News sentiment analyzed", ...],
  "reports": {
    "market_analysis": "...",
    "news_analysis": "...",
    "sentiment_analysis": "...",
    "fundamentals_analysis": "...",
    "investment_plan": "...",
    "trading_plan": "...",
    "risk_assessment": "..."
  },
  "report_file": "/Users/xxx/tradingagents_results/report_AAPL_2025-03-30.md",
  "metadata": {
    "ticker": "AAPL",
    "date": "2025-03-30",
    "analysts_used": ["market", "news", "social", "fundamentals"],
    "depth": "medium"
  }
}
```

### 3.3 Layer 2 - 阶段工具

**适用场景**: 用户想分步执行，或查看中间结果

#### run_analyst_team

**示例**:

```
用户: 只做技术分析
→ 调用 run_analyst_team(ticker="TSLA", analysts=["market"])
```

#### run_research_debate

**示例**:

```
用户: 基于这些分析师报告做研究
→ 调用 run_research_debate(analyst_reports={...})
```

### 3.4 Layer 1 - 原子工具

**适用场景**: 用户只需要特定数据

#### get_market_data

**参数**:
- `ticker`: 股票代码
- `start_date`: 开始日期 YYYY-MM-DD
- `end_date`: 结束日期 YYYY-MM-DD

**示例**:

```
用户: 查看特斯拉最近一周的价格
→ 调用 get_market_data(ticker="TSLA", start_date="2025-03-23", end_date="2025-03-30")

返回:
{
  "success": true,
  "source": "Yahoo Finance",
  "ticker": "TSLA",
  "records": 5,
  "data": {
    "latest": {
      "date": "2025-03-28",
      "open": 275.5,
      "high": 280.2,
      "low": 273.8,
      "close": 278.9,
      "volume": 52345678
    },
    "summary": {
      "avg_close": 276.3,
      "max_close": 280.2,
      "min_close": 271.5
    }
  }
}
```

#### get_technical_indicators

**参数**:
- `ticker`: 股票代码
- `indicator`: 指标名称 (RSI, MACD, SMA, EMA, BOLL, ATR, VWAP, STOCH)
- `date` (可选): 日期
- `days` (可选): 计算天数，默认 30

**示例**:

```
用户: 计算 NVDA 的 RSI
→ 调用 get_technical_indicators(ticker="NVDA", indicator="RSI")

返回:
{
  "success": true,
  "indicator": "RSI",
  "results": {
    "rsi": 68.5
  }
}
```

#### get_stock_news

**参数**:
- `ticker`: 股票代码
- `date` (可选): 日期
- `days` (可选): 获取天数，默认 7

**示例**:

```
用户: 看看苹果最近的新闻
→ 调用 get_stock_news(ticker="AAPL", days=7)
```

## 4. 深度设置

### 4.1 depth 参数影响

| depth | debate_rounds | 分析时间 | 适用场景 |
|-------|---------------|----------|----------|
| shallow | 1 | ~30s | 快速预览 |
| medium | 3 | ~60s | 常规分析 |
| deep | 5 | ~120s | 深度研究 |

### 4.2 使用建议

- **日常使用**: medium
- **快速筛选多只股票**: shallow
- **重要决策前**: deep

## 5. 最佳实践

### 5.1 AI 助手使用建议

1. **默认使用 Layer 3**: 除非用户明确要求，否则用 `analyze_stock_full`
2. **显示进度**: 分析可能需要 30-120 秒，告知用户正在处理
3. **解读结果**: 不要只返回 JSON，用自然语言解释决策理由
4. **风险提示**: 始终提醒用户分析仅供参考

### 5.2 示例对话流程

```
用户: 分析一下英伟达

AI: 我来为您分析英伟达(NVDA)。这将需要约 1 分钟...
[调用 analyze_stock_full]

AI: 分析完成！

📊 决策: BUY (买入)
⭐ 置信度: High

📈 关键发现:
1. 技术指标显示强势上涨趋势
2. 近期新闻情绪积极，AI 芯片需求强劲
3. 基本面稳健，营收增长超预期
4. 风险调整后建议买入

⚠️ 风险提示:
- 估值处于历史高位
- 建议控制仓位，设置止损

📄 完整报告: ~/tradingagents_results/report_NVDA_2025-03-30.md

您想深入了解哪个方面？
```

## 6. 故障排除

### 6.1 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| CONFIG_ERROR | API Key 未设置 | 检查环境变量 |
| IMPORT_ERROR | tradingagents 未安装 | pip install tradingagents |
| NO_DATA | 股票代码无效 | 检查 ticker 拼写 |
| Connection timeout | 网络问题 | 检查网络或切换离线模式 |
| Rate limit | API 限制 | 等待后重试或切换 provider |

### 6.2 调试模式

```bash
# 查看详细日志
export TRADINGAGENTS_DEBUG=true
python -m tradingagents_mcp.server
```

## 7. 安全与隐私

- API Keys 仅存储在环境变量中
- 分析报告保存在本地，不上传
- 可切换离线模式保护隐私
- 建议定期更换 API Keys

## 8. 限制说明

- 分析结果仅供参考，不构成投资建议
- LLM 可能产生幻觉，需结合专业判断
- 数据延迟：Yahoo Finance 数据有 15-20 分钟延迟
- 中国市场股票数据可能不完整
