import os
from typing import List, Dict

def _fallback_rca(log_excerpt: str, error_sig: str, code_hits: List[Dict]) -> Dict:
    """Deterministic offline RCA for tests / no-internet envs."""
    suspected = [f"{h['file']}#{h['function']}" for h in code_hits if h.get('file') and h.get('function')]
    likely = "Null check missing" if "NullPointer" in log_excerpt or "null" in log_excerpt.lower() else "Unhandled error path"
    return {
        "likely_cause": likely,
        "why_now": "Triggered by recent input or code path; confirm recent changes around suspected functions.",
        "suggested_fix": "Add guards, validate inputs, and add a unit test to reproduce.",
        "suspected_files": suspected[:5],
        "owner_component": os.getenv("OWNER_COMPONENT_DEFAULT", "unknown"),
    }

def _use_openai() -> bool:
    key = os.getenv("OPENAI_API_KEY")
    return bool(key) and os.getenv("DRY_RUN", "true").lower() not in ("1","true","yes")

def _generate_with_openai(log_excerpt: str, error_sig: str, code_hits: List[Dict]) -> Dict:
    from langchain_openai import ChatOpenAI
    from langchain.prompts import ChatPromptTemplate
    from langchain.output_parsers import StructuredOutputParser, ResponseSchema

    response_schemas = [
        ResponseSchema(name="likely_cause", description="Most likely root cause"),
        ResponseSchema(name="why_now", description="Why this issue occurred now"),
        ResponseSchema(name="suggested_fix", description="Proposed fix or mitigation"),
        ResponseSchema(name="suspected_files", description="List of suspected files/functions"),
        ResponseSchema(name="owner_component", description="Team or component owning the code"),
    ]
    parser = StructuredOutputParser.from_response_schemas(response_schemas)

    llm = ChatOpenAI(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        temperature=0.2,
    )

    code_context = "\n".join([f"- {h['file']}#{h['function']} ({h['reason']})" for h in code_hits])

    prompt = ChatPromptTemplate.from_template(
        """You are an expert SRE/engineer. Provide JSON only.
Error Signature: {error_sig}
Logs:
{logs}
Relevant Code:
{code}

{format_instructions}
"""
    )

    messages = prompt.format_messages(
        error_sig=error_sig,
        logs=log_excerpt,
        code=code_context,
        format_instructions=parser.get_format_instructions(),
    )
    resp = llm.invoke(messages)
    return parser.parse(resp.content)

def generate_rca(log_excerpt: str, error_sig: str, code_hits: List[Dict]) -> Dict:
    """Public API: choose OpenAI or fallback."""
    try:
        if _use_openai():
            return _generate_with_openai(log_excerpt, error_sig, code_hits)
    except Exception as e:
        # Safety net: never fail RCA generation
        pass
    return _fallback_rca(log_excerpt, error_sig, code_hits)
