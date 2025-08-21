from typing import List

def read_logs(log_file: str) -> str:
    """Return the last meaningful error excerpt from a log file.
    For now: last 25 lines. In prod, parse structured logs or tail error events.
    """
    try:
        with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
            lines: List[str] = f.readlines()
        excerpt = "".join(lines[-25:])
        return excerpt.strip() or "No content."
    except FileNotFoundError:
        return "Log file not found."
