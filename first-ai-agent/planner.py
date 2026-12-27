AVAILABLE_TOOLS = ("get_date_time", "read_file_contents", "run_computation")
NO_TOOL = "none"


def plan_tool(client, model: str, user_input: str) -> str:
    """Ask the model which available tool, if any, best serves the request."""
    tool_options = ", ".join((*AVAILABLE_TOOLS, NO_TOOL))
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Choose the single best tool for the user's request from this "
                    f"allowlist: {tool_options}. Return only the exact tool name. "
                    "Return 'none' when no listed tool is needed. Do not invent "
                    "tools or return arguments. Choose run_computation when the "
                    "request needs arithmetic, math, or another local computation."
                ),
            },
            {"role": "user", "content": user_input},
        ],
    )
    choice = response.choices[0].message.content
    if choice is None:
        raise ValueError("The planner returned an empty tool choice.")

    tool_name = choice.strip().lower()
    if tool_name not in AVAILABLE_TOOLS and tool_name != NO_TOOL:
        raise ValueError(f"The planner returned an unsupported tool: {choice!r}")
    return tool_name
