import json
from typing import Dict, Any

def search_company_kb(query: str) -> str:
    """Simulates searching an internal company knowledge base for policies, templates, or technical specs."""
    query_lower = query.lower()
    mock_kb = {
        "cloud": "Company Policy CLD-01: All cloud infrastructure must use multi-region AWS deployment with Terraform and 99.99% uptime SLAs.",
        "security": "Security Standard SEC-04: Mandatory SOC2 compliance, AES-256 encryption at rest, and TLS 1.3 in transit.",
        "budget": "Financial SOP FIN-02: Software engineering projects above $50k require CFO sign-off and a 15% contingency buffer.",
        "sop": "Standard SOP Format: Must include Purpose, Scope, Responsibilities, Step-by-Step Procedure, and Emergency Escalation Contacts."
    }
    for key, val in mock_kb.items():
        if key in query_lower:
            return val
    return "No specific internal policy found. Apply general industry best practices."

def calculate_budget_estimate(hours: int, hourly_rate: int = 150) -> str:
    """Calculates project costs and adds mandatory 15% contingency."""
    base = hours * hourly_rate
    contingency = int(base * 0.15)
    total = base + contingency
    return f"Base Cost: ${base:,} ({hours} hrs @ ${hourly_rate}/hr). Contingency (15%): ${contingency:,}. Total Estimated Budget: ${total:,}."

# Registry map for dynamic execution
TOOL_REGISTRY = {
    "search_company_kb": search_company_kb,
    "calculate_budget_estimate": calculate_budget_estimate
}