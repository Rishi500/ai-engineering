from datetime import datetime
from pathlib import Path


def get_date_time() -> str:
    now = datetime.now()
    time = now.strftime("%I:%M:%S %p").lstrip("0")
    return f"{now:%B} {now.day}, {now:%Y} at {time}"


def read_file_contents(file_path: str) -> str:
    return Path(file_path).read_text(encoding="utf-8")
