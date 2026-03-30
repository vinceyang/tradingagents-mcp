"""
Wrapper for TradingAgents core functionality
"""
import os
from typing import Any, Optional
from datetime import datetime, timedelta

# Try to import tradingagents
try:
    from tradingagents.graph.trading_graph import TradingAgentsGraph
    HAS_TRADINGAGENTS = True
except ImportError:
    HAS_TRADINGAGENTS = False
    TradingAgentsGraph = None


class TradingAgentsWrapper:
    """Wrapper for TradingAgents core"""

    def __init__(self, llm_config: Optional[dict] = None):
        if not HAS_TRADINGAGENTS:
            raise ImportError(
                "tradingagents is not installed. "
                "Please install it with: pip install tradingagents"
            )

        self.llm_config = llm_config or {}

    def initialize_graph(
        self,
        analyst_types: list[str],
        online: bool = True,
        depth: str = "medium"
    ) -> TradingAgentsGraph:
        """Initialize the trading graph"""
        from tradingagents.default_config import DEFAULT_CONFIG

        cfg = DEFAULT_CONFIG.copy()
        cfg.update(self.llm_config)
        cfg["online_tools"] = online

        # Map depth to rounds
        depth_rounds = {"shallow": 1, "medium": 3, "deep": 5}
        cfg["max_debate_rounds"] = depth_rounds.get(depth, 3)
        cfg["max_risk_discuss_rounds"] = depth_rounds.get(depth, 3)

        # Map analyst names
        analyst_map = {
            "market": "market",
            "news": "news",
            "social": "social",
            "fundamentals": "fundamentals"
        }
        types = [analyst_map.get(a, a) for a in analyst_types if a in analyst_map]

        self.graph = TradingAgentsGraph(types, config=cfg, debug=False)
        return self.graph

    def run_analysis(
        self,
        ticker: str,
        date: str,
        analyst_types: Optional[list[str]] = None,
        online: bool = True,
        depth: str = "medium"
    ) -> tuple[dict, str]:
        """Run complete stock analysis"""
        if analyst_types is None:
            analyst_types = ["market", "news", "social", "fundamentals"]

        graph = self.initialize_graph(analyst_types, online, depth)
        state, decision = graph.propagate(ticker.upper(), date)

        return state, decision

    def get_state_summary(self, state: dict) -> dict:
        """Extract summary from analysis state"""
        summary = {}

        # Analyst reports
        reports = {}
        if state.get("market_report"):
            reports["market"] = self._truncate(state["market_report"], 200)
        if state.get("sentiment_report"):
            reports["sentiment"] = self._truncate(state["sentiment_report"], 200)
        if state.get("news_report"):
            reports["news"] = self._truncate(state["news_report"], 200)
        if state.get("fundamentals_report"):
            reports["fundamentals"] = self._truncate(state["fundamentals_report"], 200)

        summary["reports"] = reports

        # Investment plan
        if state.get("investment_plan"):
            summary["investment_plan"] = self._truncate(state["investment_plan"], 300)

        # Trading plan
        if state.get("trader_investment_plan"):
            summary["trader_plan"] = self._truncate(state["trader_investment_plan"], 300)

        # Final decision
        if state.get("final_trade_decision"):
            summary["final_decision"] = self._truncate(state["final_trade_decision"], 500)

        return summary

    @staticmethod
    def _truncate(text: str, max_length: int) -> str:
        """Truncate text to max length"""
        if not text:
            return ""
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."


# Singleton instance
_wrapper: Optional[TradingAgentsWrapper] = None


def get_wrapper(llm_config: Optional[dict] = None) -> TradingAgentsWrapper:
    """Get singleton wrapper instance"""
    global _wrapper
    if _wrapper is None or llm_config:
        _wrapper = TradingAgentsWrapper(llm_config)
    return _wrapper


def run_stock_analysis(
    ticker: str,
    date: str,
    analyst_types: Optional[list[str]] = None,
    online: bool = True,
    depth: str = "medium",
    llm_config: Optional[dict] = None,
) -> tuple[dict, str, dict]:
    """
    Run stock analysis and return state, decision, and summary

    Returns:
        tuple: (state, decision, summary)
    """
    wrapper = get_wrapper(llm_config)
    state, decision = wrapper.run_analysis(
        ticker=ticker,
        date=date,
        analyst_types=analyst_types,
        online=online,
        depth=depth
    )
    summary = wrapper.get_state_summary(state)
    return state, decision, summary
