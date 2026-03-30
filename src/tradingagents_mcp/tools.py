"""
MCP Tools for TradingAgents
"""
import json
import os
from datetime import datetime, timedelta
from typing import Any, Optional

import pandas as pd
from mcp.types import Tool, TextContent

from .config import config, get_mode
from .wrapper import HAS_TRADINGAGENTS, TradingAgentsWrapper, get_wrapper
from .reporting import get_generator


# ============================================================================
# Tool Definitions
# ============================================================================

def get_tools() -> list[Tool]:
    """Return all available MCP tools"""

    tools = []

    # Layer 3: Complete flow
    tools.extend(_get_layer3_tools())

    # Layer 2: Phase tools
    tools.extend(_get_layer2_tools())

    # Layer 1: Atomic tools
    tools.extend(_get_layer1_tools())

    return tools


def _get_layer3_tools() -> list[Tool]:
    """Get Layer 3 tools (complete flow)"""
    return [
        Tool(
            name="analyze_stock_full",
            description="""Execute complete stock analysis with all agents.
            Returns comprehensive analysis report including analyst team reports,
            research debate, trading plan, and risk assessment.
            Returns JSON with decision (BUY/SELL/HOLD), key_points, and report_file.
            """,
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {
                        "type": "string",
                        "description": "Stock ticker symbol, e.g., AAPL, TSLA, NVDA"
                    },
                    "date": {
                        "type": "string",
                        "description": "Analysis date in YYYY-MM-DD format. Use today if not specified."
                    },
                    "analysts": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Which analysts to use",
                        "default": ["market", "news", "social", "fundamentals"]
                    },
                    "depth": {
                        "type": "string",
                        "description": "Research depth - affects debate rounds",
                        "default": "medium",
                        "enum": ["shallow", "medium", "deep"]
                    }
                },
                "required": ["ticker"]
            }
        ),
    ]


def _get_layer2_tools() -> list[Tool]:
    """Get Layer 2 tools (phase tools)"""
    return [
        Tool(
            name="run_analyst_team",
            description="Run analyst team to generate individual reports",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {"type": "string", "description": "Stock ticker"},
                    "date": {
                        "type": "string",
                        "description": "Analysis date (YYYY-MM-DD)",
                    },
                    "analysts": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Which analysts to run",
                        "default": ["market", "news", "social", "fundamentals"]
                    }
                },
                "required": ["ticker"]
            }
        ),
        Tool(
            name="run_research_debate",
            description="Run bull/bear researcher debate based on analyst reports",
            inputSchema={
                "type": "object",
                "properties": {
                    "analyst_reports": {
                        "type": "object",
                        "description": "Analyst reports from run_analyst_team"
                    },
                    "rounds": {
                        "type": "integer",
                        "description": "Number of debate rounds",
                        "default": 1
                    }
                },
                "required": ["analyst_reports"]
            }
        ),
        Tool(
            name="run_trading",
            description="Generate trading plan based on research decision",
            inputSchema={
                "type": "object",
                "properties": {
                    "investment_plan": {"type": "string"},
                    "analyst_reports": {"type": "object"}
                },
                "required": ["investment_plan"]
            }
        ),
        Tool(
            name="run_risk_debate",
            description="Run risk debate and get final risk-adjusted decision",
            inputSchema={
                "type": "object",
                "properties": {
                    "trader_plan": {"type": "string"},
                    "analyst_reports": {"type": "object"}
                },
                "required": ["trader_plan"]
            }
        ),
    ]


def _get_layer1_tools() -> list[Tool]:
    """Get Layer 1 tools (atomic data tools)"""
    return [
        Tool(
            name="get_market_data",
            description="Get market price data from Yahoo Finance",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"},
                    "start_date": {"type": "string"},
                    "end_date": {"type": "string"}
                },
                "required": ["ticker", "start_date", "end_date"]
            }
        ),
        Tool(
            name="get_stock_news",
            description="Get recent news for a stock from Finnhub",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"},
                    "date": {"type": "string"},
                    "days": {"type": "integer", "default": 7}
                },
                "required": ["ticker"]
            }
        ),
        Tool(
            name="get_technical_indicators",
            description="Get technical indicators (RSI, MACD, SMA, EMA, Bollinger, ATR)",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"},
                    "indicator": {
                        "type": "string",
                        "description": "Technical indicator name",
                        "enum": ["RSI", "MACD", "SMA", "EMA", "BOLL", "ATR", "VWAP", "STOCH"]
                    },
                    "date": {"type": "string"},
                    "days": {"type": "integer", "default": 30}
                },
                "required": ["ticker", "indicator"]
            }
        ),
        Tool(
            name="get_sentiment_data",
            description="Get social media sentiment data from Reddit",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"},
                    "date": {"type": "string"},
                    "days": {"type": "integer", "default": 7}
                },
                "required": ["ticker"]
            }
        ),
        Tool(
            name="get_fundamentals",
            description="Get fundamental data (balance sheet, income statement, cash flow)",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"},
                    "date": {"type": "string"},
                    "statement_type": {
                        "type": "string",
                        "enum": ["balance_sheet", "income", "cashflow", "all"]
                    }
                },
                "required": ["ticker"]
            }
        ),
        Tool(
            name="get_news_research",
            description="Search for news based on a query",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "date": {"type": "string"},
                    "days": {"type": "integer", "default": 7}
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_company_info",
            description="Get company basic information",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticker": {"type": "string"}
                },
                "required": ["ticker"]
            }
        ),
    ]


# ============================================================================
# Tool Execution
# ============================================================================

async def call_tool(
    name: str,
    arguments: dict[str, Any]
) -> list[TextContent]:
    """Execute a tool and return results"""

    try:
        if name == "analyze_stock_full":
            return await _analyze_stock_full(**arguments)
        elif name == "run_analyst_team":
            return await _run_analyst_team(**arguments)
        elif name == "run_research_debate":
            return await _run_research_debate(**arguments)
        elif name == "run_trading":
            return await _run_trading(**arguments)
        elif name == "run_risk_debate":
            return await _run_risk_debate(**arguments)
        elif name == "get_market_data":
            return await _get_market_data(**arguments)
        elif name == "get_stock_news":
            return await _get_stock_news(**arguments)
        elif name == "get_technical_indicators":
            return await _get_technical_indicators(**arguments)
        elif name == "get_sentiment_data":
            return await _get_sentiment_data(**arguments)
        elif name == "get_fundamentals":
            return await _get_fundamentals(**arguments)
        elif name == "get_news_research":
            return await _get_news_research(**arguments)
        elif name == "get_company_info":
            return await _get_company_info(**arguments)
        else:
            return _error_result(f"Unknown tool: {name}", "UNKNOWN_TOOL")
    except Exception as e:
        return _error_result(str(e), "EXECUTION_ERROR")


def _error_result(message: str, code: str) -> list[TextContent]:
    """Create error result"""
    return [TextContent(
        type="text",
        text=json.dumps({
            "success": False,
            "error": {
                "code": code,
                "message": message
            }
        }, ensure_ascii=False)
    )]


def _success_result(data: dict) -> list[TextContent]:
    """Create success result"""
    return [TextContent(
        type="text",
        text=json.dumps(data, ensure_ascii=False, indent=2, default=str)
    )]


# ============================================================================
# Layer 3: Complete Flow
# ============================================================================

async def _analyze_stock_full(
    ticker: str,
    date: Optional[str] = None,
    analysts: Optional[list] = None,
    depth: str = "medium"
) -> list[TextContent]:
    """Execute complete stock analysis"""
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    if analysts is None:
        analysts = ["market", "news", "social", "fundamentals"]

    try:
        if not HAS_TRADINGAGENTS:
            return _error_result(
                "tradingagents is not installed. Run: pip install tradingagents",
                "IMPORT_ERROR"
            )

        # Get LLM config from global config
        llm_cfg = config.get_llm_config()

        # Initialize wrapper with LLM config
        wrapper = get_wrapper(llm_cfg)
        mode = get_mode()

        # Run analysis
        state, decision = wrapper.run_analysis(
            ticker=ticker,
            date=date,
            analyst_types=analysts,
            online=(mode == "online"),
            depth=depth
        )

        # Save report
        generator = get_generator()
        report_file = generator.save_report(ticker, date, decision)

        # Build result
        result = generator.build_result(
            ticker=ticker,
            date=date,
            decision=decision,
            analyst_types=analysts,
            depth=depth,
            mode=mode,
            report_file=report_file,
            state=state
        )

        return _success_result(result)

    except ImportError as e:
        return _error_result(str(e), "IMPORT_ERROR")
    except Exception as e:
        return _error_result(str(e), "ANALYSIS_ERROR")


# ============================================================================
# Layer 2: Phase Tools
# ============================================================================

async def _run_analyst_team(
    ticker: str,
    date: Optional[str] = None,
    analysts: Optional[list] = None
) -> list[TextContent]:
    """Run analyst team"""
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    if analysts is None:
        analysts = ["market", "news", "social", "fundamentals"]

    try:
        if not HAS_TRADINGAGENTS:
            return _error_result(
                "tradingagents is not installed. Run: pip install tradingagents",
                "IMPORT_ERROR"
            )

        llm_cfg = config.get_llm_config()
        wrapper = get_wrapper(llm_cfg)
        mode = get_mode()

        state, _ = wrapper.run_analysis(
            ticker=ticker,
            date=date,
            analyst_types=analysts,
            online=(mode == "online")
        )

        generator = get_generator()
        result = generator.build_analyst_result(ticker, date, state, analysts)

        return _success_result(result)

    except Exception as e:
        return _error_result(str(e), "ANALYSIS_ERROR")


async def _run_research_debate(
    analyst_reports: dict,
    rounds: int = 1
) -> list[TextContent]:
    """Run research debate"""
    # This would require running the full graph up to research phase
    return _success_result({
        "success": True,
        "phase": "research_debate",
        "message": "Use analyze_stock_full for complete flow including research debate",
        "rounds": rounds
    })


async def _run_trading(
    investment_plan: str,
    analyst_reports: Optional[dict] = None
) -> list[TextContent]:
    """Run trader"""
    return _success_result({
        "success": True,
        "phase": "trading",
        "message": "Use analyze_stock_full for complete flow including trading",
        "trading_plan": investment_plan
    })


async def _run_risk_debate(
    trader_plan: str,
    analyst_reports: Optional[dict] = None
) -> list[TextContent]:
    """Run risk debate"""
    return _success_result({
        "success": True,
        "phase": "risk_debate",
        "message": "Use analyze_stock_full for complete flow including risk debate",
        "trader_plan": trader_plan
    })


# ============================================================================
# Layer 1: Atomic Data Tools
# ============================================================================

async def _get_market_data(
    ticker: str,
    start_date: str,
    end_date: str
) -> list[TextContent]:
    """Get market data from Yahoo Finance"""
    try:
        import yfinance as yf

        data = yf.download(
            ticker.upper(),
            start=start_date,
            end=end_date,
            progress=False
        )

        if data.empty:
            return _error_result("No data available for this period", "NO_DATA")

        # Helper to safely extract scalar value from Series
        def scalar(s: Any) -> Optional[float]:
            if s is None:
                return None
            try:
                if isinstance(s, pd.Series):
                    return float(s.iloc[0]) if len(s) > 0 else None
                return float(s)
            except Exception:
                return None

        # Extract close column safely
        close_col = data["Close"]
        if isinstance(close_col, pd.DataFrame):
            close_col = close_col.iloc[:, 0]
        volume_col = data["Volume"]
        if isinstance(volume_col, pd.DataFrame):
            volume_col = volume_col.iloc[:, 0]

        last_close = close_col.iloc[-1] if len(close_col) > 0 else None
        last_volume = volume_col.iloc[-1] if len(volume_col) > 0 else None

        result = {
            "success": True,
            "source": "Yahoo Finance",
            "ticker": ticker.upper(),
            "start_date": start_date,
            "end_date": end_date,
            "records": len(data),
            "data": {
                "latest": {
                    "date": str(data.index[-1].date()) if hasattr(data.index[-1], 'date') else str(data.index[-1])[:10],
                    "open": scalar(data["Open"].iloc[-1]) if "Open" in data.columns and len(data["Open"]) > 0 else None,
                    "high": scalar(data["High"].iloc[-1]) if "High" in data.columns and len(data["High"]) > 0 else None,
                    "low": scalar(data["Low"].iloc[-1]) if "Low" in data.columns and len(data["Low"]) > 0 else None,
                    "close": scalar(last_close),
                    "volume": int(last_volume) if last_volume is not None and not pd.isna(last_volume) else None,
                },
                "summary": {
                    "avg_close": scalar(close_col.mean()) if len(close_col) > 0 else None,
                    "max_close": scalar(close_col.max()) if len(close_col) > 0 else None,
                    "min_close": scalar(close_col.min()) if len(close_col) > 0 else None,
                    "total_volume": int(volume_col.sum()) if len(volume_col) > 0 else None,
                }
            }
        }

        return _success_result(result)

    except ImportError:
        return _error_result("yfinance not installed", "IMPORT_ERROR")
    except Exception as e:
        return _error_result(str(e), "DATA_ERROR")


async def _get_stock_news(
    ticker: str,
    date: Optional[str] = None,
    days: int = 7
) -> list[TextContent]:
    """Get stock news from Finnhub"""
    try:
        from finnhub import client as finnhub_client
        from finnhub.configuration import Configuration, api_client

        api_key = config.finnhub_api_key
        if not api_key:
            return _error_result("FINNHUB_API_KEY not set", "CONFIG_ERROR")

        cfg = Configuration(api_key=api_key)
        client = api_client.ApiClient(cfg)
        finnhub = finnhub_client.FinnhubClient(client)

        # Calculate date range
        if date is None:
            date = datetime.now()
        else:
            date = datetime.strptime(date, "%Y-%m-%d")

        end_date = date.strftime("%Y-%m-%d")
        start_date = (date - timedelta(days=days)).strftime("%Y-%m-%d")

        # Get news
        news = finnhub.company_news(symbol=ticker.upper(), _from=start_date, to=end_date)

        if not news:
            return _success_result({
                "success": True,
                "source": "Finnhub",
                "ticker": ticker.upper(),
                "news": [],
                "message": "No news found for this period"
            })

        # Format news
        formatted_news = []
        for item in news[:20]:  # Limit to 20 items
            formatted_news.append({
                "headline": item.get("headline", ""),
                "source": item.get("source", ""),
                "datetime": datetime.fromtimestamp(item.get("datetime", 0)).strftime("%Y-%m-%d") if item.get("datetime") else "",
                "url": item.get("url", ""),
                "summary": item.get("summary", "")[:500] if item.get("summary") else ""
            })

        return _success_result({
            "success": True,
            "source": "Finnhub",
            "ticker": ticker.upper(),
            "period": f"{start_date} to {end_date}",
            "news_count": len(formatted_news),
            "news": formatted_news
        })

    except ImportError:
        return _error_result("finnhub-python not installed", "IMPORT_ERROR")
    except Exception as e:
        return _error_result(str(e), "NEWS_ERROR")


async def _get_technical_indicators(
    ticker: str,
    indicator: str,
    date: Optional[str] = None,
    days: int = 30
) -> list[TextContent]:
    """Get technical indicators"""
    try:
        import yfinance as yf
        import pandas as pd

        if date is None:
            end_date = datetime.now()
        else:
            end_date = datetime.strptime(date, "%Y-%m-%d")

        start_date = end_date - timedelta(days=days + 50)  # Extra days for calculation

        # Get data
        data = yf.download(ticker.upper(), start=start_date, end=end_date, progress=False)

        if data.empty:
            return _error_result("No data available", "NO_DATA")

        # Calculate indicators
        close = data["Close"]

        results = {}

        if indicator.upper() in ["RSI", "SMA", "EMA"]:
            # Simple moving averages
            if "SMA" in indicator.upper() or indicator.upper() == "RSI":
                sma_20 = close.rolling(window=20).mean().iloc[-1]
                sma_50 = close.rolling(window=50).mean().iloc[-1] if len(close) >= 50 else None
                results["sma_20"] = float(sma_20) if pd.notna(sma_20) else None
                results["sma_50"] = float(sma_50) if pd.notna(sma_50) else None

            if "EMA" in indicator.upper():
                ema_12 = close.ewm(span=12).mean().iloc[-1]
                ema_26 = close.ewm(span=26).mean().iloc[-1]
                results["ema_12"] = float(ema_12)
                results["ema_26"] = float(ema_26)

            if indicator.upper() == "RSI":
                delta = close.diff()
                gain = delta.where(delta > 0, 0).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                rsi = 100 - (100 / (1 + rs))
                results["rsi"] = float(rsi.iloc[-1]) if pd.notna(rsi.iloc[-1]) else None

        elif indicator.upper() == "MACD":
            ema_12 = close.ewm(span=12).mean()
            ema_26 = close.ewm(span=26).mean()
            macd = ema_12 - ema_26
            signal = macd.ewm(span=9).mean()
            histogram = macd - signal
            results["macd"] = float(macd.iloc[-1])
            results["macd_signal"] = float(signal.iloc[-1])
            results["macd_histogram"] = float(histogram.iloc[-1])

        elif indicator.upper() == "BOLL":
            sma_20 = close.rolling(window=20).mean()
            std_20 = close.rolling(window=20).std()
            upper = sma_20 + (std_20 * 2)
            lower = sma_20 - (std_20 * 2)
            results["boll_middle"] = float(sma_20.iloc[-1])
            results["boll_upper"] = float(upper.iloc[-1])
            results["boll_lower"] = float(lower.iloc[-1])
            results["current_price"] = float(close.iloc[-1])

        elif indicator.upper() == "ATR":
            high = data["High"]
            low = data["Low"]
            prev_close = close.shift(1)
            tr = pd.concat([
                high - low,
                (high - prev_close).abs(),
                (low - prev_close).abs()
            ], axis=1).max(axis=1)
            atr = tr.rolling(window=14).mean()
            results["atr"] = float(atr.iloc[-1]) if pd.notna(atr.iloc[-1]) else None

        return _success_result({
            "success": True,
            "source": "Yahoo Finance (calculated)",
            "ticker": ticker.upper(),
            "indicator": indicator.upper(),
            "date": end_date.strftime("%Y-%m-%d"),
            "results": results
        })

    except Exception as e:
        return _error_result(str(e), "INDICATOR_ERROR")


async def _get_sentiment_data(
    ticker: str,
    date: Optional[str] = None,
    days: int = 7
) -> list[TextContent]:
    """Get sentiment data from Reddit"""
    # Placeholder - would need praw installed and configured
    return _success_result({
        "success": True,
        "source": "Reddit (placeholder)",
        "ticker": ticker.upper(),
        "message": "Sentiment analysis requires praw (Reddit API). Use Finnhub news for basic sentiment.",
        "alternatives": [
            "Use get_stock_news for news-based sentiment",
            "Use Finnhub social sentiment if available"
        ]
    })


async def _get_fundamentals(
    ticker: str,
    date: Optional[str] = None,
    statement_type: str = "all"
) -> list[TextContent]:
    """Get fundamental data"""
    try:
        import yfinance as yf

        stock = yf.Ticker(ticker.upper())

        result = {
            "success": True,
            "source": "Yahoo Finance",
            "ticker": ticker.upper(),
            "date": date or datetime.now().strftime("%Y-%m-%d")
        }

        if statement_type in ["balance_sheet", "all"]:
            try:
                balance = stock.balance_sheet
                if not balance.empty:
                    result["balance_sheet"] = "Available"
            except:
                result["balance_sheet"] = "Not available"

        if statement_type in ["income", "all"]:
            try:
                income = stock.income_stmt
                if not income.empty:
                    result["income_statement"] = "Available"
            except:
                result["income_statement"] = "Not available"

        if statement_type in ["cashflow", "all"]:
            try:
                cashflow = stock.cashflow
                if not cashflow.empty:
                    result["cashflow_statement"] = "Available"
            except:
                result["cashflow_statement"] = "Not available"

        # Get basic info
        try:
            info = stock.info
            result["info"] = {
                "company_name": info.get("longName", info.get("shortName", "")),
                "sector": info.get("sector", ""),
                "industry": info.get("industry", ""),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", 0),
                "dividend_yield": info.get("dividendYield", 0),
                "beta": info.get("beta", 0),
                "52w_high": info.get("fiftyTwoWeekHigh", 0),
                "52w_low": info.get("fiftyTwoWeekLow", 0),
            }
        except:
            result["info"] = "Not available"

        return _success_result(result)

    except Exception as e:
        return _error_result(str(e), "FUNDAMENTAL_ERROR")


async def _get_news_research(
    query: str,
    date: Optional[str] = None,
    days: int = 7
) -> list[TextContent]:
    """Search for news"""
    # Placeholder - would need web search integration
    return _success_result({
        "success": True,
        "source": "Web Search (placeholder)",
        "query": query,
        "message": "Web search requires OpenAI API or similar. Use get_stock_news for specific stock news.",
        "suggestion": f"Try: get_stock_news(ticker='{query[:4]}')"
    })


async def _get_company_info(
    ticker: str
) -> list[TextContent]:
    """Get company basic information"""
    try:
        import yfinance as yf

        stock = yf.Ticker(ticker.upper())
        info = stock.info

        if not info or "regularMarketPrice" not in info:
            return _error_result("Company info not available", "NO_DATA")

        result = {
            "success": True,
            "source": "Yahoo Finance",
            "ticker": ticker.upper(),
            "company": {
                "name": info.get("longName", info.get("shortName", "")),
                "ticker": info.get("symbol", ticker.upper()),
                "exchange": info.get("exchange", ""),
                "currency": info.get("currency", ""),
            },
            "market": {
                "price": info.get("regularMarketPrice", 0),
                "previous_close": info.get("regularMarketPreviousClose", 0),
                "open": info.get("regularMarketOpen", 0),
                "day_high": info.get("regularMarketDayHigh", 0),
                "day_low": info.get("regularMarketDayLow", 0),
                "volume": info.get("regularMarketVolume", 0),
            },
            "valuation": {
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE", 0),
                "forward_pe": info.get("forwardPE", 0),
                "eps": info.get("trailingEps", 0),
                "forward_eps": info.get("forwardEps", 0),
            },
            "dividends": {
                "dividend_rate": info.get("dividendRate", 0),
                "dividend_yield": info.get("dividendYield", 0),
                "ex_dividend_date": info.get("exDividendDate", ""),
            },
            "52_week": {
                "high": info.get("fiftyTwoWeekHigh", 0),
                "low": info.get("fiftyTwoWeekLow", 0),
            },
            "risk": {
                "beta": info.get("beta", 0),
                "volatility": info.get("trailingThreeMonthReturns", 0),
            }
        }

        return _success_result(result)

    except Exception as e:
        return _error_result(str(e), "INFO_ERROR")
