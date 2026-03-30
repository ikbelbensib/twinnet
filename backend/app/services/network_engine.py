"""
network_engine.py
Core engine for network topology management and failure simulation.
"""

import json
import os
import random
from datetime import datetime
from models import Node, Edge, Incident, Topology, ResilienceScore, NodeStatus

TOPOLOGY_PATH = os.path.join(os.path.dirname(__file__), "../../data/topology.json")

# In-memory state
_topology: dict = {}
_active_failures: dict = {}


def load_topology() -> dict:
    global _topology
    with open(TOPOLOGY_PATH, "r", encoding="utf-8") as f:
        _topology = json.load(f)
    return _topology


def get_topology() -> dict:
    if not _topology:
        load_topology()
    return _topology


def get_node(node_id: str) -> dict | None:
    topology = get_topology()
    for node in topology["nodes"]:
        if node["id"] == node_id:
            return node
    return None


def simulate_failure(node_id: str, failure_type: str = "SERVICE_DOWN") -> dict:
    """
    Simulate a failure on a node and propagate impact to connected nodes.
    Returns the list of affected nodes.
    """
    topology = get_topology()
    affected = []

    # Mark the primary node as down
    for node in topology["nodes"]:
        if node["id"] == node_id:
            node["status"] = "down"
            affected.append(node_id)

    # Find connected nodes and degrade them
    for edge in topology["edges"]:
        connected = None
        if edge["source"] == node_id:
            connected = edge["target"]
        elif edge["target"] == node_id:
            connected = edge["source"]

        if connected:
            for node in topology["nodes"]:
                if node["id"] == connected and node["status"] == "active":
                    node["status"] = "degraded"
                    affected.append(connected)

    # Register the failure
    incident_id = f"INC-{random.randint(100, 999)}"
    new_incident = {
        "id": incident_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "node": node_id,
        "priority": "P1",
        "type": failure_type,
        "impact": sum(
            n["subscribers"] for n in topology["nodes"]
            if n["id"] in affected
        ),
        "resolved": False,
        "duration_minutes": 0,
    }
    topology["incidents"].append(new_incident)
    _active_failures[node_id] = new_incident

    return {
        "incident": new_incident,
        "affected_nodes": affected,
    }


def restore_node(node_id: str) -> dict:
    """Restore a failed node back to active status."""
    topology = get_topology()

    for node in topology["nodes"]:
        if node["id"] == node_id:
            node["status"] = "active"

    # Re-check degraded nodes — restore if all their connections are back
    for node in topology["nodes"]:
        if node["status"] == "degraded":
            connected_down = False
            for edge in topology["edges"]:
                neighbor = None
                if edge["source"] == node["id"]:
                    neighbor = edge["target"]
                elif edge["target"] == node["id"]:
                    neighbor = edge["source"]
                if neighbor:
                    n = get_node(neighbor)
                    if n and n["status"] == "down":
                        connected_down = True
                        break
            if not connected_down:
                node["status"] = "active"

    # Resolve the incident
    if node_id in _active_failures:
        _active_failures[node_id]["resolved"] = True
        del _active_failures[node_id]

    return {"restored": node_id, "status": "active"}


def calculate_resilience() -> ResilienceScore:
    """Calculate the current resilience score of the network."""
    topology = get_topology()
    nodes = topology["nodes"]

    total = len(nodes)
    active = sum(1 for n in nodes if n["status"] == "active")
    down = sum(1 for n in nodes if n["status"] == "down")
    degraded = sum(1 for n in nodes if n["status"] == "degraded")

    affected_subscribers = sum(
        n["subscribers"] for n in nodes
        if n["status"] in ["down", "degraded"]
    )

    critical = sum(
        1 for i in topology["incidents"]
        if i["priority"] == "P1" and not i["resolved"]
    )

    # Score formula
    score = max(0, round(
        (active / total * 60) +
        (max(0, total - down - degraded) / total * 40) -
        (critical * 8)
    , 1))

    if score >= 85:
        details = "Network operating normally. All critical nodes stable."
    elif score >= 60:
        details = f"{degraded} node(s) degraded. Monitor closely."
    else:
        details = f"Critical state — {down} node(s) down, {affected_subscribers:,} subscribers affected."

    return ResilienceScore(
        score=score,
        active_nodes=active,
        total_nodes=total,
        affected_subscribers=affected_subscribers,
        critical_incidents=critical,
        details=details,
    )