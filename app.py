"""Streamlit web interface for the Rule-Based Study & FAQ Chatbot."""

import json
from pathlib import Path
import streamlit as st

from src.bot_engine import FAQChatbot

DEFAULT_DATASET = Path(__file__).resolve().parent / "data" / "faq_dataset.json"


@st.cache_resource
def load_bot(dataset_path: Path = DEFAULT_DATASET) -> FAQChatbot:
    """Load the FAQ chatbot once and cache it across Streamlit reruns."""
    return FAQChatbot(dataset_path)


def main() -> None:
    st.set_page_config(page_title="CampusFAQ Bot", page_icon="🎓", layout="centered")

    try:
        bot = load_bot()
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        st.error(f"Failed to load dataset: {exc}")
        st.stop()

    st.title(f"🎓 {bot.bot_name}")
    st.caption("Ask about your CSE syllabus, lab rules, exams, attendance, or college clubs.")

    with st.sidebar:
        st.header("Topics")
        topics = bot.list_topics()
        if topics:
            for topic in topics:
                st.markdown(f"- `{topic}`")
        else:
            st.write("No topics configured.")

        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "tag": "greeting",
                "score": 0,
                "content": "Hello! Type a question below to get started.",
            }
        ]

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("tag") not in {None, "greeting"}:
                st.caption(f"Intent: `{msg['tag']}` | Score: `{msg['score']}`")

    prompt = st.chat_input("Ask a question about syllabus, exams, attendance, labs, or clubs...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        result = bot.reply(prompt)
        with st.chat_message("assistant"):
            st.markdown(result.response)
            st.caption(f"Intent: `{result.tag}` | Score: `{result.score}`")

        st.session_state.messages.append(
            {
                "role": "assistant",
                "tag": result.tag,
                "score": result.score,
                "content": result.response,
            }
        )


if __name__ == "__main__":
    main()