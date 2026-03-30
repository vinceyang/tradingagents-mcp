"""
Report generation for TradingAgents MCP
"""
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Any, Optional


class ReportGenerator:
    """Generate analysis reports"""

    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(output_dir or os.path.expanduser("~/tradingagents_results"))
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save_report(
        self,
        ticker: str,
        date: str,
        content: str,
        format: str = "markdown"
    ) -> str:
        """Save full report to file"""
        filename = f"report_{ticker}_{date}.md"
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(f"# Stock Analysis Report: {ticker}\n")
            f.write(f"**Date**: {date}\n")
            f.write(f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")
            f.write(content)

        return str(filepath)

    def build_result(
        self,
        ticker: str,
        date: str,
        decision: str,
        analyst_types: list[str],
        depth: str,
        mode: str,
        report_file: str,
        state: Optional[dict] = None
    ) -> dict:
        """Build structured result JSON"""

        # Extract decision
        final_decision = self._extract_decision(decision)

        # Extract key points
        key_points = self._extract_key_points(state, final_decision)

        # Extract confidence
        confidence = self._estimate_confidence(state, final_decision)

        return {
            "success": True,
            "summary": f"{ticker} analysis completed. Decision: {final_decision}",
            "decision": final_decision,
            "confidence": confidence,
            "key_points": key_points,
            "reports": {
                "market_analysis": state.get("market_report", "")[:500] if state.get("market_report") else "",
                "news_analysis": state.get("news_report", "")[:500] if state.get("news_report") else "",
                "sentiment_analysis": state.get("sentiment_report", "")[:500] if state.get("sentiment_report") else "",
                "fundamentals_analysis": state.get("fundamentals_report", "")[:500] if state.get("fundamentals_report") else "",
                "investment_plan": state.get("investment_plan", "")[:500] if state.get("investment_plan") else "",
                "trading_plan": state.get("trader_investment_plan", "")[:500] if state.get("trader_investment_plan") else "",
                "risk_assessment": state.get("final_trade_decision", "")[:500] if state.get("final_trade_decision") else "",
            },
            "report_file": report_file,
            "metadata": {
                "ticker": ticker,
                "date": date,
                "analysts_used": analyst_types,
                "depth": depth,
                "mode": mode,
                "generated_at": datetime.now().isoformat()
            }
        }

    def build_analyst_result(
        self,
        ticker: str,
        date: str,
        state: dict,
        analyst_types: list[str]
    ) -> dict:
        """Build result for analyst team only"""
        reports = {}

        for analyst_type in analyst_types:
            key_map = {
                "market": "market_report",
                "news": "news_report",
                "social": "sentiment_report",
                "fundamentals": "fundamentals_report"
            }
            key = key_map.get(analyst_type)
            if key and state.get(key):
                reports[analyst_type] = state[key]

        return {
            "success": True,
            "phase": "analyst_team",
            "ticker": ticker,
            "date": date,
            "reports": reports,
            "metadata": {
                "analysts_used": analyst_types,
                "generated_at": datetime.now().isoformat()
            }
        }

    def build_research_result(
        self,
        state: dict,
        rounds: int = 1
    ) -> dict:
        """Build result for research debate"""
        debate_state = state.get("investment_debate_state", {})

        return {
            "success": True,
            "phase": "research_debate",
            "bull_arguments": debate_state.get("bull_history", ""),
            "bear_arguments": debate_state.get("bear_history", ""),
            "decision": debate_state.get("judge_decision", ""),
            "debate_rounds": rounds,
            "metadata": {
                "generated_at": datetime.now().isoformat()
            }
        }

    def build_trading_result(
        self,
        state: dict,
        analyst_reports: Optional[dict] = None
    ) -> dict:
        """Build result for trading"""
        return {
            "success": True,
            "phase": "trading",
            "trading_plan": state.get("trader_investment_plan", ""),
            "metadata": {
                "generated_at": datetime.now().isoformat()
            }
        }

    def build_risk_result(
        self,
        state: dict
    ) -> dict:
        """Build result for risk debate"""
        risk_state = state.get("risk_debate_state", {})

        return {
            "success": True,
            "phase": "risk_debate",
            "aggressive_view": risk_state.get("risky_history", ""),
            "neutral_view": risk_state.get("neutral_history", ""),
            "conservative_view": risk_state.get("safe_history", ""),
            "final_recommendation": risk_state.get("judge_decision", ""),
            "final_decision": state.get("final_trade_decision", ""),
            "metadata": {
                "generated_at": datetime.now().isoformat()
            }
        }

    def _extract_decision(self, decision: str) -> str:
        """Extract BUY/SELL/HOLD from decision text"""
        if not decision:
            return "UNKNOWN"

        decision_upper = decision.upper()

        if "BUY" in decision_upper and "SELL" not in decision_upper[:100]:
            return "BUY"
        elif "SELL" in decision_upper:
            return "SELL"
        elif "HOLD" in decision_upper:
            return "HOLD"
        else:
            # Try to find decision in last 500 chars
            if len(decision) > 500:
                last_part = decision[-500:].upper()
                if "BUY" in last_part and "SELL" not in last_part:
                    return "BUY"
                elif "SELL" in last_part:
                    return "SELL"
                elif "HOLD" in last_part:
                    return "HOLD"
            return "UNKNOWN"

    def _extract_key_points(self, state: Optional[dict], decision: str) -> list:
        """Extract key points from analysis"""
        points = []

        if not state:
            return [f"Recommendation: {decision}"]

        # Market analysis points
        if state.get("market_report"):
            points.append("Technical analysis completed")

        # News points
        if state.get("news_report"):
            points.append("News sentiment analyzed")

        # Sentiment points
        if state.get("sentiment_report"):
            points.append("Social sentiment reviewed")

        # Fundamentals points
        if state.get("fundamentals_report"):
            points.append("Fundamentals reviewed")

        # Add recommendation
        points.append(f"Risk-adjusted recommendation: {decision}")

        return points if points else [f"Recommendation: {decision}"]

    def _estimate_confidence(self, state: Optional[dict], decision: str) -> str:
        """Estimate confidence level"""
        if not state:
            return "low"

        # Count available reports
        available = sum([
            bool(state.get("market_report")),
            bool(state.get("news_report")),
            bool(state.get("sentiment_report")),
            bool(state.get("fundamentals_report")),
            bool(state.get("investment_plan")),
            bool(state.get("final_trade_decision")),
        ])

        if available >= 5:
            return "high"
        elif available >= 3:
            return "medium"
        else:
            return "low"


# Singleton instance
_generator: Optional[ReportGenerator] = None


def get_generator() -> ReportGenerator:
    """Get singleton generator instance"""
    global _generator
    if _generator is None:
        output_dir = os.getenv("TRADINGAGENTS_RESULTS_DIR")
        _generator = ReportGenerator(output_dir)
    return _generator
