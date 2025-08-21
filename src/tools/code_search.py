import re
from typing import List, Dict

STACK_RE = re.compile(r'at\s+([\w\.]+)\.(\w+)\(([^:]+):(\d+)\)')

def search_code_from_logs(log_excerpt: str) -> List[Dict]:
    """Heuristic code search from stack traces.
    Returns a list of suspected file/function tuples. Replace with embeddings later.
    """
    hits = []
    for line in log_excerpt.splitlines():
        m = STACK_RE.search(line)
        if not m:
            continue
        pkg, func, file, line_no = m.groups()
        path_guess = f"src/{file}" if not file.startswith("src/") else file
        hits.append({
            "file": path_guess,
            "function": func,
            "reason": f"Found in stack: {pkg}.{func}:{line_no}",
        })
    if not hits:
        hits = [{
            "file": "unknown",
            "function": "unknown",
            "reason": "No stack frames parsed"
        }]
    # De-dup by file+function preserving order
    seen = set()
    uniq = []
    for h in hits:
        key = (h['file'], h['function'])
        if key in seen:
            continue
        seen.add(key)
        uniq.append(h)
    return uniq[:10]
