from datetime import datetime
from pathlib import Path


def get_date_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def read_file_contents(file_path: str) -> str:
    return Path(file_path).read_text(encoding="utf-8")

