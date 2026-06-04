from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from nexa.mcp import server
from nexa.mcp.tools import analytics_tool_names


class MCPServerTests(TestCase):
    def test_only_ask_data_is_registered_for_analytics(self) -> None:
        self.assertEqual(analytics_tool_names(), ["ask_data"])

    def test_server_entrypoint_imports_without_credentials(self) -> None:
        self.assertEqual(server.SERVER_NAME, "nexa")
        self.assertTrue(callable(server.create_server))

    def test_real_mcp_server_lists_only_ask_data_when_sdk_is_installed(self) -> None:
        mcp_server = server.create_server()

        tools = asyncio.run(mcp_server.list_tools())

        self.assertEqual([tool.name for tool in tools], ["ask_data"])
