from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class AgentMode(str, Enum):
    AUDIT = "audit"
    ROLEPLAY = "roleplay"


class RedlineProposal(BaseModel):
    clause_id: str
    clause_title: str
    original_text: str
    proposed_text: str
    risk_level: str = Field(description="low, medium, or high")
    rationale: str


class ConcessionFlag(BaseModel):
    timestamp: str
    user_statement: str
    warning: str
    leverage_delta: int


class NegotiationSessionState(BaseModel):
    session_id: str
    document_name: str = "Untitled Agreement"
    clauses: dict[str, str] = Field(default_factory=dict)
    mode: AgentMode = AgentMode.AUDIT
    leverage_score: int = Field(default=50, ge=0, le=100)
    redlines: List[RedlineProposal] = Field(default_factory=list)
    concessions: List[ConcessionFlag] = Field(default_factory=list)
    active_clause_id: Optional[str] = None
