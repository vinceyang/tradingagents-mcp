"""
TradingAgents MCP Server Implementation
"""
import asyncio
import os
from contextlib import asynccontextmanager

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    ListToolsRequest,
    ListToolsResult,
    CallToolRequest,
    CallToolResult,
    TextContent,
)

from .config import config, validate_config
from .tools import get_tools, call_tool

# Server instance
app = Server("tradingagents-mcp")


# ============================================================================
# Request Handlers
# ============================================================================

@app.list_tools()
async def list_tools() -> ListToolsResult:
    """Handle list_tools request"""
    tools = get_tools()
    return ListToolsResult(tools=tools)


@app.call_tool()
async def handle_call_tool(request: CallToolRequest) -> CallToolResult:
    """Handle call_tool request"""
    try:
        # Validate config before execution
        ok, errors = validate_config()
        if not ok:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f'{{"success": false, "error": {{"code": "CONFIG_ERROR", "message": "{errors[0]}"}}}}'
                )],
                isError=True
            )

        # Execute tool
        result = await call_tool(request.name, request.arguments)

        return CallToolResult(content=result)

    except Exception as e:
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=f'{{"success": false, "error": {{"code": "EXECUTION_ERROR", "message": "{e}"}}}}'
            )],
            isError=True
        )


# ============================================================================
# Server Entry Point
# ============================================================================

async def run():
    """Run the MCP server"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


def main():
    """Main entry point for CLI"""
    print("TradingAgents MCP Server v0.1.0", file=os.sys.stderr)
    print(f"LLM Provider: {config.llm_provider}", file=os.sys.stderr)
    print(f"Backend URL: {config.get_llm_config()['backend_url']}", file=os.sys.stderr)
    print("Use 'python -m tradingagents_mcp.server' or configure with OpenClaw", file=os.sys.stderr)

    # Run server
    asyncio.run(run())


if __name__ == "__main__":
    main()
