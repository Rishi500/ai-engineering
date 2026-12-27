# First AI Agent

This example uses an LLM planner to select one tool from a small allowlist:

- `get_date_time` returns the current local date and time.
- `read_file_contents` reads a UTF-8 text file selected from the request or entered when prompted.
- `run_computation` asks the model to write a short Python program for a computation, validates it against an allowlist, and runs it with a timeout. It supports arithmetic, loops, simple functions, and selected math/statistics functions; it rejects imports, file/network access, attributes, and other Python constructs.
- `none` means no tool is needed.

The CLI displays the planner's selected tool and shows generated computation
code before running it. Tools run locally. Computation code is executed in a
separate Python process with a five-second timeout; it is not a general-purpose
Python sandbox. The selected tool's name and result, together with the original
request, are then sent to the LLM to produce a natural-language answer.

Copy `.env.example` to `.env` and set `API_KEY`, `BASE_URL`, and `MODEL`. Run
from this directory with `python hello_ai.py`; the environment needs the same
`openai` and `python-dotenv` packages as `first-ai-assistant`.
