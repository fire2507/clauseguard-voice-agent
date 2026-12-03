import httpx
import streamlit as st
import streamlit.components.v1 as components

API_BASE = "http://localhost:8000"
SESSION_ID = "default"

st.set_page_config(page_title="ClauseGuard | Voice AI Contract Negotiator", layout="wide")


def get_session() -> dict:
    resp = httpx.get(f"{API_BASE}/api/session/{SESSION_ID}", timeout=5.0)
    resp.raise_for_status()
    return resp.json()


def speak_in_browser(text: str) -> None:
    escaped = text.replace("\\", "\\\\").replace("'", "\\'").replace("\n", " ")
    components.html(
        f"""
        <script>
        if ('speechSynthesis' in window) {{
            window.speechSynthesis.cancel();
            const u = new SpeechSynthesisUtterance('{escaped}');
            window.speechSynthesis.speak(u);
        }}
        </script>
        """,
        height=0,
    )


def stop_browser_speech() -> None:
    components.html(
        """
        <script>
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
        </script>
        """,
        height=0,
    )


if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_ttfa" not in st.session_state:
    st.session_state.last_ttfa = None

try:
    session = get_session()
except Exception:
    st.error("FastAPI backend is not reachable at http://localhost:8000. Start uvicorn first.")
    st.stop()

st.title("ClauseGuard — Real-Time Contract & Negotiation Simulator")
st.caption(
    f"Active Document: **{session['document_name']}** | "
    f"Mode: **{session['mode'].upper()}** | "
    f"Last Turn TTFA: **{st.session_state.last_ttfa or '--'} ms**"
)

left_col, right_col = st.columns([1.25, 1])

with left_col:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("Load Sample Offer", use_container_width=True):
            httpx.post(f"{API_BASE}/api/contracts/load-sample", params={"session_id": SESSION_ID})
            st.rerun()
    with c2:
        if st.button("Audit Mode", type="primary" if session["mode"] == "audit" else "secondary", use_container_width=True):
            httpx.post(f"{API_BASE}/api/session/mode", json={"session_id": SESSION_ID, "mode": "audit"})
            st.rerun()
    with c3:
        if st.button("Roleplay Mode", type="primary" if session["mode"] == "roleplay" else "secondary", use_container_width=True):
            httpx.post(f"{API_BASE}/api/session/mode", json={"session_id": SESSION_ID, "mode": "roleplay"})
            st.rerun()
    with c4:
        if st.button("Barge In (Stop)", use_container_width=True):
            stop_browser_speech()
            st.toast("Agent speech interrupted.")

    uploaded = st.file_uploader("Upload Contract (.txt or .pdf)", type=["txt", "pdf"])
    if uploaded is not None and st.button("Parse Uploaded Contract"):
        files = {"file": (uploaded.name, uploaded.getvalue(), uploaded.type or "application/octet-stream")}
        httpx.post(f"{API_BASE}/api/contracts/upload", params={"session_id": SESSION_ID}, files=files)
        st.rerun()

    st.subheader("Live Negotiation Transcript")
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    audio_clip = st.audio_input("Optional: Record voice turn (or type below)")
    if audio_clip is not None:
        st.info("Audio captured. Enter or confirm your utterance below to dispatch to the agent.")

    user_text = st.chat_input("Ask about side projects, request a redline, or test 'I accept as is'...")
    if user_text:
        stop_browser_speech()
        st.session_state.messages.append({"role": "user", "content": user_text})
        resp = httpx.post(
            f"{API_BASE}/api/session/turn",
            json={"session_id": SESSION_ID, "text": user_text},
            timeout=25.0,
        )
        data = resp.json()
        reply = data["reply"]
        st.session_state.last_ttfa = data.get("ttfa_ms")
        st.session_state.messages.append({"role": "assistant", "content": reply})
        speak_in_browser(reply)
        st.rerun()

with right_col:
    st.metric("Negotiation Leverage Score", f"{session['leverage_score']} / 100")

    with st.expander(f"Loaded Clauses ({len(session.get('clauses', {}))})", expanded=False):
        for cid, text in session.get("clauses", {}).items():
            st.markdown(f"**{cid}**")
            st.write(text)

    st.subheader(f"Proposed Redlines ({len(session.get('redlines', []))})")
    for r in session.get("redlines", []):
        with st.container(border=True):
            st.markdown(f"**{r['clause_title']}** — `{r['risk_level'].upper()}`")
            st.write(r["proposed_text"])
            st.caption(r["rationale"])

    st.subheader(f"Concession Alerts ({len(session.get('concessions', []))})")
    for c in session.get("concessions", []):
        st.error(f"Delta {c['leverage_delta']}: {c['warning']} — \"{c['user_statement']}\"")