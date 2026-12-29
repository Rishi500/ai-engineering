from datetime import datetime

from fastmcp import FastMCP


mcp = FastMCP("simple-date-time")


@mcp.tool
def get_current_datetime() -> str:
    """Return the current local date and time in ISO 8601 format."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


if __name__ == "__main__":
    mcp.run()
