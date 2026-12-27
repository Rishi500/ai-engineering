from typing import Dict, List
from pathlib import Path

from tools import get_date_time, read_file_contents


def _find_file_path(question: str):
    for token in reversed(question.split()):
        file_path = token.strip("\"'`.,!?;:()[]{}")
        suffix = Path(file_path).suffix
        if suffix and suffix[1:].isalnum():
            return file_path
    return None


def prepare_model_turn(question: str, messages: List[Dict[str, str]]) -> bool:
    """Run matching local tools and prepare the conversation for the model."""
    question_lower = question.lower()

    if "time" in question_lower:
        messages.append({"role": "user", "content": question})
        print("🔧 Calling get_date_time tool...")
        result = f"The current date and time is {get_date_time()}."
        messages.append({"role": "assistant", "content": result})
        print(f"\n✨ Answer:\n{result}\n")
        return False

    user_message = question
    if "summarize" in question_lower or "explain" in question_lower:
        file_path = _find_file_path(question)
        if not file_path:
            file_path = input("📄 File path: ").strip()
        if not file_path:
            print("A file path is required for summarize/explain requests.\n")
            return False

        print("🔧 Calling read_file_contents tool...")
        try:
            file_contents = read_file_contents(file_path)
        except (OSError, UnicodeError) as error:
            print(f"Could not read {file_path}: {error}\n")
            return False

        user_message = (
            f"{question}\n\n"
            f"File contents from {file_path}:\n{file_contents}"
        )

    messages.append({"role": "user", "content": user_message})
    return True
