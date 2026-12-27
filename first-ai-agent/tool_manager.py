from pathlib import Path
from typing import Optional, Tuple

from computation import run_computation
from planner import AVAILABLE_TOOLS, NO_TOOL
from tools import get_date_time, read_file_contents


def _find_file_path(user_input: str) -> Optional[str]:
    for token in reversed(user_input.split()):
        file_path = token.strip("\"'`.,!?;:()[]{}")
        suffix = Path(file_path).suffix
        if suffix and suffix[1:].isalnum():
            return file_path
    return None


def execute_tool(tool_name: str, user_input: str, client, model: str) -> Tuple[str, str]:
    """Execute the planner's selected tool and return its name and result."""
    if tool_name == NO_TOOL:
        return NO_TOOL, "No tool was needed for this request."

    if tool_name not in AVAILABLE_TOOLS:
        raise ValueError(f"Cannot execute unsupported tool: {tool_name!r}")

    if tool_name == "get_date_time":
        print("🔧 Calling get_date_time tool...")
        return tool_name, get_date_time()

    if tool_name == "run_computation":
        print("🔧 Generating and running a restricted computation...")
        return tool_name, run_computation(client, model, user_input)

    file_path = _find_file_path(user_input)
    if not file_path:
        file_path = input("📄 File path: ").strip()
    if not file_path:
        raise ValueError("A file path is required for read_file_contents.")

    print("🔧 Calling read_file_contents tool...")
    return tool_name, read_file_contents(file_path)
