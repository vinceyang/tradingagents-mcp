"""
Tests for TradingAgents MCP Server
"""
import pytest
from tradingagents_mcp.tools import get_tools, call_tool
from tradingagents_mcp.config import MCPConfig, get_mode, validate_config


class TestConfig:
    """Test configuration"""

    def test_default_config(self):
        config = MCPConfig()
        assert config.default_depth == "medium"
        assert config.save_reports == True

    def test_get_mode(self):
        mode = get_mode()
        assert mode in ["online", "offline"]

    def test_llm_presets_exist(self):
        from tradingagents_mcp.config import LLM_PRESETS
        assert "openai" in LLM_PRESETS
        assert "deepseek" in LLM_PRESETS
        assert "qianwen" in LLM_PRESETS
        assert "minimax" in LLM_PRESETS
        assert "anthropic" in LLM_PRESETS

    def test_get_llm_config(self):
        config = MCPConfig(llm_provider="deepseek")
        cfg = config.get_llm_config()
        assert cfg["llm_provider"] == "openai"
        assert "deepseek" in cfg["backend_url"]
        assert cfg["deep_think_llm"] == "deepseek-reasoner"

    def test_qianwen_config(self):
        config = MCPConfig(llm_provider="qianwen")
        cfg = config.get_llm_config()
        assert cfg["llm_provider"] == "openai"
        assert "aliyuncs.com" in cfg["backend_url"]

    def test_minimax_config(self):
        config = MCPConfig(llm_provider="minimax")
        cfg = config.get_llm_config()
        assert cfg["llm_provider"] == "openai"
        assert "minimax.chat" in cfg["backend_url"]

    def test_validate_config_openai_provider(self):
        # Verify openai provider requires openai_api_key
        cfg = MCPConfig(llm_provider="openai")
        llm_cfg = cfg.get_llm_config()
        assert llm_cfg["llm_provider"] == "openai"
        # With empty key, validation should fail
        ok, errors = validate_config()
        assert not ok
        assert "OPENAI_API_KEY" in errors[0]

    def test_validate_config_deepseek_provider(self):
        # DeepSeek uses openai_api_key (OpenAI-compatible)
        # Verify the preset logic is correct
        cfg = MCPConfig(llm_provider="deepseek")
        llm_cfg = cfg.get_llm_config()
        assert llm_cfg["llm_provider"] == "openai"
        assert "deepseek" in llm_cfg["backend_url"]
        assert llm_cfg["deep_think_llm"] == "deepseek-reasoner"


class TestTools:
    """Test tools"""

    def test_get_tools_returns_list(self):
        tools = get_tools()
        assert isinstance(tools, list)
        assert len(tools) > 0

    def test_tools_have_required_fields(self):
        tools = get_tools()
        for tool in tools:
            assert hasattr(tool, "name")
            assert hasattr(tool, "description")
            assert hasattr(tool, "inputSchema")

    def test_analyze_stock_full_exists(self):
        tools = get_tools()
        tool_names = [t.name for t in tools]
        assert "analyze_stock_full" in tool_names

    def test_layer1_tools_exist(self):
        tools = get_tools()
        tool_names = [t.name for t in tools]
        assert "get_market_data" in tool_names
        assert "get_stock_news" in tool_names
        assert "get_technical_indicators" in tool_names


@pytest.mark.asyncio
class TestToolExecution:
    """Test tool execution"""

    async def test_get_market_data(self):
        result = await call_tool("get_market_data", {
            "ticker": "AAPL",
            "start_date": "2025-03-01",
            "end_date": "2025-03-10"
        })
        assert len(result) > 0
        assert result[0].type == "text"
