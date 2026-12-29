# Simple Date-Time MCP Server

A minimal FastMCP server exposing the `get_current_datetime` tool. It returns
the current local date and time in ISO 8601 format, including the UTC offset.

Run the server from this directory:

```bash
python -m pip install -r requirements.txt
python server.py
```

The server uses FastMCP's default stdio transport for MCP clients.
