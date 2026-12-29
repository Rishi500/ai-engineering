# AI Agent with MCP

This modular agent loads its MCP servers from `mcp_config.json`, connects to
each server, discovers the available tools, and lets the model decide whether
to call one. Tool output is passed back to the model to formulate the answer.
Conversation history is retained for follow-up questions during the session.

The default config points to `simple-mcp-server/server.py`; FastMCP starts that
local stdio server when the client connects. Add more entries to `mcpServers` using a local file path or server URL:

```json
{
  "mcpServers": {
    "date_time": "../simple-mcp-server/server.py",
    "remote": "http://localhost:8000/mcp"
  }
}
```

Local file paths are resolved relative to the config file. Each tool name is
prefixed with its server name, so tools from different servers stay distinct.

Install dependencies and configure the model:

```bash
cd ai-agent-with-mcp
python -m pip install -r requirements.txt
cp .env.example .env
# Set API_KEY, BASE_URL, and MODEL in .env
python main.py
```

The code is split into small files: `config.py` loads the server list,
`mcp_manager.py` connects and calls tools, `planner.py` chooses a tool,
`agent.py` manages answers and conversation history, and `main.py` runs the
chat loop. It reuses the local `simple-mcp-client` package.
