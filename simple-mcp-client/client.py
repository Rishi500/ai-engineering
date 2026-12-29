import argparse
import asyncio
import json
from typing import Any

from simple_mcp_client import MCPClient


async def run_cli(
    server: str, action: str, tool_name: str | None, arguments: dict[str, Any]
) -> None:
    client = MCPClient(server)
    await client.connect()
    try:
        if action == "list":
            for tool in await client.get_tools():
                print(tool)
        else:
            if tool_name is None:
                raise ValueError("A tool name is required for the call action.")
            print(await client.execute_tool(tool_name, arguments))
    finally:
        await client.disconnect()


def main() -> None:
    parser = argparse.ArgumentParser(description="Connect to an MCP server.")
    parser.add_argument(
        "server",
        help="MCP server URL, server file path, or FastMCP transport config.",
    )
    parser.add_argument("action", choices=("list", "call"))
    parser.add_argument(
        "tool_name", nargs="?", help="Tool to execute for the call action."
    )
    parser.add_argument(
        "--arguments",
        default="{}",
        help="Tool arguments as a JSON object (default: {}).",
    )
    args = parser.parse_args()

    try:
        arguments = json.loads(args.arguments)
    except json.JSONDecodeError as error:
        parser.error(f"--arguments must be valid JSON: {error}")
    if not isinstance(arguments, dict):
        parser.error("--arguments must decode to a JSON object.")
    if args.action == "call" and args.tool_name is None:
        parser.error("tool_name is required when action is 'call'.")

    asyncio.run(run_cli(args.server, args.action, args.tool_name, arguments))


if __name__ == "__main__":
    main()
