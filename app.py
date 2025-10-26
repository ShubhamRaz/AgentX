import streamlit as st
import requests
import json
import uuid
import re
import time
from datetime import datetime

st.set_page_config(page_title="AgentX-v1", page_icon="💬")
st.header("AgentX-v1")
st.write("A simple local chatbot using Ollama and Streamlit made by Shubham")

# ------ SESSION INITIALIZATION ------
if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "chat_sessions" not in st.session_state:
    st.session_state["chat_sessions"] = {}
if "current_chat_id" not in st.session_state:
    first_chat_id = str(uuid.uuid4())
    st.session_state["current_chat_id"] = first_chat_id
    st.session_state["chat_sessions"][first_chat_id] = {
        "name": "Chat 1",
        "messages": [],
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

# ------ SIDEBAR ------
with st.sidebar:
    st.header("💬 Chat Sessions")
    if st.button("➕ New Chat", use_container_width=True):
        new_chat_id = str(uuid.uuid4())
        chat_number = len(st.session_state["chat_sessions"]) + 1
        st.session_state["current_chat_id"] = new_chat_id
        st.session_state["chat_sessions"][new_chat_id] = {
            "name": f"Chat {chat_number}",
            "messages": [],
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        st.session_state["messages"] = []
        st.rerun()

    st.divider()
    st.subheader("Previous Chats")
    for chat_id, chat_data in sorted(
        st.session_state["chat_sessions"].items(),
        key=lambda x: x[1]["created_at"],
        reverse=True,
    ):
        if st.button(
            f"💬 {chat_data['name']}",
            key=chat_id,
            use_container_width=True,
            type="primary" if chat_id == st.session_state["current_chat_id"] else "secondary"
        ):
            st.session_state["current_chat_id"] = chat_id
            st.session_state["messages"] = chat_data["messages"].copy()
            st.rerun()
        st.caption(f"{len(chat_data['messages'])} messages • {chat_data['created_at']}")

# ------ CLEAN LATEX/FORMATTING ------
def clean_math_symbols(text: str) -> str:
    text = re.sub(r"\\frac\{(.*?)\}\{(.*?)\}", r"\1 ÷ \2", text)
    text = re.sub(r"\\boxed\{(.*?)\}", r"\1", text)
    text = text.replace("\\times", "×").replace("\\div", "÷").replace("\\", "")
    text = re.sub(r"[\[\]\$]+", "", text)
    return text

# ------ DISPLAY FUNCTION ------
def display_blocks(markdown_text, container):
    blocks = markdown_text.split("\n\n")
    for block in blocks:
        if block.strip():
            container.markdown(block.strip())
            

# ------ DISPLAY EXISTING CHAT ------
current_chat = st.session_state["chat_sessions"][st.session_state["current_chat_id"]]
st.session_state["messages"] = current_chat["messages"]
st.subheader(f"📝 {current_chat['name']}")

for msg in st.session_state["messages"]:
    if msg["role"] == "user":
        st.markdown(f"🧑 **You:** {msg['content']}")
    else:
        if msg.get("think"):
            with st.expander("🧠 Thoughts", expanded=False):
                st.markdown(f"<div style='color:gray;'>{msg['think']}</div>", unsafe_allow_html=True)
        display_blocks(msg["visible"], st)

# ------ USER INPUT ------
user_input = st.chat_input("Type your message:")

if user_input:
    # Append user's message to session state first
    st.session_state["messages"].append({"role": "user", "content": user_input})
    st.session_state["chat_sessions"][st.session_state["current_chat_id"]]["messages"] = st.session_state["messages"]
    st.markdown(f"🧑 **You:** {user_input}")

    spinner_placeholder = st.empty()
    think_placeholder = st.empty()
    ans_placeholder = st.empty()

    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": "deepseek-r1:1.5b", "prompt": user_input, "stream": True},
            stream=True,
            timeout=60,
        )
        partial_output = ""
        think_done = False
        think_text = None
        display_text = ""  # Accumulate visible text

        for line in response.iter_lines():
            if not line:
                continue
            try:
                data = json.loads(line.decode("utf-8"))
                if "response" in data:
                    chunk = data["response"]
                    partial_output += chunk

                    if "<think>" in partial_output and not think_done:
                        spinner_placeholder.markdown("🤔 *Thinking...*")

                    think_match = re.search(r"<think>(.*?)</think>", partial_output, re.DOTALL)
                    if think_match and not think_done:
                        spinner_placeholder.empty()
                        extracted = think_match.group(1).strip()
                        if extracted and len(extracted.replace("\n", "").strip()) > 10:
                            think_text = clean_math_symbols(extracted)
                            with think_placeholder.expander("🧠 Model’s Thought Process", expanded=True):
                                st.markdown(f"<div style='color:gray;'>{think_text}</div>", unsafe_allow_html=True)
                            time.sleep(0.5)
                        think_done = True

                    temp_visible = re.sub(r"<think>.*?</think>", "", partial_output, flags=re.DOTALL)
                    temp_visible = clean_math_symbols(temp_visible)
                    display_text = temp_visible.replace("\n", "\n\n")
                    ans_placeholder.markdown(display_text)
                    time.sleep(0.03)

                if data.get("done"):
                    spinner_placeholder.empty()
                    break
            except json.JSONDecodeError:
                continue

        full_reply = partial_output.strip() or "(No response received.)"

    except requests.exceptions.RequestException as e:
        full_reply = f"⚠️ Error connecting to Ollama: {e}"

    visible_reply = re.sub(r"<think>.*?</think>", "", full_reply, flags=re.DOTALL)
    visible_reply = clean_math_symbols(visible_reply)
    if think_text:
        think_text = clean_math_symbols(think_text)

    # FINAL: Append the assistant's message, update chat session state
    st.session_state["messages"].append({
        "role": "assistant",
        "visible": visible_reply,
        "think": think_text,
    })
    st.session_state["chat_sessions"][st.session_state["current_chat_id"]]["messages"] = st.session_state["messages"]
    # No rerun here; app state is preserved

    ans_placeholder.markdown(visible_reply)
