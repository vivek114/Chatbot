from tools import logs, signature, code_search, rca, jira
from utils.helpers import safe_labels

def run_incident_pipeline(log_file: str) -> dict:
    """Run the end-to-end incident handling pipeline."""
    log_excerpt = logs.read_logs(log_file)
    error_sig = signature.extract_signature(log_excerpt)
    code_hits = code_search.search_code_from_logs(log_excerpt)

    rca_json = rca.generate_rca(log_excerpt, error_sig, code_hits)

    summary = f"[Auto] {rca_json.get('likely_cause','Error detected')[:120]}"
    description = (
        "h2. Auto-generated RCA\n\n"
        f"*Error Signature:* {error_sig}\n\n"
        f"*Logs:*\n{{code}}\n{log_excerpt}\n{{code}}\n\n"
        f"*Root Cause:* {rca_json.get('likely_cause')}\n"
        f"*Why Now:* {rca_json.get('why_now')}\n"
        f"*Suggested Fix:* {rca_json.get('suggested_fix')}\n"
        f"*Suspected Files:* {', '.join(rca_json.get('suspected_files', []))}\n"
        f"*Owner Component:* {rca_json.get('owner_component')}\n"
    )
    labels = safe_labels([
        "auto-incident",
        rca_json.get("owner_component") or "unknown-component"
    ])

    jira_key = jira.create_issue(summary=summary, description=description, labels=labels)

    return {
        "logs_excerpt": log_excerpt,
        "error_sig": error_sig,
        "code_hits": code_hits,
        "rca": rca_json,
        "jira_key": jira_key,
    }
