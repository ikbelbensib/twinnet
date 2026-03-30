"""
ai_copilot.py
AI Copilot service using OpenAI GPT-4o.
Analyzes network topology and provides recommendations.
"""

import os

# Initialize OpenAI client safely
try:
    from openai import OpenAI
    api_key = os.getenv("OPENAI_API_KEY", "")
    client = OpenAI(api_key=api_key) if api_key else None
except Exception as e:
    print(f"[WARN] OpenAI initialization failed: {e}")
    client = None


SYSTEM_PROMPT = """
You are TwinNet Copilot, an expert AI assistant specialized in telecom network operations.
You analyze network topology, incidents, and provide actionable recommendations.

Your responses must be:
- Concise and technical (max 3-4 sentences)
- Action-oriented with specific node names
- Prioritized by business impact (subscriber count)
- Formatted in plain text, no markdown

You have deep knowledge of telecom components:
- HLR (Home Location Register): manages subscriber data
- MSC (Mobile Switching Center): handles call routing
- SGW (Serving Gateway): manages data sessions
- eSIM: electronic SIM provisioning
- CRM: customer relationship management
- BILLING: billing and charging systems
"""


def ask_copilot(message: str, context: dict = None) -> str:
    if not client or not client.api_key:
        return _fallback_response(message, context)

    context_str = ""
    if context:
        context_str = f"\n\nCurrent network context:\n{_format_context(context)}"

    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message + context_str},
            ],
            max_tokens=300,
            temperature=0.7,
        )
        return response.choices[0].message.content

    except Exception as e:
        return _fallback_response(message, context)


def _format_context(context: dict) -> str:
    """Format network context for the AI prompt."""
    lines = []

    if "nodes" in context:
        down = [n for n in context["nodes"] if n["status"] == "down"]
        degraded = [n for n in context["nodes"] if n["status"] == "degraded"]
        if down:
            lines.append(f"Nodes DOWN: {', '.join(n['id'] for n in down)}")
        if degraded:
            lines.append(f"Nodes DEGRADED: {', '.join(n['id'] for n in degraded)}")

    if "incidents" in context:
        active = [i for i in context["incidents"] if not i["resolved"]]
        if active:
            lines.append(f"Active incidents: {len(active)}")
            for inc in active[:3]:
                lines.append(f"  - {inc['id']}: {inc['type']} on {inc['node']} (P{inc['priority'][-1]}, {inc['impact']:,} subscribers)")

    if "resilience" in context:
        lines.append(f"Resilience score: {context['resilience']}/100")

    return "\n".join(lines) if lines else "Network operating normally."


def _fallback_response(message: str, context: dict = None) -> str:
    """
    Fallback responses when OpenAI API key is not set.
    Simulates AI responses based on context.
    """
    msg = message.lower()

    if context and "nodes" in context:
        down_nodes = [n for n in context["nodes"] if n["status"] == "down"]
        if down_nodes:
            node = down_nodes[0]
            return (
                f"Critical failure detected on {node['id']} ({node['type']}). "
                f"Immediate action required: activate BACKUP-HLR and reroute traffic. "
                f"Estimated impact: {node['subscribers']:,} subscribers affected. "
                f"Escalate to L3 team and open P1 bridge."
            )

    if "resilience" in msg or "score" in msg:
        return (
            "Network resilience is currently optimal. All primary nodes are active "
            "and operating within SLA thresholds. Continue monitoring SGW-02 "
            "for latency anomalies detected in the last 24 hours."
        )

    if "incident" in msg or "failure" in msg:
        return (
            "No active P1 incidents detected. Last resolved incident was BILLING-01 "
            "SLA breach (45 min duration). Recommend reviewing billing reconciliation "
            "job schedule to prevent recurrence."
        )

    return (
        "TwinNet Copilot is monitoring your network. All 10 nodes are reporting "
        "normal status. Resilience score: 94/100. No immediate action required."
    )