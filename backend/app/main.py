import asyncio
import time
from pathlib import Path as FilePath
from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from backend.app.agent import cancel_active_speech, generate_voice_reply_stream
from backend.app.config import settings
from backend.app.core.state import AgentMode, NegotiationSessionState
from backend.app.core.telemetry import TurnTrace
from backend.app.services.parser import extract_text_from_bytes, split_into_clauses
from backend.app.tools.negotiation_tools import switch_mode

app = FastAPI(title="ClauseGuard Voice API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],)
SESSIONS: dict[str, NegotiationSessionState] = {"default": NegotiationSessionState(session_id="default", document_name="Ready for Upload")}

class ModeRequest(BaseModel):
    session_id: str = "default"
    mode: AgentMode

class UtteranceRequest(BaseModel):
    session_id: str = "default"
    text: str

def get_or_create_session(session_id: str) -> NegotiationSessionState:
    if session_id not in SESSIONS:
        SESSIONS[session_id] = NegotiationSessionState(session_id=session_id)
    return SESSIONS[session_id]

@app.get("/health")
async def health():
    return {"status": "ok", "sessions": len(SESSIONS)}

@app.post("/api/contracts/load-sample")
async def load_sample(session_id: str = "default"):
    sample = FilePath(__file__).resolve().parent.parent.parent / "sample_contracts" / "startup_offer_trap.txt"
    state = get_or_create_session(session_id)
    state.document_name = "startup_offer_trap.txt"
    state.clauses = split_into_clauses(sample.read_text(encoding="utf-8"))
    state.active_clause_id = next(iter(state.clauses), None)
    return state

@app.post("/api/contracts/upload")
async def upload_contract(file: UploadFile = File(...), session_id: str = "default"):
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    clauses = split_into_clauses(extract_text_from_bytes(raw, file.filename or "contract.txt"))
    if not clauses:
        raise HTTPException(status_code=400, detail="Could not extract clauses from contract")
    state = get_or_create_session(session_id)
    state.document_name = file.filename or "Uploaded Contract"
    state.clauses = clauses
    state.active_clause_id = next(iter(clauses), None)
    return state

@app.post("/api/session/mode")
async def update_mode(req: ModeRequest):
    state = get_or_create_session(req.session_id)
    switch_mode(state, req.mode)
    return state

@app.post("/api/session/turn")
async def run_text_turn(req: UtteranceRequest):
    state = get_or_create_session(req.session_id)
    trace = TurnTrace(turn_id=1, speech_end_ts=time.perf_counter())
    chunks = []
    async for token in generate_voice_reply_stream(state, req.text.strip()):
        trace.mark_first_llm_token()
        trace.mark_first_audio_byte()
        chunks.append(token)
    return {"reply": "".join(chunks).strip(), "ttfa_ms": trace.ttfa_ms, "state": state.model_dump(mode="json")}

@app.get("/api/session/{session_id}")
async def get_session(session_id: str):
    return get_or_create_session(session_id)

@app.websocket("/ws/voice/{session_id}")
async def voice_ws(websocket: WebSocket, session_id: str):
    await websocket.accept()
    state = get_or_create_session(session_id)
    active_speech_task: asyncio.Task | None = None
    turn_counter = 0
    async def stream_response(utterance: str, trace: TurnTrace) -> None:
        nonlocal active_speech_task
        try:
            async for token in generate_voice_reply_stream(state, utterance):
                trace.mark_first_llm_token()
                trace.mark_first_audio_byte()
                await websocket.send_json({"type": "agent_token", "token": token})
            await websocket.send_json({"type": "turn_complete", "ttfa_ms": trace.ttfa_ms, "state": state.model_dump(mode="json")})
        except asyncio.CancelledError:
            await websocket.send_json({"type": "barge_in_ack", "state": state.model_dump(mode="json")})
            raise
    try:
        while True:
            msg = await websocket.receive_json()
            event_type = msg.get("type")
            if event_type == "barge_in":
                await cancel_active_speech(active_speech_task)
            elif event_type == "user_utterance":
                await cancel_active_speech(active_speech_task)
                turn_counter += 1
                trace = TurnTrace(turn_id=turn_counter, speech_end_ts=time.perf_counter())
                utterance = msg.get("text", "").strip()
                if utterance:
                    active_speech_task = asyncio.create_task(stream_response(utterance, trace))
    except WebSocketDisconnect:
        await cancel_active_speech(active_speech_task)
