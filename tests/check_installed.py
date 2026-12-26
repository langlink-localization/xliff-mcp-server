"""Smoke-test the wheel's actual console entry point in a fresh environment."""

import asyncio
import os
import sys
from importlib.metadata import version
from pathlib import Path
from tempfile import TemporaryDirectory

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check_installed() -> None:
    installed = version("xliff-mcp-server")
    if os.getenv("GITHUB_REF_TYPE") == "tag":
        if os.environ["GITHUB_REF_NAME"] != f"v{installed}":
            raise ValueError("Release tag and wheel version differ")

    command = Path(sys.executable).with_name("xliff-mcp-server")
    with TemporaryDirectory() as directory:
        server = StdioServerParameters(command=str(command), args=[], cwd=directory)
        async with stdio_client(server) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                info = await session.initialize()
                if info.serverInfo.version != installed:
                    raise ValueError("MCP discovery and installed version differ")
                tools = {tool.name for tool in (await session.list_tools()).tools}
                required = {"process_xliff", "validate_tmx", "get_server_info"}
                if not required <= tools:
                    raise ValueError(f"Missing tools: {sorted(required - tools)}")
                print(f"Verified installed version {installed} and {len(tools)} tools")


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(check_installed(), timeout=30))
