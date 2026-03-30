"""
models.py
Pydantic models for TwinNet API.
"""

from pydantic import BaseModel
from typing import Optional
from enum import Enum


class NodeStatus(str, Enum):
    ACTIVE = "active"
    DEGRADED = "degraded"
    DOWN = "down"
    STANDBY = "standby"


class NodeType(str, Enum):
    HLR = "HLR"
    MSC = "MSC"
    SGW = "SGW"
    ESIM = "ESIM"
    CRM = "CRM"
    BILLING = "BILLING"


class Node(BaseModel):
    id: str
    type: NodeType
    region: str
    status: NodeStatus
    subscribers: int
    x: float
    y: float
    z: float


class Edge(BaseModel):
    source: str
    target: str
    bandwidth: int


class Incident(BaseModel):
    id: str
    timestamp: str
    node: str
    priority: str
    type: str
    impact: int
    resolved: bool
    duration_minutes: int


class Topology(BaseModel):
    nodes: list[Node]
    edges: list[Edge]
    incidents: list[Incident]


class FailureSimulation(BaseModel):
    node_id: str
    failure_type: str = "SERVICE_DOWN"


class CopilotMessage(BaseModel):
    message: str
    context: Optional[dict] = None


class ResilienceScore(BaseModel):
    score: float
    active_nodes: int
    total_nodes: int
    affected_subscribers: int
    critical_incidents: int
    details: str