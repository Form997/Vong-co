"""Normalize SDK v1 camelCase results for shared v1/v2 protocol assertions."""
from contextlib import asynccontextmanager
from types import SimpleNamespace

from server import SDK_V2

if SDK_V2:
    from mcp import Client
else:
    from mcp.shared.memory import create_connected_server_and_client_session

    @asynccontextmanager
    async def Client(server):
        async with create_connected_server_and_client_session(server) as session:
            async def call_tool(name, args):
                result = await session.call_tool(name, args)
                return SimpleNamespace(is_error=result.isError, structured_content=result.structuredContent)
            yield SimpleNamespace(list_tools=session.list_tools, call_tool=call_tool)
