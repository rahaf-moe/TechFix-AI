
import streamlit as st
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from database import save_conversation

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="TechFix AI",
    page_icon="🛠️",
    layout="wide"
)

# Interface design
st.markdown("""
<style>
    .stApp {
        background-color: #101827;
        color: white;
    }
    [data-testid="stSidebar"] {
        background-color: #1c2940;
    }
    h1, h2, h3, p {
        color: #e5efff;
    }
    .stChatMessage {
        background-color: #1e2c42;
        border-radius: 15px;
        padding: 12px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# API Key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key is missing.")
    st.stop()

client = genai.Client(api_key=api_key)

# Knowledge Base
with open(BASE_DIR / "knowledge_base.json",
          "r", encoding="utf-8") as file:
    knowledge = json.load(file)

# Sidebar
with st.sidebar:
    st.title("🛠️ TechFix AI")
    st.caption("Intelligent Technical Support")

    st.markdown("---")

    st.subheader("Support Categories")

    st.markdown("""
    - 🌐 Internet & Wi-Fi
    - 🔵 Bluetooth
    - 💻 Computer Performance
    - 🎧 Audio & Sound
    - 🖨️ Printers
    - ⚙️ Software
    - 🔋 Battery
    """)

    st.markdown("---")

    if st.button("➕ New Conversation",
                 use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.info("Supports Arabic and English")

# Main page
st.title("🛠️ TechFix AI")
st.caption("Your Intelligent Technical Support Assistant")

st.success("AI Technical Support System")

st.write("""
مرحباً بك في المساعد التقني الذكي!
أخبرني بالمشكلة التي تواجهك وسأساعدك
في حلها خطوة بخطوة.
""")

st.caption(
    "قد تُرسل رسائلك إلى Gemini وتُحفظ محلياً. "
    "لا تشارك كلمات المرور أو المعلومات الحساسة."
)

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# AI instructions
system_prompt = f"""
You are TechFix AI, a professional technical
support assistant.

Your responsibilities:
- Diagnose common technical problems.
- Provide clear step-by-step solutions.
- Ask follow-up questions when necessary.
- Support Arabic and English.
- Reply in the user's language.
- Focus on technical support.
- Never invent technical information.
- Prefer safe and reversible solutions.
- Warn users before risky actions.
- Never request passwords or API keys.

Use this knowledge base as a reference:

{json.dumps(knowledge, ensure_ascii=False)}

You can answer technical questions outside
the knowledge base using your general knowledge.
"""

# User input
question = st.chat_input(
    "Describe your technical problem..."
)

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing your problem..."):
            try:
                history = "\n".join(
                    f"{m['role']}: {m['content']}"
                    for m in st.session_state.messages
                )

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=history,
                    config={
                        "system_instruction": system_prompt
                    }
                )

                answer = response.text

                if not answer:
                    raise ValueError("Empty AI response")

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

                try:
                    save_conversation(question, answer)
                except Exception:
                    st.warning("Could not save conversation.")

            except Exception as e:
                st.error(str(e))

st.markdown("---")
st.caption("TechFix AI | Intelligent Technical Support")
