# TradingAgents Skill 安装指南

本文档介绍如何将 TradingAgents 安装为 OpenClaw/Claude Code 的 Skill。

## 前置依赖

**重要**: `tradingagents-mcp` 依赖 `tradingagents` 核心包，必须先安装：

```bash
# 安装 tradingagents 核心包
pip install git+https://github.com/vinceyang/tradingagents.git
```

## 安装方式对比

| 方式 | 适用场景 | 复杂度 | 推荐度 |
|------|----------|--------|--------|
| **MCP Server** | OpenClaw 用户 | 低 | ⭐⭐⭐ 强烈推荐 |
| **Skill 文件** | 需要自定义配置 | 中 | ⭐⭐ 可选 |
| **手动注册** | 高级用户 | 高 | ⭐ 不推荐 |

---

## 方式 1: MCP Server (推荐)

最简单的方式，通过 MCP 协议动态发现工具。

### 步骤

```bash
# 1. 安装 tradingagents 核心包（前置依赖）
pip install git+https://github.com/vinceyang/tradingagents.git

# 2. 安装 MCP Server
pip install git+https://github.com/vinceyang/tradingagents-mcp.git

# 3. 配置 LLM Provider
export TRADINGAGENTS_LLM_PROVIDER=deepseek
export OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx

# 4. 添加 MCP Server 到 OpenClaw
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

### 验证

```bash
# 查看已添加的 MCP Server
openclaw mcp list

# 应显示:
# tradingagents: python -m tradingagents_mcp.server
```

### 使用

安装完成后，在 OpenClaw 中直接对话即可触发 Skill：

```
用户: 分析一下苹果股票
AI: 我来为您分析苹果公司(AAPL)...
    → 自动调用 analyze_stock_full(ticker="AAPL")
    → 返回分析结果
```

---

## 方式 2: Skill 文件

将 SKILL.md 文件复制到 OpenClaw skills 目录。

### 步骤

```bash
# 1. 克隆仓库
git clone https://github.com/vinceyang/tradingagents.git
git clone https://github.com/vinceyang/tradingagents-mcp.git

# 2. 安装 tradingagents 核心包（前置依赖）
cd tradingagents
pip install -e .

# 3. 安装 MCP Server
cd ../tradingagents-mcp
pip install -e ".[dev]"

# 3. 复制 skill 文件到 OpenClaw 配置目录
# macOS/Linux:
cp skill/SKILL.md ~/.config/openclaw/skills/trading-agents.md

# Windows:
copy skill\SKILL.md %USERPROFILE%\.config\openclaw\skills\trading-agents.md

# 4. 编辑 skill 文件，确保路径正确
# 修改文件中的命令路径为你的实际安装路径
```

### 验证

```bash
# 重启 OpenClaw 后查看技能列表
openclaw skill list

# 应显示 trading-agents
```

---

## 方式 3: 手动注册 (高级)

直接编辑 OpenClaw 配置文件。

### 步骤

编辑 `~/.config/openclaw/config.yaml`：

```yaml
# MCP Server 配置
mcp_servers:
  - name: tradingagents
    command: python -m tradingagents_mcp.server
    env:
      TRADINGAGENTS_LLM_PROVIDER: deepseek
      OPENAI_API_KEY: ${OPENAI_API_KEY}
      TRADINGAGENTS_RESULTS_DIR: ~/tradingagents_results

# 或 Skill 配置
skills:
  - name: trading-agents
    path: /path/to/tradingagents-mcp/skill/SKILL.md
```

### 重启生效

```bash
openclaw restart
```

---

## 各平台安装路径

### macOS

```bash
# OpenClaw 配置目录
~/.config/openclaw/

# Skill 安装
mkdir -p ~/.config/openclaw/skills
cp skill/SKILL.md ~/.config/openclaw/skills/trading-agents.md
```

### Linux

```bash
# OpenClaw 配置目录
~/.config/openclaw/

# 或使用 XDG 标准路径
$XDG_CONFIG_HOME/openclaw/
```

### Windows

```powershell
# OpenClaw 配置目录
%USERPROFILE%\.config\openclaw\

# PowerShell 安装
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.config\openclaw\skills"
Copy-Item "skill\SKILL.md" "$env:USERPROFILE\.config\openclaw\skills\trading-agents.md"
```

---

## 故障排除

### Skill 未加载

```bash
# 检查 skill 文件是否存在
ls ~/.config/openclaw/skills/

# 检查文件权限
chmod 644 ~/.config/openclaw/skills/trading-agents.md

# 重启 OpenClaw
openclaw restart
```

### MCP Server 连接失败

```bash
# 测试 MCP Server 是否可启动
python -m tradingagents_mcp.server

# 检查环境变量是否设置
echo $TRADINGAGENTS_LLM_PROVIDER
echo $OPENAI_API_KEY

# 重新添加 MCP Server
openclaw mcp remove tradingagents
openclaw mcp add tradingagents python -m tradingagents_mcp.server
```

### 工具调用失败

```bash
# 检查 tradingagents 是否安装
pip list | grep tradingagents

# 检查依赖
pip install -e ".[dev]"

# 查看详细日志
export TRADINGAGENTS_DEBUG=true
python -m tradingagents_mcp.server
```

---

## 卸载

### 卸载 MCP Server

```bash
openclaw mcp remove tradingagents
```

### 卸载 Skill 文件

```bash
rm ~/.config/openclaw/skills/trading-agents.md
```

### 卸载包

```bash
pip uninstall tradingagents-mcp
```

---

## 更新

### 更新到最新版本

```bash
# 从 GitHub 更新
pip install --upgrade git+https://github.com/vinceyang/tradingagents-mcp.git

# 如果是本地开发模式
cd tradingagents-mcp
git pull
pip install -e ".[dev]"
```

### 重启 OpenClaw

```bash
openclaw restart
```
