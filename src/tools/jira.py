import os
import requests

def _dry_run() -> bool:
    return os.getenv("DRY_RUN", "true").lower() in ("1","true","yes")

def create_issue(summary: str, description: str, labels=None, priority="Medium") -> str:
    """Create a Jira issue. Returns the key. In DRY_RUN, returns fake key."""
    labels = labels or []
    if _dry_run() or not all([os.getenv("JIRA_URL"), os.getenv("JIRA_EMAIL"), os.getenv("JIRA_API_TOKEN")]):
        print("\n--- DRY_RUN: Creating Jira Issue ---")
        print("Summary:", summary)
        print("Labels:", labels)
        print("Description (preview):\n", (description[:400] + '...') if len(description) > 400 else description)
        return "JIRA-DRYRUN-1"

    url = os.environ["JIRA_URL"].rstrip("/") + "/rest/api/3/issue"
    auth = (os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"])

    payload = {
      "fields": {
        "project": {"key": os.environ.get("JIRA_PROJECT", "ENG")},
        "summary": summary[:255],
        "description": description,
        "issuetype": {"name": "Bug"},
        "priority": {"name": priority},
        "labels": labels
      }
    }

    r = requests.post(url, auth=auth, json=payload, timeout=20)
    if r.status_code >= 300:
        raise RuntimeError(f"Jira API error: {r.status_code} {r.text}")
    return r.json().get("key", "UNKNOWN-KEY")
