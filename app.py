import streamlit as st

from rbi_assistant import config
from rbi_assistant.agent import Agent
from rbi_assistant.llm import make_client
from rbi_assistant.store import ChromaStore

st.set_page_config(page_title="RBI Circular Assistant", layout="wide")
st.title("RBI Circular Assistant")
st.caption("Answers come only from the ingested documents and carry citations. "
           "Not legal or compliance advice.")


@st.cache_resource
def get_agent():
    return Agent(make_client(), ChromaStore(config.CHROMA_PATH))


if "chat" not in st.session_state:
    st.session_state.chat = []

for role, text, trace in st.session_state.chat:
    with st.chat_message(role):
        st.markdown(text)
        if trace:
            with st.expander("Agent steps"):
                st.json(trace)

if q := st.chat_input("Ask about NBFC lending rules, or describe a loan case"):
    st.session_state.chat.append(("user", q, None))
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            r = get_agent().ask(q)
        st.markdown(r.answer)
        st.caption(f"{r.steps} steps, {r.tokens} tokens, status: {r.stop_reason}")
        with st.expander("Agent steps"):
            st.json(r.trace)
    st.session_state.chat.append(("assistant", r.answer, r.trace))
