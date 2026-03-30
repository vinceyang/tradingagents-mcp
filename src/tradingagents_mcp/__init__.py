"""
TradingAgents MCP Server

MCP Server for TradingAgents - Stock analysis and trading decision tools
"""

__version__ = "0.1.0"

from .server import app
from .tools import get_tools

__all__ = ["app", "get_tools", "__version__"]
