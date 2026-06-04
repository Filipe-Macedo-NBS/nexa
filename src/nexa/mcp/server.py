from __future__ import annotations

import sys
from typing import Any

from nexa.mcp.tools import ask_data


SERVER_NAME = "nexa"


def create_server() -> Any:
    """Create the Nexa MCP server using the official MCP SDK."""

    try:
        from mcp.server.fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError("Install Nexa with the MCP dependency before running the MCP server.") from exc

    mcp = FastMCP(SERVER_NAME)

    @mcp.tool(name="ask_data", description="Ask Nexa an analytics question.")
    def ask_data_tool(question: str) -> dict[str, Any]:
        return ask_data(question)

    return mcp


def main() -> None:
    try:
        server = create_server()
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1) from exc
    server.run()


if __name__ == "__main__":
    main()
