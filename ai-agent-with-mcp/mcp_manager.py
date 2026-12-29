from typing import Any

from simple_mcp_client import MCPClient


class MCPManager:
    def __init__(self, servers: dict[str, str]) -> None:
        self._clients = {name: MCPClient(target) for name, target in servers.items()}
        self._tool_routes: dict[str, tuple[str, str]] = {}

    async def connect(self) -> None:
        for client in self._clients.values():
            await client.connect()

    async def disconnect(self) -> None:
        for client in self._clients.values():
            await client.disconnect()

    async def get_tool_specs(self) -> list[dict[str, Any]]:
        specs: list[dict[str, Any]] = []
        routes: dict[str, tuple[str, str]] = {}
        for server_name, client in self._clients.items():
            for tool in await client.get_tools():
                tool_name = tool.name
                function_name = f"{server_name}__{tool_name}"
                routes[function_name] = (server_name, tool_name)
                specs.append(
                    {
                        "type": "function",
                        "function": {
                            "name": function_name,
                            "description": tool.description or tool_name,
                            "parameters": tool.input_schema,
                        },
                    }
                )

        self._tool_routes = routes
        return specs

    async def execute_tool(
        self, function_name: str, arguments: dict[str, Any]
    ) -> Any:
        if function_name not in self._tool_routes:
            raise ValueError(f"Unknown MCP tool selection: {function_name!r}")
        server_name, tool_name = self._tool_routes[function_name]
        return await self._clients[server_name].execute_tool(tool_name, arguments)
