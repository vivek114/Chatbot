import os, json
from orchestrator.incident_graph import run_incident_pipeline
from utils.env import load_env

def test_e2e_pipeline(tmp_path):
    load_env()
    os.environ["DRY_RUN"] = "true"  # force offline
    # create a sample log
    p = tmp_path / "log.txt"
    p.write_text("""
2025-08-19 10:22:03,910 ERROR java.lang.NullPointerException: Payment id is null
    at com.acme.payments.PaymentService.charge(PaymentService.java:92)
    at com.acme.checkout.CheckoutController.post(CheckoutController.java:47)
""".strip())

    result = run_incident_pipeline(log_file=str(p))
    # Assertions
    assert result.get("logs_excerpt")
    assert result.get("error_sig")
    assert result.get("code_hits")
    assert result.get("rca")
    assert isinstance(result["rca"], dict)
    assert result["jira_key"].startswith("JIRA-")
    assert "likely_cause" in result["rca"]
    assert "suggested_fix" in result["rca"]
