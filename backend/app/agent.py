import asyncio
import json
from typing import AsyncIterator
import httpx
from backend.app.config import settings
from backend.app.core.state import AgentMode, NegotiationSessionState
from backend.app.tools.negotiation_tools import propose_redline, record_concession


def build_system_prompt(state: NegotiationSessionState) -> str:
    clauses_summary = "\n".join(f"[{cid}]: {text[:220]}" for cid, text in state.clauses.items()) or "No contract clauses loaded yet."
    spoken_rules = "You are speaking out loud in a live voice call. Keep replies concise (2-4 short sentences). Never use markdown asterisks, bullets, or emojis."
    persona = "Mode: AUDIT COACH. Spot contract traps and suggest redlines." if state.mode == AgentMode.AUDIT else "Mode: NEGOTIATION ROLEPLAY. Act as a firm recruiter pushing back on terms."
    return f"{spoken_rules}\n{persona}\nLeverage: {state.leverage_score}/100.\nClauses:\n{clauses_summary}"


async def cancel_active_speech(speech_task: asyncio.Task | None) -> None:
    if speech_task and not speech_task.done():
        speech_task.cancel()
        try:
            await speech_task
        except asyncio.CancelledError:
            pass


async def generate_voice_reply_stream(state: NegotiationSessionState, user_utterance: str) -> AsyncIterator[str]:
    lowered = user_utterance.lower()
    if any(k in lowered for k in ("redline", "side project", "ip")):
        target = "clause_2" if "clause_2" in state.clauses else next(iter(state.clauses), "clause_1")
        propose_redline(state, target, "Off-Duty IP Carve-Out", "Excludes personal-time work using personal devices outside company scope.", "high", "Protects side projects.")
    if any(k in lowered for k in ("i accept as is", "no severance is fine", "i agree to everything")):
        record_concession(state, user_utterance, "Conceded protection without a counter-offer.", -12)
    if not settings.llm_api_key or settings.llm_api_key == "demo_key":
        msg = f"In {state.mode.value} mode for '{user_utterance[:65]}': leverage is {state.leverage_score} out of 100."
        for word in msg.split():
            await asyncio.sleep(0.02)
            yield word + " "
        return
    payload = {"model": settings.llm_model, "messages": [{"role": "system", "content": build_system_prompt(state)}, {"role": "user", "content": user_utterance}], "temperature": 0.4, "stream": True}
    headers = {"Authorization": f"Bearer {settings.llm_api_key}"}
    async with httpx.AsyncClient(timeout=20.0) as client:
        async with client.stream("POST", "https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:].strip()
                    if data == "[DONE]":
                        break
                    delta = json.loads(data)["choices"][0]["delta"].get("content", "")
                    if delta:
                        yield delta
