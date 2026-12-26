"""In-memory MCP protocol smoke test (MCP SDK 1.29 or 2)."""
import unittest

from protocol_client import Client
from server import mcp


class MCPProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_tool_discovery_and_list(self):
        async with Client(mcp) as client:
            result = await client.list_tools()
            names = {item.name for item in result.tools}
            self.assertEqual(
                names,
                {
                    "list_ban_to",
                    "get_source_status",
                    "search_ban_to",
                    "get_ban_to",
                    "get_nghiem_thu",
                    "get_di_ban",
                    "get_nguon",
                    "get_quy_che_v2",
                    "get_vi_tri_cau",
                    "get_bai_ly",
                },
            )
            output = await client.call_tool("list_ban_to", {})
            self.assertFalse(output.is_error)
            self.assertEqual(output.structured_content["total"], 20)
            result = await client.call_tool("get_vi_tri_cau", {"he_ban": "NA-84-4", "vi_tri": 5})
            self.assertEqual(result.structured_content["position"]["source_number"], "01")
            for code, position in [("PH-48-8", 1), ("NA-84-4", 0), ("DG-67-4", 68)]:
                error = await client.call_tool("get_vi_tri_cau", {"he_ban": code, "vi_tri": position})
                self.assertTrue(error.is_error)
            for code in ("LY-001", "LY-002"):
                ly = await client.call_tool("get_bai_ly", {"ma_bai": code})
                self.assertFalse(ly.structured_content["dossier"]["performance_accepted"])


if __name__ == "__main__":
    unittest.main()
