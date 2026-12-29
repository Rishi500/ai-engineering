import json
from pathlib import Path


def load_mcp_servers(config_file: Path) -> dict[str, str]:
    config_file = config_file.expanduser().resolve()
    config = json.loads(config_file.read_text(encoding="utf-8"))
    servers = config.get("mcpServers")
    if not isinstance(servers, dict) or not servers:
        raise ValueError("MCP config must contain a non-empty 'mcpServers' object.")

    resolved: dict[str, str] = {}
    for name, target in servers.items():
        if not isinstance(target, str):
            raise ValueError(
                f"The MCP server target for {name!r} must be a URL or file path."
            )
        if target.startswith(("http://", "https://")):
            resolved[name] = target
        else:
            path = Path(target).expanduser()
            if not path.is_absolute():
                path = config_file.parent / path
            resolved[name] = str(path.resolve())
    return resolved
