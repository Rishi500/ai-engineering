# Simple MCP Client

A reusable FastMCP client with explicit `connect`, `disconnect`, `get_tools`,
and `execute_tool` methods. The `server` value is passed directly to FastMCP's
`Client`, so it can be a server URL, a server file path, or a supported
transport configuration.

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

List tools from a remote server or a local server file:

```bash
python client.py http://localhost:8000/mcp list
python client.py ../simple-mcp-server/server.py list
```

Call a tool, optionally supplying its arguments as a JSON object:

```bash
python client.py ../simple-mcp-server/server.py call get_current_datetime
python client.py SERVER call some_tool --arguments '{"value": 42}'
```

Use the client from Python:

```python
import asyncio

from simple_mcp_client import MCPClient


async def main():
    client = MCPClient("../simple-mcp-server/server.py")
    await client.connect()
    try:
        tools = await client.get_tools()
        print(tools)
        result = await client.execute_tool("get_current_datetime")
        print(result)
    finally:
        await client.disconnect()


asyncio.run(main())
```
