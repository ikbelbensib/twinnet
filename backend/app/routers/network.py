"""
network.py
Router for network topology endpoints.
"""

from fastapi import APIRouter, HTTPException
from models import FailureSimulation
from services.network_engine import (
    get_topology,
    simulate_failure,
    restore_node,
    calculate_resilience,
)

router = APIRouter(prefix="/network", tags=["network"])


@router.get("/topology")
def topology():
    """Return the full network topology."""
    return get_topology()


@router.post("/simulate")
def simulate(payload: FailureSimulation):
    """Simulate a failure on a given node."""
    topology = get_topology()
    node_ids = [n["id"] for n in topology["nodes"]]

    if payload.node_id not in node_ids:
        raise HTTPException(status_code=404, detail=f"Node {payload.node_id} not found.")

    result = simulate_failure(payload.node_id, payload.failure_type)
    return result


@router.post("/restore/{node_id}")
def restore(node_id: str):
    """Restore a failed node."""
    topology = get_topology()
    node_ids = [n["id"] for n in topology["nodes"]]

    if node_id not in node_ids:
        raise HTTPException(status_code=404, detail=f"Node {node_id} not found.")

    return restore_node(node_id)


@router.get("/resilience")
def resilience():
    """Calculate and return the current resilience score."""
    return calculate_resilience()


@router.post("/reset")
def reset():
    """Reset the topology to its initial state."""
    from services.network_engine import load_topology
    load_topology()
    return {"message": "Topology reset to initial state."}