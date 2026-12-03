from datetime import datetime, timezone
from backend.app.core.state import (
    AgentMode,
    ConcessionFlag,
    NegotiationSessionState,
    RedlineProposal,
)


def set_active_clause(state: NegotiationSessionState, clause_id: str) -> str:
    if clause_id not in state.clauses:
        return f"Clause '{clause_id}' not found. Available: {list(state.clauses.keys())}"
    state.active_clause_id = clause_id
    return f"Focused on {clause_id}."


def switch_mode(state: NegotiationSessionState, mode: AgentMode) -> str:
    state.mode = mode
    return f"Switched session mode to {mode.value}."


def propose_redline(
    state: NegotiationSessionState,
    clause_id: str,
    clause_title: str,
    proposed_text: str,
    risk_level: str,
    rationale: str,
) -> RedlineProposal:
    original = state.clauses.get(clause_id, "Original clause text not loaded.")
    proposal = RedlineProposal(
        clause_id=clause_id,
        clause_title=clause_title,
        original_text=original,
        proposed_text=proposed_text,
        risk_level=risk_level.lower(),
        rationale=rationale,
    )
    state.redlines.append(proposal)
    state.active_clause_id = clause_id
    return proposal


def record_concession(
    state: NegotiationSessionState,
    user_statement: str,
    warning: str,
    leverage_delta: int,
) -> ConcessionFlag:
    new_score = max(0, min(100, state.leverage_score + leverage_delta))
    actual_delta = new_score - state.leverage_score
    state.leverage_score = new_score
    flag = ConcessionFlag(
        timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        user_statement=user_statement,
        warning=warning,
        leverage_delta=actual_delta,
    )
    state.concessions.append(flag)
    return flag
