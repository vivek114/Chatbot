import hashlib
import re

EXC_RE = re.compile(r'(\w+Exception|\w+Error)')

def extract_signature(log_excerpt: str) -> str:
    """Create a stable signature from error type + first significant line."""
    first_line = next((l for l in log_excerpt.splitlines() if l.strip()), "")[:200]
    match = EXC_RE.search(log_excerpt)
    exc = match.group(0) if match else "UnknownError"
    core = f"{exc}:{first_line}"
    return hashlib.sha1(core.encode()).hexdigest()
