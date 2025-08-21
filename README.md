# Agentic AI Incident Bot

Production-ready skeleton that:
- Reads application logs
- Extracts error signature
- Searches code (simple heuristics; plug in embeddings later)
- Generates RCA via LLM (OpenAI) **or** deterministic fallback (no internet needed)
- Creates a Jira ticket (real API or DRY_RUN)
- Includes an end-to-end integration test

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

# Optional: set real keys for live calls
# export OPENAI_API_KEY=sk-...
# export JIRA_URL=https://yourcompany.atlassian.net
# export JIRA_EMAIL=you@company.com
# export JIRA_API_TOKEN=...

# DRY_RUN is default, so the demo works offline:
pytest -q
python src/main.py --logs sample.log
```

### Env Vars
- `OPENAI_API_KEY` (optional) — enables LLM RCA. Without it, a safe local fallback runs.
- `JIRA_URL`, `JIRA_EMAIL`, `JIRA_API_TOKEN`, `JIRA_PROJECT` (optional) — real Jira. Without these, DRY_RUN mode returns a fake key.
- `DRY_RUN` (default `true`) — force no external calls.
- `OWNER_COMPONENT_DEFAULT` — default owner string for RCA when unknown.

### Notes
- Replace `tools/code_search.py` with embeddings + vector DB in production.
- Add Slack in `tools/notify.py` if needed.
