import json
from typing import Any


def plan_tool_call(
    client: Any,
    model: str,
    user_input: str,
    history: list[dict[str, str]],
    tools: list[dict[str, Any]],
) -> tuple[str, dict[str, Any]] | None:
    if not tools:
        return None

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "Decide whether one of the supplied MCP tools is needed to "
                    "answer the user's latest request. Call at most one tool, "
                    "only when its description and arguments fit the request. "
                    "If no tool is needed, respond normally without a tool call. "
                    "Use the conversation history to understand references."
                ),
            },
            *history,
            {"role": "user", "content": user_input},
        ],
        tools=tools,
        tool_choice="auto",
    )
    tool_calls = response.choices[0].message.tool_calls
    if not tool_calls:
        return None
    if len(tool_calls) != 1:
        raise ValueError("The planner selected more than one tool.")

    try:
        function = tool_calls[0].function
        arguments = json.loads(function.arguments)
    except json.JSONDecodeError as error:
        raise ValueError("The planner returned invalid JSON tool arguments.") from error
    if not isinstance(arguments, dict):
        raise ValueError("The planner's tool arguments must be a JSON object.")
    return function.name, arguments
