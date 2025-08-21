def safe_labels(labels):
    """Sanitize Jira labels (lowercase, dash-only chars)."""
    out = []
    for l in labels:
        if not l:
            continue
        l2 = ''.join(ch if ch.isalnum() or ch in ('-', '_') else '-' for ch in str(l).lower())
        out.append(l2[:255])
    # de-dup preserving order
    seen = set()
    uniq = []
    for x in out:
        if x in seen:
            continue
        seen.add(x)
        uniq.append(x)
    return uniq[:10]
