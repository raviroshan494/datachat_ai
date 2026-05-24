# modern_streamlit_app.py

import base64
import json
from pathlib import Path
from typing import Any

import requests
import streamlit as st


# =========================================================
# CONFIG
# =========================================================

DEFAULT_API_ROOT = "http://localhost:8000/api"

st.set_page_config(
    page_title="DataChat AI",
    page_icon="DataChat AI",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.header('DataChat AI')
st.markdown(
    """
    <div style="
        font-size: 1rem;
        color: #CBD5E1;
        margin-top: -0.2rem;
        margin-bottom: 1rem;
        font-weight: 500;
    ">
        Conversational Analytics Platform Upload CSV & Excel files, ask questions in natural language, generate insights, charts, and analytics using AI
    </div>
    """,
    unsafe_allow_html=True,
)
# =========================================================
# SESSION STATE
# =========================================================

if "api_root" not in st.session_state:
    st.session_state.api_root = DEFAULT_API_ROOT

if "uploaded_files" not in st.session_state:
    st.session_state.uploaded_files = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "preview_data" not in st.session_state:
    st.session_state.preview_data = None


# =========================================================
# STYLING
# =========================================================

st.markdown(
    """
    <style>

    .stApp {
        background: #020617;
    }

    [data-testid="stAppViewContainer"] {
        background: #020617;
    }

    .main {
        background: #020617;
    }

    header[data-testid="stHeader"] {
        background: #020617;
    }

    .main .block-container {
        padding-top: 0rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    h1, h2, h3 {
        color: #F8FAFC !important;
    }

    section[data-testid="stSidebar"] {
        background-color: #111827;
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    .hero-card {
        background: linear-gradient(135deg, #111827 0%, #1E293B 100%);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 24px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 40px rgba(0,0,0,0.35);
    }

    .glass-card {
        background: rgba(17, 24, 39, 0.88);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 22px;
        padding: 1.4rem;
        margin-bottom: 1rem;
        box-shadow: 0 10px 35px rgba(0,0,0,0.25);
        backdrop-filter: blur(12px);
        text-color:white;
    }

    .metric-card {
        background: rgba(17, 24, 39, 0.9);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 18px;
        padding: 0rem;
        text-align: center;
        max-height: 110px;
        text-color:white;
    }
    .metric-card h2,
    .metric-card p {
        color: #FFFFFF !important;
    }
    .file-card {
        background: rgba(15,23,42,0.85);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 16px;
        padding: 0.9rem 1rem;
        margin-bottom: 0.8rem;
    }

    .chat-user {
        background: linear-gradient(135deg, #2563EB, #1D4ED8);
        padding: 1rem;
        border-radius: 18px;
        margin-bottom: 0.8rem;
        color: white;
        box-shadow: 0 8px 24px rgba(37,99,235,0.35);
    }

    .chat-ai {
        background: rgba(15,23,42,0.92);
        border: 1px solid rgba(255,255,255,0.08);
        padding: 1.2rem;
        border-radius: 18px;
        margin-bottom: 1.4rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.25);
    }

    .small-text {
        color: #94A3B8;
        font-size: 0.92rem;
    }

    .stButton > button {
        width: 100%;
        border-radius: 14px;
        border: none;
        background: linear-gradient(135deg, #8B5CF6, #6366F1);
        color: white;
        font-weight: 600;
        padding: 0.7rem 1rem;
        transition: 0.2s ease;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 25px rgba(139,92,246,0.4);
    }

    div[data-baseweb="select"] > div {
        background-color: #111827 !important;
        border-radius: 12px !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
    }

    span[data-baseweb="tag"] {
        margin-left: 30px !important;
        border-radius: 10px !important;
    }

    textarea {
        background-color: #111827 !important;
        color: white !important;
        border-radius: 16px !important;
    }

    input {
        background-color: #111827 !important;
        color: white !important;
    }

    .stDataFrame {
        border-radius: 16px;
        overflow: hidden;
    }

    hr {
        border-color: rgba(255,255,255,0.08);
    }

        /* Labels */
    label,
    .stTextArea label,
    .stSelectbox label,
    .stMultiSelect label {
        color: #FFFFFF !important;
        font-weight: 500;
    }

    /* Textarea */
    textarea {
        color: #FFFFFF !important;
        background-color: #0F172A !important;
    }

    /* Placeholder text */
    textarea::placeholder {
        color: #94A3B8 !important;
        opacity: 1 !important;
    }

    /* Input fields */
    input {
        color: #FFFFFF !important;
        background-color: #0F172A !important;
    }

    /* Multiselect / select */
    div[data-baseweb="select"] * {
        color: #FFFFFF !important;
    }

    /* Dropdown background */
    div[data-baseweb="select"] > div {
        background-color: #111827 !important;
    }


    .chat-ai {
        background: rgba(15,23,42,0.92);
        border: 1px solid rgba(255,255,255,0.08);
        padding: 1.2rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.25);
        color: white;}

    .chat-ai-header {
        background: rgba(15,23,42,0.92);
        border: 1px solid rgba(255,255,255,0.08);
        border-bottom: none;
        padding: 1rem 1.2rem;
        border-radius: 18px 18px 0 0;
        color: #A5B4FC;
        font-weight: 600;
        margin-top: 0.5rem;
    }

    .response-wrapper {
    background: rgba(15,23,42,0.92);
    border: 1px solid rgba(255,255,255,0.08);
    border-top: none;
    border-radius: 0 0 18px 18px;
    padding: 1.2rem;
    margin-bottom: 1.5rem;
    }

    .stSpinner > div {
    color: #FFFFFF !important;
    font-weight: 500;}

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HELPERS
# =========================================================


def api_url(path: str) -> str:
    root = st.session_state.api_root.strip().rstrip("/")
    return f"{root}/{path.lstrip('/')}"


# =========================================================
# API CALLS
# =========================================================


def fetch_uploaded_files() -> list[dict[str, Any]]:
    try:
        response = requests.get(api_url("files"), timeout=30)
        response.raise_for_status()
        return response.json().get("files", [])
    except Exception as exc:
        st.error(f"Failed to fetch files: {exc}")
        return []



def upload_file(file) -> bool:
    try:
        files = {
            "file": (
                file.name,
                file.getvalue(),
            )
        }

        response = requests.post(
            api_url("upload"),
            files=files,
            timeout=120,
        )

        response.raise_for_status()

        st.success(f"✅ {file.name} uploaded")

        return True

    except Exception as exc:
        st.error(f"Upload failed: {exc}")
        return False



def delete_file(filename: str) -> bool:
    try:
        response = requests.delete(
            api_url(f"files/{filename}"),
            timeout=30,
        )

        response.raise_for_status()

        st.success(f"🗑️ {filename} deleted")

        return True

    except Exception as exc:
        st.error(f"Delete failed: {exc}")
        return False



def preview_file(filename: str) -> None:
    try:
        response = requests.get(
            api_url(f"files/{filename}/preview"),
            timeout=60,
        )

        response.raise_for_status()

        st.session_state.preview_data = response.json()

    except Exception as exc:
        st.error(f"Preview failed: {exc}")



def send_chat_prompt(
    message: str,
    selected_files: list[str],
):
    try:
        payload = {
            "message": message,
            "files": selected_files,
        }

        response = requests.post(
            api_url("chat"),
            json=payload,
            timeout=180,
        )

        response.raise_for_status()

        return response.json()

    except Exception as exc:
        st.error(f"Chat failed: {exc}")
        return None


# =========================================================
# RESPONSE RENDERER
# =========================================================


def render_chat_response(response: dict[str, Any]):
    if not response:
        return

    response_type = response.get("type", "text")
    content = response.get("content")

    if response_type == "chart":

        if isinstance(content, str):

            path = Path(content)

            if path.exists():
                st.image(str(path), use_container_width=True)
                return

            alt_path = Path.cwd() / path

            if alt_path.exists():
                st.image(str(alt_path), use_container_width=True)
                return

            if content.startswith("data:image"):
                _, encoded = content.split(",", 1)
                st.image(base64.b64decode(encoded), use_container_width=True)
                return

            st.write(content)
            return

    if response_type == "dataframe":

        if isinstance(content, list):
            st.dataframe(content, use_container_width=True)
            return

    if isinstance(content, (int, float)):

        st.markdown(
            f"""
            <div class="chat-ai">
                <div style="
                    font-size: 2rem;
                    font-weight: 700;
                    color: #F8FAFC;
                ">
                    {content}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return
    
    if isinstance(content, (dict, list)):
        st.json(content)
        return

    st.markdown(
    f"""
    <div class="chat-ai">
        {str(content)}
    </div>
    """,
    unsafe_allow_html=True,)


# =========================================================
# INITIAL DATA LOAD
# =========================================================

if not st.session_state.uploaded_files:
    st.session_state.uploaded_files = fetch_uploaded_files()


# =========================================================
# HERO SECTION
# =========================================================




# =========================================================
# TOP METRICS
# =========================================================

m1, m2, m3 = st.columns(3)

with m1:
    st.markdown(
        f"""
        <div class="metric-card">
            <h2>{len(st.session_state.uploaded_files)}</h2>
            <p>Uploaded Files</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with m2:
    st.markdown(
        f"""
        <div class="metric-card">
            <h2>{len(st.session_state.chat_history)}</h2>
            <p>Chat Messages</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

with m3:
    st.markdown(
        """
        <div class="metric-card">
            <h2>AI</h2>
            <p>Powered Analytics</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.markdown("<br>", unsafe_allow_html=True)


# =========================================================
# MAIN LAYOUT
# =========================================================

left_col, right_col = st.columns([1.1, 2.2])


# =========================================================
# LEFT PANEL
# =========================================================

with left_col:

    st.markdown(
        """
        <div class="glass-card">
            <h3>📂 Upload Files</h3>
            <p class="small-text">
                Upload CSV or Excel datasets
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_files = st.file_uploader(
        "",
        type=["csv", "xlsx"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )

    if uploaded_files:

        if st.button("Upload Selected Files"):

            for file in uploaded_files:
                upload_file(file)

            st.session_state.uploaded_files = fetch_uploaded_files()

            st.rerun()


    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="glass-card">
            <h3>📁 Uploaded Files</h3>
        </div>
        """,
        unsafe_allow_html=True,
    )


    if not st.session_state.uploaded_files:
        st.info("No uploaded files yet")

    else:

        for file_meta in st.session_state.uploaded_files:

            filename = file_meta["filename"]

            st.markdown(
                f"""
                <div class="file-card">
                    <strong>{filename}</strong><br>
                    <span class="small-text">
                        {file_meta['size_mb']} MB
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            c1, c2 = st.columns(2)

            with c1:
                if st.button(
                    f"Preview",
                    key=f"preview-{filename}",
                ):
                    preview_file(filename)

            with c2:
                if st.button(
                    f"Delete",
                    key=f"delete-{filename}",
                ):
                    delete_file(filename)
                    st.session_state.uploaded_files = fetch_uploaded_files()
                    st.rerun()


    # PREVIEW

    if st.session_state.preview_data:

        preview = st.session_state.preview_data

        st.markdown(
            """
            <div class="glass-card">
                <h3>Dataset Preview</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.write(f"**{preview.get('filename')}**")

        sample_rows = preview.get("preview", [])

        if sample_rows:
            st.dataframe(sample_rows, use_container_width=True)


# =========================================================
# RIGHT PANEL
# =========================================================

with right_col:

    st.markdown(
        """
        <div class="glass-card">
            <h3>💬 Chat With Your Data</h3>
            <p class="small-text">
                Ask analytical questions in natural language
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


    with st.form("chat_form"):
        selected_files = st.multiselect(
            "Select datasets",
            options=[
                f["filename"]
                for f in st.session_state.uploaded_files
            ],
            default=[
                f["filename"]
                for f in st.session_state.uploaded_files[:2]
            ],
        )

        question = st.text_area(
            "Ask a question",
            height=220,
            placeholder="Example: Which department has the highest average salary?",
        )


        submit = st.form_submit_button("Send Message")


    if submit:

        if not question.strip():
            st.warning("Please enter a question")

        elif not selected_files:
            st.warning("Please select at least one dataset")

        else:

            with st.spinner("Analyzing data with AI..."):

                response = send_chat_prompt(
                    question,
                    selected_files,
                )

                if response:

                    st.session_state.chat_history.append(
                        {
                            "question": question,
                            "response": response,
                        }
                    )


    st.markdown("<br>", unsafe_allow_html=True)


    # CHAT HISTORY

    st.markdown(
        """
        <div class="glass-card" style="
            color: #F8FAFC;
        ">
            <h3>Conversation History</h3>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.chat_history:

        st.info("Start chatting with your datasets")

    else:

        for item in reversed(st.session_state.chat_history):

            st.markdown(
                f"""
                <div class="chat-user">
                    <strong>Question</strong><br><br>
                    {item['question']}
                </div>
                """,
                unsafe_allow_html=True,
            )

            response = item["response"]

            response_type = response.get("type", "text")

            # if response_type in ["text", "number", "numeric"]:

            #     st.markdown(
            #         f"""
            #         <div class="chat-ai">
            #             {str(response.get('content'))}
            #         </div>
            #         """,
            #         unsafe_allow_html=True,
            #     )

            # else:

            render_chat_response(response)