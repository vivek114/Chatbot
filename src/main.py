import argparse
from orchestrator.incident_graph import run_incident_pipeline
from utils.env import load_env

def main():
    load_env()
    parser = argparse.ArgumentParser(description="Run Agentic AI Incident Bot")
    parser.add_argument("--logs", required=True, help="Path to the log file")
    args = parser.parse_args()
    result = run_incident_pipeline(log_file=args.logs)

    print("\n✅ Incident processed.")
    print("Jira Issue Key:", result.get("jira_key"))
    print("RCA:", result.get("rca"))

if __name__ == "__main__":
    main()
