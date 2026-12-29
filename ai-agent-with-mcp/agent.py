from typing import Any

from mcp_manager import MCPManager
from planner import plan_tool_call


class AIAgent:
    def __init__(
        self,
        client: Any,
        model: str,
        mcp_manager: MCPManager,
        tools: list[dict[str, Any]],
        system_prompt: str,
    ) -> None:
        self._client = client
        self._model = model
        self._mcp_manager = mcp_manager
        self._tools = tools
        self._system_prompt = system_prompt
        self._history: list[dict[str, str]] = []

    async def respond(self, user_input: str) -> str:
        planned_call = plan_tool_call(
            self._client, self._model, user_input, self._history, self._tools
        )
        turn_input = user_input
        if planned_call is not None:
            tool_name, arguments = planned_call
            print(f"🧭 Plan: Use MCP tool '{tool_name}'.")
            result = await self._mcp_manager.execute_tool(tool_name, arguments)
            result_text = _format_tool_result(result)
            turn_input = (
                f"User question: {user_input}\n"
                f"Tool result: {result_text}"
            )
        else:
            print("🧭 Plan: No MCP tool needed; answer directly.")

        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": self._system_prompt},
                *self._history,
                {"role": "user", "content": turn_input},
            ],
        )
        answer = response.choices[0].message.content
        if answer is None:
            raise ValueError("The model returned an empty response.")

        self._history.extend(
            [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": answer},
            ]
        )
        return answer


def _format_tool_result(result: Any) -> str:
    if isinstance(result, str):
        return result
    text_blocks = [
        block.text for block in result.content if hasattr(block, "text")
    ]
    return "\n".join(text_blocks) if text_blocks else str(result)
