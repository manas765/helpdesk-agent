import asyncio, base64, io, os
import streamlit as st
from gtts import gTTS
from langchain_google_genai import ChatGoogleGenerativeAI
from agent import ask
from guardrails import redact

st.title("HR/IT Helpdesk")
audio = st.audio_input("Ask by voice")
text = st.chat_input("Or type a question")
q = text
if not q and audio:
    q = ChatGoogleGenerativeAI(model=os.environ["LLM_MODEL"]).invoke([("user", [
        {"type": "text", "text": "Transcribe this audio. Return only the words."},
        {"type": "audio", "base64": base64.b64encode(audio.getvalue()).decode(), "mime_type": "audio/wav"},
    ])]).text
if q:
    st.chat_message("user").write(redact(q))
    a = asyncio.run(ask(q))
    st.chat_message("assistant").write(a)
    buf = io.BytesIO()
    gTTS(a.split("\n\nSources")[0]).write_to_fp(buf)
    st.audio(buf.getvalue(), format="audio/mp3", autoplay=True)