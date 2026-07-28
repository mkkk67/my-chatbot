import streamlit as st
from groq import Groq
import re
from datetime import date

st.set_page_config(page_title="My AI Chatbot", page_icon="🤖", layout="wide")

# Special dates for themed backgrounds
today = date.today()
special_themes = {
    (8, 2): ("Friendship Day 💛", "#FFF3B0"),
    (12, 25): ("Merry Christmas 🎄", "#D7F0D7"),
    (1, 1): ("Happy New Year 🎉", "#D6E8FF"),
}
theme = special_themes.get((today.month, today.day))

if theme:
    label, color = theme
    st.markdown(f"<div style='background-color:{color};padding:10px;border-radius:10px;text-align:center;'><b>{label}</b></div>", unsafe_allow_html=True)

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

with st.sidebar:
    st.title("🤖 My Chatbot")
    if st.button("➕ New Chat"):
        st.session_state.messages = []
        st.session_state.setup_done = False
        st.rerun()
    st.markdown("---")
    st.caption("Just ask naturally — e.g. 'generate an image of a sunset'")

if "setup_done" not in st.session_state:
    st.session_state.setup_done = False

if not st.session_state.setup_done:
    st.title("Welcome! Let's get started")
    name = st.text_input("What's your name?")
    user_type = st.radio("Are you a...", ["Student", "Business", "Just curious"])

    if st.button("Start Chatting"):
        if name:
            st.session_state.user_name = name
            st.session_state.user_type = user_type
            st.session_state.setup_done = True
            st.session_state.messages = [
                {"role": "system", "content": f"You are a helpful assistant talking to {name}, who is a {user_type}. When asked to build something like a website or app, first ask 2-3 short clarifying questions (like multiple choice options) before giving the full solution, unless the request is already very specific. When asked to write code, respond with complete, working code in properly formatted code blocks."}
            ]
            st.rerun()
        else:
            st.warning("Please enter your name first.")

else:
    st.title(f"Hey {st.session_state.user_name} 👋")

    for msg in st.session_state.messages:
        if msg["role"] != "system":
            with st.chat_message(msg["role"]):
                if msg.get("type") == "image":
                    st.image(msg["content"])
                else:
                    st.write(msg["content"])

    user_input = st.chat_input("Type your message...")

    # Natural image detection - looks for phrases like "generate/make/create/draw an image/picture of X"
    image_pattern = r"(?:generate|make|create|draw|show me)\s+(?:an?\s+)?(?:image|picture|photo)\s+(?:of\s+)?(.+)"

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input, "type": "text"})
        with st.chat_message("user"):
            st.write(user_input)

        match = re.search(image_pattern, user_input, re.IGNORECASE)

        if match:
            prompt = match.group(1).strip()
            image_url = f"https://image.pollinations.ai/prompt/{prompt.replace(' ', '%20')}"
            st.session_state.messages.append({"role": "assistant", "content": image_url, "type": "image"})
            with st.chat_message("assistant"):
                st.image(image_url)
        else:
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": m["role"], "content": m["content"]} for m in st.session_state.messages if m.get("type") != "image"]
            )
            reply = response.choices[0].message.content
            st.session_state.messages.append({"role": "assistant", "content": reply, "type": "text"})
            with st.chat_message("assistant"):
                st.write(reply)
