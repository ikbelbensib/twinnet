"""
incidents.py
Router for incidents and AI Copilot endpoints.
"""

from fastapi import APIRouter
from models import CopilotMessage
from services.network_engine import get_topology, calculate_resilience
from services.ai_copilot import ask_copilot

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("/")
def get_incidents():
    """Return all incidents from the topology."""
    topology = get_topology()
    return {
        "incidents": topology["incidents"],
        "total": len(topology["incidents"]),
        "active": sum(1 for i in topology["incidents"] if not i["resolved"]),
    }


@router.get("/active")
def get_active_incidents():
    """Return only unresolved incidents."""
    topology = get_topology()
    active = [i for i in topology["incidents"] if not i["resolved"]]
    return {
        "incidents": active,
        "total": len(active),
    }


@router.post("/copilot")
def copilot(payload: CopilotMessage):
    """
    Send a message to the AI Copilot.
    Automatically injects current network context.
    """
    topology = get_topology()
    resilience = calculate_resilience()

    context = {
        "nodes": topology["nodes"],
        "incidents": topology["incidents"],
        "resilience": resilience.score,
    }

    if payload.context:
        context.update(payload.context)

    response = ask_copilot(payload.message, context)
    return {
        "response": response,
        "resilience_score": resilience.score,
    }