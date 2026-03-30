# ClawHub 发布指南

## 发布到ClawHub

### 方式1: 使用 clawhub 命令

```bash
# 安装clawhub (如果还没有)
npm install -g clawhub

# 登录ClawHub
clawhub login

# 发布Skill
cd tradingagents-mcp
clawhub publish skill
```

### 方式2: 手动提交

1. 访问 https://clawhub.com/submit
2. 填写表单:
   - Name: trading-agents
   - Description: 股票分析与交易决策助手
   - Category: Finance
   - Repository: 你的GitHub仓库地址
3. 提交审核

## 安装来自ClawHub的Skill

```bash
# 方式1: clawhub命令
clawhub install trading-agents

# 方式2: OpenClaw内
openclaw skill install trading-agents
```

## 更新Skill

```bash
# 更新本地Skill
clawhub update trading-agents

# 或手动更新
cd ~/.openclaw/skills/trading-agents
git pull
```
