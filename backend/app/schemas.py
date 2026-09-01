from datetime import datetime
from pydantic import BaseModel, Field


class Evidence(BaseModel):
    path: str
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    excerpt: str


class FindingOut(BaseModel):
    id: int
    category: str
    severity: str
    title: str
    explanation: str
    confidence: str
    evidence: list[Evidence]
    model_config = {"from_attributes": True}


class RepositoryOut(BaseModel):
    id: int
    name: str
    source_type: str
    status: str
    created_at: datetime
    model_config = {"from_attributes": True}


class InventoryItem(BaseModel):
    language: str
    files: int
    lines: int


class SearchHit(BaseModel):
    path: str
    start_line: int
    end_line: int
    excerpt: str
    score: int


class GraphNode(BaseModel):
    id: str
    kind: str


class GraphEdge(BaseModel):
    source: str
    target: str
    relation: str


class GraphOut(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
