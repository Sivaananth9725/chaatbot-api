import streamlit as st
import pdfplumber
import docx2txt
import base64
import requests

# --- 1. CONFIG ---
st.set_page_config(page_title="AI Chat Assistant", page_icon="🤖", layout="wide")

BASE_URL = "http://127.0.0.1:8000"  # FastAPI backend

if "messages" not in st.session_state:
    st.session_state.messages = []

if "tool_ran" not in st.session_state:
    st.session_state.tool_ran = False

if "last_tool" not in st.session_state:
    st.session_state.last_tool = "None"

# --- 2. HELPERS ---
def extract_text(file):
    try:
        if file.name.endswith(".pdf"):
            with pdfplumber.open(file) as pdf:
                return "\n".join(
                    p.extract_text() for p in pdf.pages if p.extract_text()
                )
        elif file.name.endswith(".docx"):
            return docx2txt.process(file)
        return file.read().decode("utf-8", errors="ignore")
    except:
        return ""

def encode_image(image_file):
    return base64.b64encode(image_file.read()).decode("utf-8")

def process_ai_request(prompt_text):
    file_text = ""
    image_b64 = None

    if uploaded_file:
        file_text = extract_text(uploaded_file)[:4000]

    if uploaded_img:
        image_b64 = encode_image(uploaded_img)

    payload = {
        "prompt": prompt_text,
        "document": file_text,
        "image": image_b64
    }

    try:
        with st.spinner("Processing via backend..."):
            res = requests.post(
                f"{BASE_URL}/chat",
                json=payload,
                timeout=120
            )

            if res.status_code != 200:
                st.error(res.text)
                return

            answer = res.json()["response"]

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )
            st.rerun()

    except Exception as e:
        st.error(f"Backend Error: {e}")

# --- 3. SIDEBAR ---
with st.sidebar:
    st.header("Files")

    uploaded_file = st.file_uploader(
        "Document (PDF/DOCX/TXT)",
        type=["pdf", "docx", "txt"]
    )

    uploaded_img = st.file_uploader(
        "Image (Optional)",
        type=["jpg", "png", "jpeg"]
    )

    st.divider()

    tool = st.selectbox(
        "Tools",
        ["None", "Summarize", "Translate", "Extract Keywords"],
        key="tool_selector"
    )

    # Reset run flag when tool changes
    if tool != st.session_state.last_tool:
        st.session_state.tool_ran = False
        st.session_state.last_tool = tool

    # --- Immediate execution tools ---
    if tool == "Summarize" and not st.session_state.tool_ran:
        st.session_state.tool_ran = True
        st.session_state.messages.append(
            {"role": "user", "content": "Summarize this document."}
        )
        process_ai_request("Summarize the attached document.")

    elif tool == "Extract Keywords" and not st.session_state.tool_ran:
        st.session_state.tool_ran = True
        st.session_state.messages.append(
            {"role": "user", "content": "Extract keywords."}
        )
        process_ai_request("Extract key entities and keywords.")

    elif tool == "Translate":
        target_lang = st.text_input("Enter Target Language:")
        if target_lang and st.button("Run Translation"):
            st.session_state.messages.append(
                {"role": "user", "content": f"Translate to {target_lang}"}
            )
            process_ai_request(
                f"Translate the document to {target_lang}."
            )

    st.divider()
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.tool_ran = False
        st.session_state.last_tool = "None"
        st.rerun()

# --- 4. MAIN CHAT ---
st.title("🤖 AI Chat Assistant")

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if p := st.chat_input("Ask about the file..."):
    st.session_state.messages.append(
        {"role": "user", "content": p}
    )
    process_ai_request(p)
