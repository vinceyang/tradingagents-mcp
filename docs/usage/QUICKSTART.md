# TradingAgents MCP Server - 快速开始

## 1. 安装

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
pip install git+https://github.com/vinceyang/tradingagents-mcp.git
```

### 方式 3: 本地安装 (开发模式)

```bash
git clone https://github.com/vinceyang/tradingagents-mcp.git
cd tradingagents-mcp
pip install -e ".[dev]"
```

### 方式 4: 使用 uv (快速)

```bash
# 安装 uv: https://github.com/astral-sh/uv
uv pip install git+https://github.com/vinceyang/tradingagents-mcp.git
```

## 2. 选择 LLM Provider

### 2.1 DeepSeek (推荐 - 高性价比)

```bash
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx  # DeepSeek API Key
```

### 2.2 阿里千问

```bash
export TRADINGAGENTS_LLM_PROVIDER=qianwen
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx  # 阿里云 DashScope Key
```

### 2.3 MiniMax

```bash
export TRADINGAGENTS_LLM_PROVIDER=minimax
export OPENAI_API_KEY=xxxxxxxxxxxxxxxx     # MiniMax API Key
```

### 2.4 OpenAI

```bash
export TRADINGAGENTS_LLM_PROVIDER=openai
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
```

## 3. 配置 OpenClaw

```bash
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

## 4. 验证安装

```bash
# 测试 MCP Server 启动
python -m tradingagents_mcp.server
```

看到以下输出表示成功：
```
TradingAgents MCP Server v0.1.0
LLM Provider: deepseek
Backend URL: https://api.deepseek.com/v1
```

## 5. 使用示例

### 5.1 完整股票分析

在 OpenClaw 中：

```
用户: 分析一下特斯拉股票
→ 调用 analyze_stock_full(ticker="TSLA")
→ 返回决策、置信度、关键发现、报告文件路径
```

### 5.2 获取市场数据

```
用户: 查看 AAPL 最近 10 天的价格
→ 调用 get_market_data(ticker="AAPL", start_date="2025-03-20", end_date="2025-03-30")
→ 返回 OHLCV 数据
```

### 5.3 技术指标

```
用户: 计算 NVDA 的 RSI
→ 调用 get_technical_indicators(ticker="NVDA", indicator="RSI")
→ 返回 RSI 值
```

## 6. 故障排除

### 6.1 API Key 错误

```
错误: OPENAI_API_KEY is required for provider: deepseek
解决: export OPENAI_API_KEY=your_key
```

### 6.2 股票代码无效

```
错误: No data available for this period
解决: 检查 ticker 拼写，如 AAPL 不是 APPL
```

### 6.3 网络问题

```
错误: Connection timeout
解决: 检查网络连接，或切换到离线模式
export TRADINGAGENTS_ONLINE=false
```

## 7. 进阶配置

### 7.1 自定义模型

```bash
# 使用自定义模型
export TRADINGAGENTS_DEEP_MODEL=your-deep-model
export TRADINGAGENTS_QUICK_MODEL=your-quick-model
```

### 7.2 自定义后端

```bash
# 使用自定义 API 端点
export TRADINGAGENTS_BACKEND_URL=https://your-api.com/v1
```

### 7.3 离线模式

```bash
# 仅使用本地数据，不调用在线 API
export TRADINGAGENTS_ONLINE=false
```

## 8. 下一步

- 查看 [完整使用指南](GUIDE.md)
- 了解 [工具详情](TOOLS.md)
- 阅读 [API 文档](../api/API.md)
