# 快速开始指南

## 5分钟快速上手

### 1. 安装 (1分钟)

```bash
pip install tradingagents-mcp
```

### 2. 配置API Keys (1分钟)

```bash
# 获取API Keys:
# - Finnhub: https://finnhub.io/
# - OpenAI: https://platform.openai.com/

export FINNHUB_API_KEY=your_finnhub_key
export OPENAI_API_KEY=your_openai_key
```

### 3. 配置OpenClaw (1分钟)

```bash
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

### 4. 开始使用 (2分钟)

在OpenClaw中尝试：

```
分析一下苹果股票 AAPL
```

## 常见用法

### 基本分析

```
分析一下特斯拉
```

### 指定日期

```
分析一下英伟达，日期是2025年1月15日
```

### 技术分析

```
查看AAPL的技术指标
```

## 故障排除

### 问题: 报API Key错误

**解决**: 检查环境变量是否设置正确

```bash
echo $FINNHUB_API_KEY
echo $OPENAI_API_KEY
```

### 问题: 安装失败

**解决**: 确保Python版本 >= 3.10

```bash
python --version  # 应该 >= 3.10
```
