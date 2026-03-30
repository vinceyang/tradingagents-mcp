# TradingAgents MCP Server - Design Document

## 1. 概述

### 1.1 项目目标

TradingAgents MCP Server 是一个将 TradingAgents 多 Agent 股票分析框架封装为 MCP (Model Context Protocol) 服务的项目。目标是让 Claude Code、OpenClaw 等 AI 编程工具能够方便地调用股票分析能力。

### 1.2 核心设计原则

- **分层工具设计**: 三层工具满足不同使用场景
- **LLM 厂商兼容**: 支持 OpenAI、DeepSeek、千问、MiniMax 等多种模型
- **独立部署**: 可独立发布安装，不依赖原项目
- **配置灵活**: 环境变量 + 预设配置，开箱即用

## 2. 架构设计

### 2.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                    AI Coding Tools                          │
│              (Claude Code / OpenClaw / etc.)                │
└───────────────────────┬─────────────────────────────────────┘
                        │ MCP Protocol
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              TradingAgents MCP Server                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │   Config    │  │    Tools    │  │   LLM Provider      │  │
│  │   Layer     │  │    Layer    │  │   Abstraction       │  │
│  └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘  │
│         │                │                    │             │
│         └────────────────┴────────────────────┘             │
│                          │                                  │
│                          ▼                                  │
│              ┌───────────────────────┐                      │
│              │  TradingAgents Core   │                      │
│              │  (Analyst → Research  │                      │
│              │   → Trade → Risk)     │                      │
│              └───────────────────────┘                      │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 模块职责

| 模块 | 职责 |
|------|------|
| `config.py` | 配置管理、LLM Provider 预设、环境变量解析 |
| `server.py` | MCP Server 实现、请求处理、生命周期管理 |
| `tools.py` | 工具定义、工具执行、三层工具实现 |
| `wrapper.py` | TradingAgents 核心封装、LLM 配置传递 |
| `reporting.py` | 报告生成、结构化输出、文件保存 |

## 3. 三层工具设计

### 3.1 设计 rationale

不同用户场景需要不同粒度的工具：

- **Layer 3 (完整流程)**: 用户只想快速得到分析结果
- **Layer 2 (阶段工具)**: 用户想分步执行，查看中间结果
- **Layer 1 (原子工具)**: 用户只需要特定数据，或想自己组装分析

### 3.2 工具分层

```
┌─────────────────────────────────────────────────────────────┐
│ Layer 3: Complete Flow                                      │
│ analyze_stock_full()                                        │
│ → 一键完成所有分析阶段                                      │
└─────────────────────────────┬───────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│ Layer 2: Phase Tools                                        │
│ run_analyst_team() → run_research_debate()                  │
│ run_trading() → run_risk_debate()                           │
│ → 分阶段执行，可查看中间结果                                │
└─────────────────────────────┬───────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────┐
│ Layer 1: Atomic Data Tools                                  │
│ get_market_data(), get_stock_news(),                        │
│ get_technical_indicators(), get_fundamentals()              │
│ → 单一数据源，灵活组合                                      │
└─────────────────────────────────────────────────────────────┘
```

### 3.3 工具详情

#### Layer 3

| 工具 | 输入 | 输出 | 使用场景 |
|------|------|------|----------|
| `analyze_stock_full` | ticker, date, analysts, depth | decision, confidence, reports, report_file | 快速完整分析 |

#### Layer 2

| 工具 | 输入 | 输出 | 使用场景 |
|------|------|------|----------|
| `run_analyst_team` | ticker, date, analysts | analyst_reports | 只想看分析师报告 |
| `run_research_debate` | analyst_reports, rounds | bull/bear arguments, decision | 基于报告做研究 |
| `run_trading` | investment_plan | trading_plan | 制定交易计划 |
| `run_risk_debate` | trader_plan | risk_adjusted_decision | 风险评估 |

#### Layer 1

| 工具 | 输入 | 输出 | 数据源 |
|------|------|------|--------|
| `get_market_data` | ticker, start_date, end_date | OHLCV data | Yahoo Finance |
| `get_stock_news` | ticker, date, days | news list | Finnhub |
| `get_technical_indicators` | ticker, indicator, days | RSI/MACD/BOLL/etc. | Yahoo Finance (calculated) |
| `get_fundamentals` | ticker, statement_type | financial statements | Yahoo Finance |
| `get_company_info` | ticker | company metadata | Yahoo Finance |
| `get_sentiment_data` | ticker, date, days | social sentiment | Reddit (placeholder) |
| `get_news_research` | query, date, days | search results | Web search (placeholder) |

## 4. LLM Provider 抽象

### 4.1 设计 rationale

TradingAgents 原生支持 OpenAI、Anthropic、Google 等，但国内用户更常用 DeepSeek、千问、MiniMax。需要：

1. 统一配置接口
2. 预设常用厂商配置
3. 支持自定义覆盖

### 4.2 Provider 预设

```python
LLM_PRESETS = {
    "deepseek": {
        "llm_provider": "openai",      # OpenAI-compatible
        "backend_url": "https://api.deepseek.com/v1",
        "deep_think_llm": "deepseek-reasoner",
        "quick_think_llm": "deepseek-chat",
    },
    "qianwen": {
        "llm_provider": "openai",      # OpenAI-compatible
        "backend_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "deep_think_llm": "qwq-32b",
        "quick_think_llm": "qwen-plus",
    },
    # ... more presets
}
```

### 4.3 配置优先级

```
环境变量覆盖 > 预设配置 > 默认值

1. TRADINGAGENTS_BACKEND_URL (最高优先级)
2. TRADINGAGENTS_DEEP_MODEL / TRADINGAGENTS_QUICK_MODEL
3. LLM_PRESETS[TRADINGAGENTS_LLM_PROVIDER]
4. TradingAgents DEFAULT_CONFIG (最低优先级)
```

## 5. 数据流

### 5.1 完整分析流程

```
User Request
    │
    ▼
┌─────────────────┐
│ analyze_stock_full
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│ TradingAgentsWrapper    │  Config.get_llm_config()
│ (with LLM config)       │  (provider + models)
└────────┬────────┘     └─────────────────┘
         │
         ▼
┌─────────────────┐
│ TradingAgentsGraph
│ propagate(ticker, date)
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐
│Market │ │News   │ │Social │ │Fundam.│ Analyst Team
│Agent  │ │Agent  │ │Agent  │ │Agent  │
└───┬───┘ └───┬───┘ └───┬───┘ └───┬───┘
    └────┬────┘         └────┬────┘
         │                   │
         ▼                   ▼
    ┌─────────┐         ┌─────────┐
    │ Research│         │ Research│
    │ (Bull)  │         │ (Bear)  │
    └────┬────┘         └────┬────┘
         └────────┬──────────┘
                  ▼
           ┌─────────────┐
           │ Judge Agent │ → Investment Plan
           └──────┬──────┘
                  ▼
           ┌─────────────┐
           │Trader Agent │ → Trading Plan
           └──────┬──────┘
                  ▼
           ┌─────────────┐
           │ Risk Agents │ → Final Decision
           │(Aggressive  │
           │ Neutral     │
           │ Conservative)│
           └──────┬──────┘
                  ▼
           ┌─────────────┐
           │  Reporting  │ → JSON + Markdown Report
           └─────────────┘
```

## 6. 错误处理

### 6.1 错误分类

| 错误码 | 场景 | 处理建议 |
|--------|------|----------|
| `CONFIG_ERROR` | API Key 未设置 | 提示用户设置环境变量 |
| `IMPORT_ERROR` | tradingagents 未安装 | 提示 pip install |
| `NO_DATA` | 股票代码无效或无数据 | 检查 ticker 拼写 |
| `DATA_ERROR` | 数据获取失败 | 检查网络/API 限制 |
| `ANALYSIS_ERROR` | 分析过程异常 | 查看日志重试 |

### 6.2 错误响应格式

```json
{
  "success": false,
  "error": {
    "code": "CONFIG_ERROR",
    "message": "OPENAI_API_KEY is required for provider: openai"
  }
}
```

## 7. 扩展性设计

### 7.1 添加新 LLM Provider

1. 在 `config.py` 的 `LLM_PRESETS` 中添加预设
2. 设置 `llm_provider: "openai"` (如果是 OpenAI-compatible)
3. 配置正确的 `backend_url` 和模型名称

### 7.2 添加新工具

1. 在 `tools.py` 的 `_get_layerX_tools()` 中定义工具 schema
2. 在 `call_tool()` 中添加分发逻辑
3. 实现具体的工具函数 `_tool_name()`

### 7.3 自定义数据源

Layer 1 工具设计为可替换数据源：
- 修改具体实现函数
- 保持输入输出 schema 不变
- 用户无感知

## 8. 安全考虑

- API Keys 只通过环境变量传递，不硬编码
- 不记录敏感信息到日志
- 报告文件保存到用户目录，权限控制
- 在线/离线模式可切换，保护隐私

## 9. 性能考虑

- TradingAgents 分析是 CPU/IO 密集型，单次调用可能耗时 30-120 秒
- Layer 1 工具直接调用数据源，响应快 (< 5 秒)
- 建议 AI 工具在调用时显示进度或异步处理

## 10. 部署架构

### 10.1 本地部署 (推荐)

```
┌─────────────┐     ┌─────────────────────────┐
│  Claude Code │────▶│ tradingagents-mcp       │
│  / OpenClaw  │ MCP │ (local python process)  │
└─────────────┘     └─────────────────────────┘
                              │
                    ┌─────────┴─────────┐
                    ▼                   ▼
            ┌──────────────┐   ┌──────────────┐
            │  LLM APIs    │   │  Data APIs   │
            │ (DeepSeek/   │   │ (Yahoo/      │
            │  Qwen/etc)   │   │  Finnhub)    │
            └──────────────┘   └──────────────┘
```

### 10.2 多用户场景

每个用户独立运行 MCP Server 实例，配置各自 API Keys。
