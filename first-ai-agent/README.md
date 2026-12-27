# First AI Agent

This example uses an LLM planner to select one tool from a small allowlist:

- `get_date_time` returns the current local date and time.
- `read_file_contents` reads a UTF-8 text file selected from the request or entered when prompted.
- `none` means no tool is needed.

The selected tool runs locally. Its name and result, together with the original
request, are then sent to the LLM to produce a natural-language answer.

Copy `.env.example` to `.env` and set `API_KEY`, `BASE_URL`, and `MODEL`. Run
from this directory with `python hello_ai.py`; the environment needs the same
`openai` and `python-dotenv` packages as `first-ai-assistant`.
