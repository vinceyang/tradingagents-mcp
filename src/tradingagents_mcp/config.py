"""
Configuration for TradingAgents MCP Server
"""
import os
from typing import Literal, Optional
from pydantic import BaseModel

# ============================================================================
# LLM Provider Presets
# ============================================================================

LLM_PRESETS: dict[str, dict] = {
    # OpenAI-compatible providers (use llm_provider="openai")
    "openai": {
        "llm_provider": "openai",
        "backend_url": "https://api.openai.com/v1",
        "deep_think_llm": "o4-mini",
        "quick_think_llm": "gpt-4o-mini",
    },
    "deepseek": {
        "llm_provider": "openai",
        "backend_url": "https://api.deepseek.com/v1",
        "deep_think_llm": "deepseek-reasoner",
        "quick_think_llm": "deepseek-chat",
    },
    "qianwen": {
        "llm_provider": "openai",
        "backend_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "deep_think_llm": "qwq-32b",
        "quick_think_llm": "qwen-plus",
    },
    "minimax": {
        "llm_provider": "openai",
        "backend_url": "https://api.minimax.chat/v1",
        "deep_think_llm": "MiniMax-Text-01",
        "quick_think_llm": "MiniMax-Text-01",
    },
    # Native providers
    "anthropic": {
        "llm_provider": "anthropic",
        "backend_url": "https://api.anthropic.com/",
        "deep_think_llm": "claude-sonnet-4-20250514",
        "quick_think_llm": "claude-haiku-4-20250514",
    },
    "google": {
        "llm_provider": "google",
        "backend_url": "https://generativelanguage.googleapis.com/v1",
        "deep_think_llm": "gemini-2.5-pro-preview-06-05",
        "quick_think_llm": "gemini-2.0-flash",
    },
    "ollama": {
        "llm_provider": "openai",
        "backend_url": "http://localhost:11434/v1",
        "deep_think_llm": "llama3",
        "quick_think_llm": "llama3",
    },
    "openrouter": {
        "llm_provider": "openai",
        "backend_url": "https://openrouter.ai/api/v1",
        "deep_think_llm": "anthropic/sonnet-4-20250514",
        "quick_think_llm": "anthropic/haiku-4-20250514",
    },
}


class MCPConfig(BaseModel):
    """MCP Server configuration"""

    # Data mode
    online: bool = os.getenv("TRADINGAGENTS_ONLINE", "true").lower() == "true"

    # Paths
    data_dir: str = os.getenv("TRADINGAGENTS_DATA_DIR", "")
    results_dir: str = os.getenv(
        "TRADINGAGENTS_RESULTS_DIR",
        os.path.expanduser("~/tradingagents_results")
    )

    # Analysis settings
    default_depth: Literal["shallow", "medium", "deep"] = "medium"

    # Report settings
    save_reports: bool = True
    report_format: str = "markdown"

    # -------------------------------------------------------------------------
    # LLM Configuration
    # -------------------------------------------------------------------------
    # Provider preset: openai, deepseek, qianwen, minimax, anthropic,
    #                  google, ollama, openrouter
    llm_provider: str = os.getenv("TRADINGAGENTS_LLM_PROVIDER", "openai")

    # API Keys
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")

    # Custom override (takes precedence over preset if set)
    custom_backend_url: str = os.getenv("TRADINGAGENTS_BACKEND_URL", "")
    custom_deep_model: str = os.getenv("TRADINGAGENTS_DEEP_MODEL", "")
    custom_quick_model: str = os.getenv("TRADINGAGENTS_QUICK_MODEL", "")

    def get_llm_config(self) -> dict:
        """Build LLM config dict for TradingAgents"""
        # Start with preset
        preset_key = self.llm_provider.lower()
        if preset_key not in LLM_PRESETS:
            preset_key = "openai"

        cfg = dict(LLM_PRESETS[preset_key])

        # Override with custom values if provided
        if self.custom_backend_url:
            cfg["backend_url"] = self.custom_backend_url
        if self.custom_deep_model:
            cfg["deep_think_llm"] = self.custom_deep_model
        if self.custom_quick_model:
            cfg["quick_think_llm"] = self.custom_quick_model

        # Set API key based on provider
        provider = cfg["llm_provider"]
        if provider == "openai":
            cfg["openai_api_key"] = self.openai_api_key
        elif provider == "anthropic":
            cfg["anthropic_api_key"] = self.anthropic_api_key
        elif provider == "google":
            cfg["google_api_key"] = self.google_api_key

        return cfg

    @classmethod
    def from_env(cls) -> "MCPConfig":
        """Create config from environment variables"""
        return cls()


# Global config instance
config = MCPConfig.from_env()


def get_mode() -> str:
    """Get current data mode"""
    return "online" if config.online else "offline"


def validate_config() -> tuple[bool, list[str]]:
    """Validate required configuration. Returns (ok, errors)"""
    errors = []

    llm_cfg = config.get_llm_config()
    provider = llm_cfg["llm_provider"]

    # Check API keys
    if provider in ("openai", "ollama", "openrouter"):
        if not config.openai_api_key:
            errors.append(
                "OPENAI_API_KEY is required for provider: " + config.llm_provider
            )
    elif provider == "anthropic":
        if not config.anthropic_api_key:
            errors.append("ANTHROPIC_API_KEY is required for anthropic provider")
    elif provider == "google":
        if not config.google_api_key:
            errors.append("GOOGLE_API_KEY is required for google provider")

    # Finnhub is optional for Layer 1 data tools
    return len(errors) == 0, errors
