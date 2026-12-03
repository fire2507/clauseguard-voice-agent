from backend.app.core.state import AgentMode, NegotiationSessionState
from backend.app.tools.negotiation_tools import propose_redline, record_concession, switch_mode


def test_redline_and_leverage_clamping():
    state = NegotiationSessionState(session_id="s1", clauses={"clause_2": "All IP assigned forever."})
    switch_mode(state, AgentMode.ROLEPLAY)
    assert state.mode == AgentMode.ROLEPLAY

    redline = propose_redline(
        state=state,
        clause_id="clause_2",
        clause_title="IP Carve-Out",
        proposed_text="Excludes pre-existing and off-duty side projects unrelated to company business.",
        risk_level="high",
        rationale="Broad all-IP assignment captures unrelated personal projects.",
    )
    assert len(state.redlines) == 1
    assert redline.clause_id == "clause_2"

    flag = record_concession(state, "Sure, I will waive severance", "Giving up severance removes downside protection", -80)
    assert state.leverage_score == 0
    assert flag.leverage_delta == -50
