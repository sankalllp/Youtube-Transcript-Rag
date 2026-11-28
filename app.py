"""
TubeTalk - a colourful Streamlit front-end for ytvideo1.py

How to run (keep this file in the SAME folder as ytvideo1.py and your .env file):

    pip install -U streamlit
    streamlit run app.py
"""

import os
import re
import html

import streamlit as st

# ------------------------------------------------------------------
# 1. Page setup
# ------------------------------------------------------------------
st.set_page_config(
    page_title="TubeTalk - Chat with any YouTube video",
    page_icon="🎬",
    layout="centered",
)

# ------------------------------------------------------------------
# 2. Look and feel (all the colours live in this one CSS block)
#    Palette: plum #2a1a5e | coral #ff6b6b | sun #ffd166 | mint #06d6a0 | sky #4cc9f0
# ------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700&display=swap');

/* ---------- page ---------- */
.stApp {
    background:
        radial-gradient(circle at 8% 0%, rgba(255,107,107,.38), transparent 42%),
        radial-gradient(circle at 96% 92%, rgba(6,214,160,.28), transparent 42%),
        radial-gradient(circle at 90% 8%, rgba(76,201,240,.22), transparent 35%),
        #2a1a5e;
    background-attachment: fixed;
    color: #f4f0ff;
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; max-width: 760px; }

/* ---------- text (forced light so it is readable in any Streamlit theme) ---------- */
.stApp, .stApp p, .stApp li, .stApp label,
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    font-family: 'Nunito', sans-serif;
}
.stApp, .stApp p, .stApp li, .stApp label, .stApp span,
.stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    color: #f4f0ff;
}
/* Streamlit draws its arrows and icons with a special icon font - never override it */
.stApp [data-testid="stIconMaterial"],
.stApp span[class*="material"] {
    font-family: 'Material Symbols Rounded', 'Material Icons' !important;
}
.stApp [data-testid="stCaptionContainer"] p { color: #cfc6f5; }
.stApp a { color: #4cc9f0; }
.stApp code { color: #ffd166; background: rgba(0,0,0,.35); }
.stApp table td, .stApp table th { color: #f4f0ff; border-color: rgba(255,255,255,.25); }

/* ---------- hero ---------- */
.stApp .hero { text-align: center; margin: .5rem 0 1.6rem; }
.stApp .hero-row { display: flex; justify-content: center; align-items: center; gap: .9rem; }
.stApp .play-badge {
    width: 3.4rem; height: 2.5rem; background: #ff6b6b; border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    box-shadow: 0 6px 0 #c2433f;
    transform: rotate(-6deg);
}
.stApp .play-badge::after {
    content: ""; border-left: 14px solid #fff; border-top: 9px solid transparent;
    border-bottom: 9px solid transparent; margin-left: 4px;
}
.stApp .hero-title {
    font-family: 'Fredoka', sans-serif; font-weight: 700; font-size: 3.4rem; line-height: 1.1;
    background: linear-gradient(90deg, #ffd166, #ff6b6b);
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; color: transparent;
}
.stApp .hero-sub { font-size: 1.1rem; color: #d9d0ff; margin-top: .4rem; }

/* ---------- step headings ---------- */
.stApp .step {
    font-family: 'Fredoka', sans-serif; font-size: 1.3rem; font-weight: 600; color: #fff;
    display: flex; align-items: center; gap: .7rem; margin: 1.6rem 0 .6rem;
}
.stApp .badge {
    width: 2rem; height: 2rem; border-radius: 50%; background: #06d6a0; color: #2a1a5e;
    display: flex; align-items: center; justify-content: center; font-weight: 700;
}
.stApp .section-title {
    font-family: 'Fredoka', sans-serif; font-size: 1.5rem; font-weight: 600; color: #ffd166;
    margin: 2.2rem 0 .8rem;
}

/* ---------- text boxes ---------- */
.stApp div[data-baseweb="input"] {
    background: #fffdf7; border-radius: 14px; border: 2px solid transparent;
}
.stApp div[data-baseweb="input"] > div { background: #fffdf7; }
.stApp div[data-baseweb="input"]:focus-within {
    border-color: #ffd166; box-shadow: 0 0 0 4px rgba(255,209,102,.35);
}
.stApp .stTextInput input {
    background: #fffdf7; color: #2a1a5e; font-size: 1rem; padding: .75rem .9rem;
}
.stApp .stTextInput input::placeholder { color: #7b6fa8; }

/* ---------- buttons ---------- */
.stApp .stButton > button {
    border-radius: 999px; border: 2px solid #06d6a0; background: rgba(6,214,160,.12);
    font-weight: 600; transition: transform .15s, background .15s;
}
.stApp .stButton > button p { color: #f4f0ff; }
.stApp .stButton > button:hover { transform: translateY(-2px); background: rgba(6,214,160,.28); border-color: #06d6a0; }

.stApp .st-key-ask_btn button {
    width: 100%; background: #ffd166; border: none; padding: .75rem 1rem;
    box-shadow: 0 6px 0 #c99a2e; margin-top: .6rem;
}
.stApp .st-key-ask_btn button p {
    color: #2a1a5e; font-family: 'Fredoka', sans-serif; font-size: 1.15rem; font-weight: 600;
}
.stApp .st-key-ask_btn button:hover { background: #ffe08f; transform: translateY(-2px); }
.stApp .st-key-ask_btn button:active { transform: translateY(4px); box-shadow: 0 2px 0 #c99a2e; }

/* ---------- answer cards ---------- */
.stApp [class*="st-key-card_"] {
    background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.22);
    border-top: 6px solid #4cc9f0; border-radius: 22px; padding: 1.3rem 1.5rem; margin-bottom: 1.2rem;
}
.stApp .q-chip {
    display: inline-block; background: #ff6b6b; color: #fff; padding: .45rem 1rem;
    border-radius: 999px; font-family: 'Fredoka', sans-serif; font-weight: 500; font-size: 1.05rem;
    margin-bottom: .4rem;
}
.stApp .vid-tag { font-size: .85rem; color: #cfc6f5; margin-bottom: .8rem; }

/* ---------- transcript chunks ---------- */
.stApp [data-testid="stExpander"] {
    background: rgba(0,0,0,.22); border: 1px solid rgba(255,255,255,.15); border-radius: 14px;
}
.stApp .chunk {
    background: rgba(255,255,255,.07); border-left: 5px solid #4cc9f0; border-radius: 10px;
    padding: .8rem 1rem; margin-bottom: .7rem; font-size: .93rem; line-height: 1.55; color: #e9e4ff;
}
.stApp .chunk-head { display: flex; justify-content: space-between; font-weight: 700; margin-bottom: .35rem; }

/* ---------- messages ---------- */
.stApp .notice {
    padding: .8rem 1rem; border-radius: 12px; margin: .6rem 0; color: #fff; line-height: 1.5;
}

/* ---------- sidebar ---------- */
.stApp [data-testid="stSidebar"] { background: rgba(20,10,55,.82); }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------------
# 3. Small helper functions
# ------------------------------------------------------------------
NOTICE_COLORS = {
    "info": ("#4cc9f0", "rgba(76,201,240,.14)"),
    "success": ("#06d6a0", "rgba(6,214,160,.16)"),
    "warn": ("#ffd166", "rgba(255,209,102,.16)"),
    "error": ("#ff6b6b", "rgba(255,107,107,.18)"),
}
CHUNK_COLORS = ["#4cc9f0", "#ff6b6b", "#ffd166", "#06d6a0"]


def safe(text):
    """Make any text safe to place inside our own HTML."""
    return html.escape(str(text)).replace("$", "&#36;").replace("\n", " ")


def notice(kind, text):
    """Show a coloured message box (info / success / warn / error)."""
    border, background = NOTICE_COLORS[kind]
    st.markdown(
        f'<div class="notice" style="border-left:6px solid {border};background:{background}">{safe(text)}</div>',
        unsafe_allow_html=True,
    )


def extract_video_id(text):
    """Accepts a full YouTube link (watch, youtu.be, shorts, embed, live) or a plain 11-character ID."""
    text = text.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", text):
        return text
    match = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", text)
    return match.group(1) if match else None


def render_chunks(chunks):
    """Show the transcript pieces the AI used, each with its distance score."""
    for i, chunk in enumerate(chunks):
        color = CHUNK_COLORS[i % len(CHUNK_COLORS)]
        st.markdown(
            f'<div class="chunk" style="border-left-color:{color}">'
            f'<div class="chunk-head"><span style="color:{color}">Chunk {i + 1}</span>'
            f'<span style="color:#cfc6f5;font-weight:600">distance: {chunk["score"]:.3f}</span></div>'
            f'{safe(chunk["text"])}</div>',
            unsafe_allow_html=True,
        )


def use_example(text):
    """Called when an example button is clicked: puts the text in the question box."""
    st.session_state.question = text


# ------------------------------------------------------------------
# 4. Connect to your RAG code (ytvideo1.py)
# ------------------------------------------------------------------
try:
    from rag_pipeline import get_answer  # loads your .env file too
except Exception as err:
    notice("error", f"Could not load ytvideo1.py: {err}")
    notice("info", "Make sure app.py and ytvideo1.py are in the same folder and all packages are installed.")
    st.stop()


@st.cache_data(show_spinner=False, ttl=3600)
def cached_rag(video_id, question):
    """
    Calls get_answer() from ytvideo1.py.
    - ytvideo1.py stops with SystemExit when something fails, so we turn that into a normal
      error that the app can show nicely.
    - Results are cached, so asking the same question again on the same video is instant.
    """
    try:
        answer, result = get_answer(video_id, question)
    except SystemExit as exit_error:
        raise RuntimeError(str(exit_error.code))

    chunks = [{"text": doc.page_content, "score": float(score)} for doc, score in result]
    return answer, chunks


# ------------------------------------------------------------------
# 5. Memory for this browser session
# ------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []


# ------------------------------------------------------------------
# 6. Sidebar
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### How it works")
    st.markdown(
        "1. The video's transcript is downloaded.\n"
        "2. It is cut into small overlapping pieces.\n"
        "3. The pieces closest to your question are found.\n"
        "4. An AI writes the answer using only those pieces."
    )
    st.markdown("### Good to know")
    st.caption(
        "The AI reads the 4 closest pieces of the transcript, so specific questions "
        "work better than broad ones like \"summarize everything\". "
        "The first question can take a minute while the embedding model loads."
    )

    if os.getenv("GROQ_API_KEY"):
        notice("success", "Groq API key found.")
    else:
        notice("error", "GROQ_API_KEY is missing. Add it to the .env file next to ytvideo1.py.")

    if st.button("Clear answers", key="clear_btn"):
        st.session_state.history = []
        st.rerun()


# ------------------------------------------------------------------
# 7. Main page
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <div class="hero-row">
            <div class="play-badge"></div>
            <div class="hero-title">TubeTalk</div>
        </div>
        <div class="hero-sub">Paste a YouTube link, ask a question, get an answer from the video itself.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---- Step 1: the video ----
st.markdown('<div class="step"><div class="badge">1</div>Paste a YouTube link</div>', unsafe_allow_html=True)
url = st.text_input(
    "YouTube link",
    placeholder="https://www.youtube.com/watch?v=...",
    label_visibility="collapsed",
    key="url",
)
video_id = extract_video_id(url) if url else None

if url and not video_id:
    notice("warn", "That does not look like a YouTube link. Copy the full address from your browser's address bar.")
elif video_id:
    st.video(f"https://www.youtube.com/watch?v={video_id}")

# ---- Step 2: the question ----
st.markdown('<div class="step"><div class="badge">2</div>Ask your question</div>', unsafe_allow_html=True)
question = st.text_input(
    "Your question",
    placeholder="For example: What are the main points of this video?",
    label_visibility="collapsed",
    key="question",
)

st.caption("Not sure what to ask? Try one of these:")
EXAMPLES = [
    ("Main topic", "What is the main topic of this video?"),
    ("Key takeaways", "What are the key takeaways from this video?"),
    ("Examples used", "What examples does the speaker give?"),
]
example_cols = st.columns(len(EXAMPLES))
for i, (col, (label, text)) in enumerate(zip(example_cols, EXAMPLES)):
    with col:
        st.button(label, key=f"chip_{i}", on_click=use_example, args=(text,))

ask = st.button("Get my answer", key="ask_btn")

# ---- Run the RAG pipeline ----
if ask:
    if not video_id:
        notice("warn", "Paste a valid YouTube link in step 1 first.")
    elif not question.strip():
        notice("warn", "Type a question in step 2 first.")
    elif not os.getenv("GROQ_API_KEY"):
        notice("error", "GROQ_API_KEY is missing. Add it to your .env file and restart the app.")
    else:
        try:
            with st.spinner("Reading the transcript, searching it and asking the AI..."):
                answer, chunks = cached_rag(video_id, question.strip())
        except Exception as err:
            notice("error", f"Could not get an answer. {err}")
            notice("info", "Check that the video has captions and that your internet connection and API key work.")
        else:
            st.session_state.history.insert(
                0,
                {"video_id": video_id, "question": question.strip(), "answer": answer, "chunks": chunks},
            )

# ---- Show answers (newest first) ----
if st.session_state.history:
    st.markdown('<div class="section-title">Your answers</div>', unsafe_allow_html=True)

    for i, item in enumerate(st.session_state.history):
        with st.container(key=f"card_{i}"):
            st.markdown(f'<div class="q-chip">{safe(item["question"])}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="vid-tag">Video: youtu.be/{safe(item["video_id"])}</div>', unsafe_allow_html=True)

            # "$" is escaped so prices in an answer are not turned into maths formulas
            st.markdown(item["answer"].replace("$", "\\$"))

            with st.expander(f"Transcript pieces the AI used ({len(item['chunks'])})"):
                st.caption("Distance shows how close each piece is to your question. Lower means a better match.")
                render_chunks(item["chunks"])
else:
    notice("info", "No answers yet. Paste a link, type a question and press the yellow button.")

st.markdown(
    '<div style="text-align:center;color:#a99be0;font-size:.85rem;margin-top:2.5rem">'
    "Made with Streamlit, LangChain, FAISS and Groq</div>",
    unsafe_allow_html=True,
)
