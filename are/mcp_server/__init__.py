"""ARE MCP server — expose reliability platform tools via Model Context Protocol."""

from are.mcp_server.server import create_server, run_stdio

__all__ = ["create_server", "run_stdio"]
