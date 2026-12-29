from pathlib import Path
from typing import Any

from fastmcp import Client


class MCPClient:
    def __init__(self, server: str | Path | dict[str, Any]) -> None:
        if isinstance(server, str) and not server.startswith(
            ("http://", "https://")
        ):
            server = Path(server).expanduser()
        self._client = Client(server)
        self._connected = False

    async def connect(self) -> None:
        if self._connected:
            return
        await self._client.__aenter__()
        self._connected = True

    async def disconnect(self) -> None:
        if not self._connected:
            return
        await self._client.__aexit__(None, None, None)
        self._connected = False

    async def get_tools(self) -> list[Any]:
        self._require_connection()
        return await self._client.list_tools()

    async def execute_tool(
        self, name: str, arguments: dict[str, Any] | None = None
    ) -> Any:
        self._require_connection()
        return await self._client.call_tool(name, arguments or {})

    def _require_connection(self) -> None:
        if not self._connected:
            raise RuntimeError("Connect to an MCP server before requesting tools.")
