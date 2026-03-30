# TradingAgents MCP Server - API 文档

## 1. 概述

本文档详细描述 TradingAgents MCP Server 提供的所有工具接口，包括输入参数、输出格式和错误处理。

## 2. 通用规范

### 2.1 响应格式

所有工具返回统一格式的 JSON 响应：

**成功响应**:
```json
{
  "success": true,
  "...": "工具特定的数据字段"
}
```

**错误响应**:
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "错误描述"
  }
}
```

### 2.2 错误码

| 错误码 | 说明 | HTTP 类比 |
|--------|------|-----------|
| `CONFIG_ERROR` | 配置错误，API Key 未设置 | 401 Unauthorized |
| `IMPORT_ERROR` | 依赖包未安装 | 500 Internal Error |
| `NO_DATA` | 无数据或股票代码无效 | 404 Not Found |
| `DATA_ERROR` | 数据获取失败 | 502 Bad Gateway |
| `ANALYSIS_ERROR` | 分析过程异常 | 500 Internal Error |
| `EXECUTION_ERROR` | 执行错误 | 500 Internal Error |
| `UNKNOWN_TOOL` | 未知工具 | 404 Not Found |

### 2.3 通用参数类型

- `ticker`: string - 股票代码，如 "AAPL", "TSLA"
- `date`: string - 日期格式 YYYY-MM-DD
- `days`: integer - 天数范围

## 3. Layer 3 - 完整流程

### 3.1 analyze_stock_full

执行完整的股票分析流程，包括分析师团队、研究辩论、交易计划和风险管理。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| ticker | string | 是 | - | 股票代码 |
| date | string | 否 | 今天 | 分析日期 YYYY-MM-DD |
| analysts | array | 否 | ["market", "news", "social", "fundamentals"] | 分析师类型列表 |
| depth | string | 否 | "medium" | 深度: shallow/medium/deep |

**analysts 选项**:
- `"market"` - 市场/技术分析
- `"news"` - 新闻分析
- `"social"` - 社交媒体情绪
- `"fundamentals"` - 基本面分析

**depth 选项**:
- `"shallow"` - 1 轮辩论，快速预览
- `"medium"` - 3 轮辩论，常规分析
- `"deep"` - 5 轮辩论，深度研究

**输出结构**:

```json
{
  "success": true,
  "summary": "AAPL analysis completed. Decision: BUY",
  "decision": "BUY",
  "confidence": "high",
  "key_points": [
    "Technical analysis completed",
    "News sentiment analyzed",
    "Risk-adjusted recommendation: BUY"
  ],
  "reports": {
    "market_analysis": "技术分析报告摘要...",
    "news_analysis": "新闻分析报告摘要...",
    "sentiment_analysis": "情绪分析报告摘要...",
    "fundamentals_analysis": "基本面分析报告摘要...",
    "investment_plan": "投资计划...",
    "trading_plan": "交易计划...",
    "risk_assessment": "风险评估..."
  },
  "report_file": "/Users/xxx/tradingagents_results/report_AAPL_2025-03-30.md",
  "metadata": {
    "ticker": "AAPL",
    "date": "2025-03-30",
    "analysts_used": ["market", "news", "social", "fundamentals"],
    "depth": "medium",
    "mode": "online",
    "generated_at": "2025-03-30T10:30:00"
  }
}
```

**decision 值**:
- `"BUY"` - 建议买入
- `"SELL"` - 建议卖出
- `"HOLD"` - 建议持有
- `"UNKNOWN"` - 无法确定

**confidence 值**:
- `"high"` - 高置信度 (5+ 个报告可用)
- `"medium"` - 中等置信度 (3-4 个报告可用)
- `"low"` - 低置信度 (<3 个报告可用)

## 4. Layer 2 - 阶段工具

### 4.1 run_analyst_team

运行分析师团队，生成各分析师的独立报告。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| ticker | string | 是 | - | 股票代码 |
| date | string | 否 | 今天 | 分析日期 |
| analysts | array | 否 | ["market", "news", "social", "fundamentals"] | 分析师列表 |

**输出结构**:

```json
{
  "success": true,
  "phase": "analyst_team",
  "ticker": "AAPL",
  "date": "2025-03-30",
  "reports": {
    "market": "市场分析报告...",
    "news": "新闻分析报告...",
    "social": "情绪分析报告...",
    "fundamentals": "基本面分析报告..."
  },
  "metadata": {
    "analysts_used": ["market", "news", "social", "fundamentals"],
    "generated_at": "2025-03-30T10:30:00"
  }
}
```

### 4.2 run_research_debate

基于分析师报告运行多空辩论。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| analyst_reports | object | 是 | - | 分析师报告对象 |
| rounds | integer | 否 | 1 | 辩论轮数 |

**输出结构**:

```json
{
  "success": true,
  "phase": "research_debate",
  "bull_arguments": "看多观点...",
  "bear_arguments": "看空观点...",
  "decision": "看多",
  "debate_rounds": 3,
  "metadata": {
    "generated_at": "2025-03-30T10:30:00"
  }
}
```

### 4.3 run_trading

基于投资计划生成交易计划。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| investment_plan | string | 是 | - | 投资计划文本 |
| analyst_reports | object | 否 | {} | 分析师报告 |

**输出结构**:

```json
{
  "success": true,
  "phase": "trading",
  "trading_plan": "交易计划详情...",
  "metadata": {
    "generated_at": "2025-03-30T10:30:00"
  }
}
```

### 4.4 run_risk_debate

运行风险管理辩论，给出风险调整后的最终决策。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| trader_plan | string | 是 | - | 交易员计划 |
| analyst_reports | object | 否 | {} | 分析师报告 |

**输出结构**:

```json
{
  "success": true,
  "phase": "risk_debate",
  "aggressive_view": "激进观点...",
  "neutral_view": "中性观点...",
  "conservative_view": "保守观点...",
  "final_recommendation": "最终建议...",
  "final_decision": "BUY",
  "metadata": {
    "generated_at": "2025-03-30T10:30:00"
  }
}
```

## 5. Layer 1 - 原子工具

### 5.1 get_market_data

获取股票历史价格数据。

**输入参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| ticker | string | 是 | 股票代码 |
| start_date | string | 是 | 开始日期 YYYY-MM-DD |
| end_date | string | 是 | 结束日期 YYYY-MM-DD |

**输出结构**:

```json
{
  "success": true,
  "source": "Yahoo Finance",
  "ticker": "AAPL",
  "start_date": "2025-03-01",
  "end_date": "2025-03-30",
  "records": 22,
  "data": {
    "latest": {
      "date": "2025-03-28",
      "open": 175.5,
      "high": 178.2,
      "low": 174.8,
      "close": 177.3,
      "volume": 52345678
    },
    "summary": {
      "avg_close": 176.2,
      "max_close": 180.5,
      "min_close": 172.1,
      "total_volume": 1152345678
    }
  }
}
```

### 5.2 get_stock_news

获取股票相关新闻。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| ticker | string | 是 | - | 股票代码 |
| date | string | 否 | 今天 | 结束日期 |
| days | integer | 否 | 7 | 获取天数 |

**输出结构**:

```json
{
  "success": true,
  "source": "Finnhub",
  "ticker": "AAPL",
  "period": "2025-03-23 to 2025-03-30",
  "news_count": 15,
  "news": [
    {
      "headline": "Apple announces new product...",
      "source": "Reuters",
      "datetime": "2025-03-28",
      "url": "https://...",
      "summary": "Apple announced..."
    }
  ]
}
```

### 5.3 get_technical_indicators

计算技术指标。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| ticker | string | 是 | - | 股票代码 |
| indicator | string | 是 | - | 指标名称 |
| date | string | 否 | 今天 | 计算日期 |
| days | integer | 否 | 30 | 计算天数 |

**indicator 选项**:
- `"RSI"` - 相对强弱指标
- `"MACD"` - 指数平滑异同移动平均线
- `"SMA"` - 简单移动平均线
- `"EMA"` - 指数移动平均线
- `"BOLL"` - 布林带
- `"ATR"` - 平均真实波幅
- `"VWAP"` - 成交量加权平均价
- `"STOCH"` - 随机指标

**输出结构** (以 RSI 为例):

```json
{
  "success": true,
  "source": "Yahoo Finance (calculated)",
  "ticker": "AAPL",
  "indicator": "RSI",
  "date": "2025-03-30",
  "results": {
    "rsi": 68.5,
    "sma_20": 175.3,
    "sma_50": 172.8
  }
}
```

### 5.4 get_fundamentals

获取基本面数据。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| ticker | string | 是 | - | 股票代码 |
| date | string | 否 | 今天 | 日期 |
| statement_type | string | 否 | "all" | 报表类型 |

**statement_type 选项**:
- `"balance_sheet"` - 资产负债表
- `"income"` - 利润表
- `"cashflow"` - 现金流量表
- `"all"` - 全部

**输出结构**:

```json
{
  "success": true,
  "source": "Yahoo Finance",
  "ticker": "AAPL",
  "date": "2025-03-30",
  "balance_sheet": "Available",
  "income_statement": "Available",
  "cashflow_statement": "Available",
  "info": {
    "company_name": "Apple Inc.",
    "sector": "Technology",
    "industry": "Consumer Electronics",
    "market_cap": 2800000000000,
    "pe_ratio": 28.5,
    "dividend_yield": 0.005,
    "beta": 1.2,
    "52w_high": 199.8,
    "52w_low": 164.5
  }
}
```

### 5.5 get_company_info

获取公司基本信息。

**输入参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| ticker | string | 是 | 股票代码 |

**输出结构**:

```json
{
  "success": true,
  "source": "Yahoo Finance",
  "ticker": "AAPL",
  "company": {
    "name": "Apple Inc.",
    "ticker": "AAPL",
    "exchange": "NASDAQ",
    "currency": "USD"
  },
  "market": {
    "price": 177.3,
    "previous_close": 175.8,
    "open": 175.5,
    "day_high": 178.2,
    "day_low": 174.8,
    "volume": 52345678
  },
  "valuation": {
    "market_cap": 2800000000000,
    "pe_ratio": 28.5,
    "forward_pe": 26.2,
    "eps": 6.21,
    "forward_eps": 6.77
  },
  "dividends": {
    "dividend_rate": 0.96,
    "dividend_yield": 0.005,
    "ex_dividend_date": "2025-02-10"
  },
  "52_week": {
    "high": 199.8,
    "low": 164.5
  },
  "risk": {
    "beta": 1.2,
    "volatility": 0.25
  }
}
```

### 5.6 get_sentiment_data

获取社交媒体情绪数据 (placeholder)。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| ticker | string | 是 | - | 股票代码 |
| date | string | 否 | 今天 | 日期 |
| days | integer | 否 | 7 | 天数 |

**输出结构**:

```json
{
  "success": true,
  "source": "Reddit (placeholder)",
  "ticker": "AAPL",
  "message": "Sentiment analysis requires praw (Reddit API). Use Finnhub news for basic sentiment.",
  "alternatives": [
    "Use get_stock_news for news-based sentiment",
    "Use Finnhub social sentiment if available"
  ]
}
```

### 5.7 get_news_research

搜索新闻 (placeholder)。

**输入参数**:

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| query | string | 是 | - | 搜索关键词 |
| date | string | 否 | 今天 | 日期 |
| days | integer | 否 | 7 | 天数 |

**输出结构**:

```json
{
  "success": true,
  "source": "Web Search (placeholder)",
  "query": "AI chip market",
  "message": "Web search requires OpenAI API or similar. Use get_stock_news for specific stock news.",
  "suggestion": "Try: get_stock_news(ticker='NVDA')"
}
```

## 6. 配置 API

### 6.1 get_llm_config

获取当前 LLM 配置。

**输出结构**:

```json
{
  "llm_provider": "openai",
  "backend_url": "https://api.deepseek.com/v1",
  "deep_think_llm": "deepseek-reasoner",
  "quick_think_llm": "deepseek-chat",
  "openai_api_key": "sk-****"  // 部分隐藏
}
```

## 7. 示例代码

### 7.1 Python 调用示例

```python
import asyncio
from tradingagents_mcp.tools import call_tool

async def analyze_stock():
    result = await call_tool("analyze_stock_full", {
        "ticker": "AAPL",
        "depth": "medium"
    })
    print(result[0].text)

asyncio.run(analyze_stock())
```

### 7.2 批量分析

```python
import asyncio
from tradingagents_mcp.tools import call_tool

async def analyze_multiple(tickers):
    tasks = [
        call_tool("analyze_stock_full", {"ticker": t, "depth": "shallow"})
        for t in tickers
    ]
    results = await asyncio.gather(*tasks)
    return results

# 分析多只股票
tickers = ["AAPL", "MSFT", "GOOGL", "AMZN"]
results = asyncio.run(analyze_multiple(tickers))
```

## 8. 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| 0.1.0 | 2025-03-30 | 初始版本，支持 12 个工具 |
