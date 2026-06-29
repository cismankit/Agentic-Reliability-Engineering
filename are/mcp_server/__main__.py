"""Entry point: python -m are.mcp_server"""
from __future__ import annotations

import argparse
import asyncio
import sys

from are.mcp_server.server import SERVER_NAME, SERVER_VERSION, list_tools_sync, run_stdio


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="python -m are.mcp_server",
        description=(
            f"{SERVER_NAME} MCP server — Agentic Reliability Engineering platform "
            "(stdio transport for Cursor, Claude Desktop, etc.)"
        ),
    )
    parser.add_argument(
        "--list-tools",
        action="store_true",
        help="Print registered MCP tool names and exit",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"{SERVER_NAME} mcp server {SERVER_VERSION}",
    )
    args = parser.parse_args(argv)

    if args.list_tools:
        for tool in list_tools_sync():
            print(f"{tool.name}: {tool.description or ''}")
        return

    asyncio.run(run_stdio())


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
