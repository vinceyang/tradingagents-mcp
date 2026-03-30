# TradingAgents MCP Server - 工具详解

## 1. 工具概览

TradingAgents MCP Server 提供 12 个工具，分为 3 个层次：

```
┌─────────────────────────────────────────────────────────────┐
│ Layer 3: Complete Flow (1 tool)                             │
│ analyze_stock_full - 一键完整分析                          │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│ Layer 2: Phase Tools (4 tools)                              │
│ run_analyst_team, run_research_debate                       │
│ run_trading, run_risk_debate                                │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│ Layer 1: Atomic Tools (7 tools)                             │
│ get_market_data, get_stock_news, get_technical_indicators   │
│ get_fundamentals, get_company_info, get_sentiment_data      │
│ get_news_research                                           │
└─────────────────────────────────────────────────────────────┘
```

## 2. 工具选择决策树

```
用户想要什么？
    │
    ├─→ "完整分析某股票" ──────────────────────→ analyze_stock_full
    │
    ├─→ "只看技术指标" ────────────────────────→ get_technical_indicators
    │
    ├─→ "最近有什么新闻" ──────────────────────→ get_stock_news
    │
    ├─→ "公司基本面如何" ──────────────────────→ get_fundamentals / get_company_info
    │
    ├─→ "分步分析" ────────────────────────────→ run_analyst_team → run_research_debate...
    │
    └─→ "历史价格数据" ────────────────────────→ get_market_data
```

## 3. Layer 3 详解

### 3.1 analyze_stock_full

**一句话描述**: 执行完整的股票分析流程，返回最终决策和详细报告。

**适用场景**:
- 用户说"分析一下某股票"
- 需要快速得到投资建议
- 不想分步操作

**执行流程**:

```
analyze_stock_full(ticker="AAPL")
    │
    ▼
┌─────────────────┐
│ 1. Analyst Team │ ← 并行运行 4 个分析师
│    (30-60s)     │    - Market Analyst
└────────┬────────┘    - News Analyst
         │             - Social Analyst
         │             - Fundamentals Analyst
         ▼
┌─────────────────┐
│ 2. Research     │ ← Bull vs Bear 辩论
│    Debate       │    (20-40s)
│    (20-40s)     │
└────────┬────────┘
         ▼
┌─────────────────┐
│ 3. Trader       │ ← 制定交易计划
│    (10-20s)     │
└────────┬────────┘
         ▼
┌─────────────────┐
│ 4. Risk Mgmt    │ ← 风险评估
│    (10-20s)     │    Aggressive/Neutral/Conservative
└────────┬────────┘
         ▼
┌─────────────────┐
│ 5. Reporting    │ ← 生成报告
│                 │    - JSON 结果
└─────────────────┘    - Markdown 文件
```

**总耗时**: 70-140 秒 (取决于 depth 设置)

**参数详解**:

| 参数 | 说明 | 示例 |
|------|------|------|
| ticker | 股票代码 | "AAPL", "TSLA", "NVDA", "0700.HK" |
| date | 分析日期，默认今天 | "2025-03-30" |
| analysts | 选择分析师，默认全部 | ["market", "fundamentals"] |
| depth | 分析深度 | "shallow"/"medium"/"deep" |

**depth 对比**:

| depth | debate_rounds | 耗时 | 适用场景 |
|-------|---------------|------|----------|
| shallow | 1 | ~30s | 快速预览、批量筛选 |
| medium | 3 | ~60s | 日常分析 |
| deep | 5 | ~120s | 深度研究、重要决策 |

**返回结果解读**:

```json
{
  "decision": "BUY",        // BUY/SELL/HOLD/UNKNOWN
  "confidence": "high",     // high/medium/low
  "key_points": [...],      // 关键发现列表
  "reports": {...},         // 各阶段报告摘要
  "report_file": "..."      // 完整报告文件路径
}
```

**决策置信度说明**:

- **high**: 5+ 个报告可用，指标一致
- **medium**: 3-4 个报告可用，信号混杂
- **low**: <3 个报告可用，数据不足

## 4. Layer 2 详解

### 4.1 run_analyst_team

**一句话描述**: 运行分析师团队，生成各领域的独立分析报告。

**适用场景**:
- 只想看某个领域的分析
- 分步调试分析流程
- 对比不同分析师的观点

**示例**:

```python
# 只看技术分析
run_analyst_team(ticker="TSLA", analysts=["market"])

# 看新闻和基本面
run_analyst_team(ticker="AAPL", analysts=["news", "fundamentals"])
```

### 4.2 run_research_debate

**一句话描述**: 基于分析师报告进行多空辩论，得出投资结论。

**适用场景**:
- 已有分析师报告，想做进一步研究
- 了解多空双方的观点
- 验证投资假设

**注意**: 当前版本返回提示使用 `analyze_stock_full` 获取完整流程。

### 4.3 run_trading

**一句话描述**: 基于投资计划生成具体的交易计划。

**适用场景**:
- 已有投资方向，需要具体操作建议
- 确定入场点、止损点、仓位

### 4.4 run_risk_debate

**一句话描述**: 运行风险管理辩论，给出风险调整后的最终决策。

**适用场景**:
- 评估投资风险
- 了解不同风险偏好的建议
- 获得保守/中性/激进的对比观点

## 5. Layer 1 详解

### 5.1 get_market_data

**一句话描述**: 获取股票历史价格数据 (OHLCV)。

**数据源**: Yahoo Finance

**参数**:
- ticker: 股票代码
- start_date: 开始日期 (YYYY-MM-DD)
- end_date: 结束日期 (YYYY-MM-DD)

**示例**:

```python
# 获取最近一周数据
get_market_data(
    ticker="AAPL",
    start_date="2025-03-23",
    end_date="2025-03-30"
)
```

**返回数据**:

```json
{
  "latest": {
    "open": 175.5,      // 开盘价
    "high": 178.2,      // 最高价
    "low": 174.8,       // 最低价
    "close": 177.3,     // 收盘价
    "volume": 52345678  // 成交量
  },
  "summary": {
    "avg_close": 176.2, // 平均收盘价
    "max_close": 180.5, // 区间最高
    "min_close": 172.1  // 区间最低
  }
}
```

### 5.2 get_technical_indicators

**一句话描述**: 计算技术指标。

**数据源**: Yahoo Finance (原始数据计算)

**支持的指标**:

| 指标 | 说明 | 常用阈值 |
|------|------|----------|
| RSI | 相对强弱指标 | >70 超买, <30 超卖 |
| MACD | 指数平滑异同移动平均线 | 金叉买入, 死叉卖出 |
| SMA | 简单移动平均线 | 20日/50日/200日均线 |
| EMA | 指数移动平均线 | 12日/26日均线 |
| BOLL | 布林带 | 触及上轨超买, 下轨超卖 |
| ATR | 平均真实波幅 | 衡量波动性 |
| VWAP | 成交量加权平均价 | 机构成本参考 |
| STOCH | 随机指标 | >80 超买, <20 超卖 |

**RSI 示例**:

```python
get_technical_indicators(ticker="AAPL", indicator="RSI")

# 返回
{
  "rsi": 68.5,        // RSI 值
  "sma_20": 175.3,    // 20日均线
  "sma_50": 172.8     // 50日均线
}
```

**MACD 示例**:

```python
get_technical_indicators(ticker="AAPL", indicator="MACD")

# 返回
{
  "macd": 2.5,           // MACD 线
  "macd_signal": 1.8,    // 信号线
  "macd_histogram": 0.7  // 柱状图
}
```

**布林带示例**:

```python
get_technical_indicators(ticker="AAPL", indicator="BOLL")

# 返回
{
  "boll_middle": 175.0,  // 中轨 (20日均线)
  "boll_upper": 185.0,   // 上轨
  "boll_lower": 165.0,   // 下轨
  "current_price": 177.3 // 当前价格
}
```

### 5.3 get_stock_news

**一句话描述**: 获取股票相关新闻。

**数据源**: Finnhub API

**参数**:
- ticker: 股票代码
- date: 结束日期 (可选，默认今天)
- days: 获取天数 (可选，默认 7 天)

**示例**:

```python
get_stock_news(ticker="TSLA", days=7)
```

**返回格式**:

```json
{
  "news_count": 15,
  "news": [
    {
      "headline": "Tesla announces new factory...",
      "source": "Reuters",
      "datetime": "2025-03-28",
      "url": "https://...",
      "summary": "Tesla announced plans to..."
    }
  ]
}
```

### 5.4 get_fundamentals

**一句话描述**: 获取公司财务报表和基本面数据。

**数据源**: Yahoo Finance

**参数**:
- ticker: 股票代码
- statement_type: 报表类型 (balance_sheet/income/cashflow/all)

**示例**:

```python
# 获取全部财务报表
get_fundamentals(ticker="AAPL", statement_type="all")

# 只看资产负债表
get_fundamentals(ticker="AAPL", statement_type="balance_sheet")
```

**返回数据**:

```json
{
  "balance_sheet": "Available",
  "income_statement": "Available",
  "cashflow_statement": "Available",
  "info": {
    "company_name": "Apple Inc.",
    "sector": "Technology",
    "market_cap": 2800000000000,
    "pe_ratio": 28.5,
    "dividend_yield": 0.005,
    "beta": 1.2
  }
}
```

### 5.5 get_company_info

**一句话描述**: 获取公司基本信息和市场数据。

**数据源**: Yahoo Finance

**示例**:

```python
get_company_info(ticker="AAPL")
```

**返回数据**:

```json
{
  "company": {
    "name": "Apple Inc.",
    "exchange": "NASDAQ",
    "currency": "USD"
  },
  "market": {
    "price": 177.3,
    "volume": 52345678
  },
  "valuation": {
    "market_cap": 2800000000000,
    "pe_ratio": 28.5
  },
  "52_week": {
    "high": 199.8,
    "low": 164.5
  },
  "risk": {
    "beta": 1.2
  }
}
```

### 5.6 get_sentiment_data

**一句话描述**: 获取社交媒体情绪数据。

**状态**: Placeholder (需要 Reddit API 配置)

**替代方案**: 使用 `get_stock_news` 获取新闻情绪

### 5.7 get_news_research

**一句话描述**: 搜索新闻。

**状态**: Placeholder (需要 Web Search API)

**替代方案**: 使用 `get_stock_news` 获取特定股票新闻

## 6. 工具组合示例

### 6.1 快速技术分析

```python
# 1. 获取价格数据
market_data = get_market_data("AAPL", "2025-03-01", "2025-03-30")

# 2. 计算技术指标
rsi = get_technical_indicators("AAPL", "RSI")
macd = get_technical_indicators("AAPL", "MACD")
boll = get_technical_indicators("AAPL", "BOLL")

# 3. 综合判断
if rsi["rsi"] < 30 and macd["macd"] > macd["macd_signal"]:
    print("超卖 + MACD金叉，可能是买入机会")
```

### 6.2 基本面筛选

```python
# 获取多只股票的基本面
stocks = ["AAPL", "MSFT", "GOOGL", "AMZN"]

for ticker in stocks:
    info = get_company_info(ticker)
    fundamentals = get_fundamentals(ticker, "all")

    pe = info["valuation"]["pe_ratio"]
    market_cap = info["valuation"]["market_cap"]

    # 筛选低估值大盘股
    if pe < 25 and market_cap > 1000000000000:
        print(f"{ticker}: PE={pe}, 符合价值筛选")
```

### 6.3 新闻驱动分析

```python
# 获取新闻
news = get_stock_news("TSLA", days=3)

# 如果有重要新闻，做完整分析
if any("earnings" in n["headline"].lower() for n in news["news"]):
    result = analyze_stock_full("TSLA", depth="deep")
    print(f"财报新闻 detected，深度分析结果: {result['decision']}")
```

## 7. 常见错误处理

### 7.1 股票代码错误

```python
# 错误: 使用错误代码
get_market_data("APPL")  # 应该是 AAPL

# 解决: 先验证公司信息
info = get_company_info("APPL")
if not info["success"]:
    print("股票代码无效，请检查拼写")
```

### 7.2 日期范围错误

```python
# 错误: 未来日期
get_market_data("AAPL", "2025-12-31", "2025-12-31")

# 解决: 使用今天或之前的日期
from datetime import datetime, timedelta
end = datetime.now().strftime("%Y-%m-%d")
start = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
```

### 7.3 API 限制

```python
# 错误: 请求过于频繁
# 解决: 添加延迟
import asyncio

async def batch_analysis(tickers):
    results = []
    for ticker in tickers:
        result = await call_tool("analyze_stock_full", {"ticker": ticker, "depth": "shallow"})
        results.append(result)
        await asyncio.sleep(1)  # 添加延迟
    return results
```
