
import streamlit as st
import PyPDF2
import re

# PAGE CONFIG
st.set_page_config(
    page_title="DocuMind",
    page_icon="📚",
    layout="centered"
)

# SESSION STATE
defaults = {
    "document_text": "",
    "document_name": "",
    "chat_history": [],
    "mode": "💬 Ask Questions"
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# SIMPLE DESIGN
st.markdown("""
<style>

.stApp {
    background: #101827;
    color: #F8FAFC;
}

header {
    background: transparent !important;
}

section[data-testid="stSidebar"] {
    background: #172033;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    color: #A78BFA;
}

.subtitle {
    color: #94A3B8;
    font-size: 15px;
}

.stButton button {
    background: #6D5AE6;
    color: white;
    border-radius: 10px;
    border: none;
    width: 100%;
}

.stTextInput input {
    background: #1E293B;
    color: white;
}

div[data-testid="stChatMessage"] {
    background: #1E293B;
    border-radius: 12px;
    padding: 10px;
}

</style>
""", unsafe_allow_html=True)


# TEXT PROCESSING
def clean_text(text):
    return re.sub(r'\s+', ' ', text).strip()


def get_sentences(text):
    return [
        s.strip()
        for s in re.split(r'(?<=[.!?])\s+|\n+', text)
        if len(s.strip()) > 15
    ]


def get_summary(text):

    sentences = get_sentences(text)

    if not sentences:
        return "No readable text found."

    # Short documents
    if len(sentences) <= 5:
        return "\n\n".join(sentences)

    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())

    stopwords = {
        "the", "and", "for", "that", "with", "this",
        "from", "was", "are", "has", "have", "had",
        "will", "would", "been", "were", "their",
        "they", "them", "you", "your", "his", "her"
    }

    frequency = {}

    for word in words:
        if word not in stopwords:
            frequency[word] = frequency.get(word, 0) + 1

    scored = []

    for index, sentence in enumerate(sentences):

        tokens = re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())

        score = sum(frequency.get(word, 0) for word in tokens)

        scored.append((score, index, sentence))

    selected = sorted(
        sorted(scored, reverse=True)[:5],
        key=lambda x: x[1]
    )

    return "\n\n".join(item[2] for item in selected)


def answer_question(text, question):

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    q = question.lower()

    # Detect relevant document sections
    section_keywords = {
        "achievement": ["achievement", "achievements", "award", "awards"],
        "education": ["education", "degree", "college", "school"],
        "skills": ["skills", "programming", "technology"],
        "certifications": ["certification", "certifications", "certificate"],
        "experience": ["experience", "internship", "work"]
    }

    for section, keywords in section_keywords.items():

        if any(word in q for word in keywords):

            for i, line in enumerate(lines):

                if line.strip().lower().strip(":") == section.upper().lower():

                    result = []

                    for next_line in lines[i + 1:]:

                        if next_line.isupper() and len(next_line) < 50:
                            break

                        result.append(next_line)

                    if result:
                        return "\n".join(result[:8])

    # General keyword matching
    stopwords = {
        "what", "who", "when", "where", "why", "how",
        "is", "are", "was", "were", "the", "a", "an",
        "of", "in", "on", "to", "for", "and", "her",
        "his", "their", "does", "did", "tell", "about",
        "me", "please", "can", "you"
    }

    keywords = [
        word for word in re.findall(r'\b\w+\b', q)
        if word not in stopwords
    ]

    scored = []

    for line in lines:

        lower = line.lower()

        score = sum(
            1 for word in keywords
            if word in lower
        )

        if score > 0:
            scored.append((score, line))

    scored.sort(key=lambda x: x[0], reverse=True)

    if scored:
        return "\n\n".join(
            item[1] for item in scored[:5]
        )

    return "I couldn't find relevant information in this document."


# SIDEBAR
with st.sidebar:

    st.markdown("## 📚 DocuMind")
    st.caption("YOUR PERSONAL DOCUMENT ASSISTANT")

    st.divider()

    st.markdown("### 📂 Upload PDF")

    uploaded_file = st.file_uploader(
        "Choose your document",
        type=["pdf"]
    )

    if uploaded_file:

        if uploaded_file.name != st.session_state.document_name:

            try:
                reader = PyPDF2.PdfReader(uploaded_file)

                extracted = ""

                for page in reader.pages:
                    extracted += (page.extract_text() or "") + "\n"

                st.session_state.document_text = extracted
                st.session_state.document_name = uploaded_file.name
                st.session_state.chat_history = []

            except Exception as e:
                st.error(f"PDF error: {e}")

    if st.session_state.document_text:

        st.success("PDF ready")

        st.caption(
            f"📄 {st.session_state.document_name}"
        )

        st.caption(
            f"Pages: {len(PyPDF2.PdfReader(uploaded_file).pages)}"
            if uploaded_file else "Document loaded"
        )

    else:
        st.info("Upload a PDF to get started.")

    st.divider()

    if st.button("🗑️ Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()


# MAIN INTERFACE
st.markdown(
    '<div class="main-title">DocuMind ✨</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Ask questions. Understand documents. Save time.</div>',
    unsafe_allow_html=True
)

st.write("")

# THREE OPTIONS
mode = st.radio(
    "Choose what you want to do",
    [
        "💬 Ask Questions",
        "📝 Generate Summary",
        "📌 Key Points"
    ],
    horizontal=True
)

st.divider()


if not st.session_state.document_text:

    st.markdown("### Welcome to DocuMind 👋")
    st.write("Upload a PDF from the sidebar to begin.")
    st.write("You can ask questions, generate summaries and find key information.")

else:

    text = st.session_state.document_text

    if mode == "💬 Ask Questions":

        st.markdown("### 💬 Chat with your document")

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Ask something about your PDF..."
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            answer = answer_question(text, question)

            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

            st.rerun()


    elif mode == "📝 Generate Summary":

        st.markdown("### 📝 Document Summary")

        if st.button("Generate Summary"):

            with st.spinner("Preparing your summary..."):

                summary = get_summary(text)

            st.markdown("#### Your Summary")
            st.markdown(summary)


    elif mode == "📌 Key Points":

        st.markdown("### 📌 Important Key Points")

        if st.button("Extract Key Points"):

            summary = get_summary(text)

            st.markdown("#### Key Information")
            st.markdown(summary)


# FOOTER
st.divider()

st.caption(
    "DOCUMIND © 2026 | SIMPLE DOCUMENT INTELLIGENCE"
)
