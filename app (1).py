
import streamlit as st
import PyPDF2
import re
from transformers import pipeline

# PAGE CONFIGURATION
st.set_page_config(
    page_title="DocuMind | AI Document Assistant",
    page_icon="📚",
    layout="wide"
)

# CUSTOM CSS
st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0B1120, #151B35);
    color: #F8FAFC;
}

section[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #29334D;
}

section[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    background: linear-gradient(90deg, #A78BFA, #60A5FA);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    color: #94A3B8;
    font-size: 16px;
    margin-bottom: 30px;
}

.hero {
    background: linear-gradient(120deg, #252B55, #312E68);
    padding: 30px;
    border-radius: 18px;
    border: 1px solid #454477;
    margin-bottom: 25px;
}

.hero h2 {
    color: white;
    font-size: 26px;
}

.hero p {
    color: #CBD5E1;
    font-size: 15px;
}

.metric-card {
    background: #192238;
    border: 1px solid #303C58;
    padding: 22px;
    border-radius: 15px;
    text-align: center;
    min-height: 110px;
}

.metric-value {
    font-size: 27px;
    font-weight: 700;
    color: #A78BFA;
}

.metric-label {
    color: #94A3B8;
    font-size: 13px;
}

.content-card {
    background: #192238;
    border: 1px solid #303C58;
    border-radius: 16px;
    padding: 24px;
    margin-bottom: 20px;
}

h1, h2, h3 {
    color: #F8FAFC;
}

.stButton > button {
    background: linear-gradient(90deg, #7C3AED, #4F46E5);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 600;
    width: 100%;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #6D28D9, #4338CA);
    color: white;
    border: none;
}

.stTextInput input {
    background: #111827;
    color: white;
    border: 1px solid #475569;
    border-radius: 10px;
}

[data-testid="stFileUploader"] {
    background: #192238;
    border: 1px dashed #818CF8;
    border-radius: 15px;
    padding: 20px;
}

.footer {
    text-align: center;
    color: #64748B;
    padding: 25px;
    font-size: 12px;
}

</style>
""", unsafe_allow_html=True)


# LOAD AI MODEL
@st.cache_resource
def load_summarizer():
    return pipeline(
        "summarization",
        model="sshleifer/distilbart-cnn-12-6"
    )


# SIDEBAR
with st.sidebar:

    st.markdown("## 📚 DocuMind")

    st.caption("INTELLIGENT DOCUMENT PLATFORM")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "🏠 Dashboard",
            "📄 Document Summary",
            "💬 Ask Documents"
        ]
    )

    st.divider()

    st.markdown("### ✨ Features")

    st.markdown("""
    - PDF Text Extraction
    - AI Summarization
    - Document Question Answering
    """)

    st.divider()

    st.caption("Version 1.0.0")


# HEADER
st.markdown(
    '<div class="main-title">DocuMind</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Your intelligent AI-powered document assistant.</div>',
    unsafe_allow_html=True
)


# HERO SECTION
st.markdown("""
<div class="hero">
    <h2>Transform Documents Into Knowledge ✨</h2>
    <p>
    Upload your PDF documents, generate intelligent summaries,
    and discover information through simple questions.
    </p>
</div>
""", unsafe_allow_html=True)


# DOCUMENT UPLOAD
st.markdown("### 📂 Upload Your Document")

uploaded_file = st.file_uploader(
    "Choose a PDF document",
    type=["pdf"]
)


# PROCESS PDF
if uploaded_file:

    try:
        reader = PyPDF2.PdfReader(uploaded_file)

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        st.session_state["document_text"] = text
        st.session_state["document_name"] = uploaded_file.name

        st.success("Document uploaded and processed successfully!")

    except Exception as e:
        st.error(f"Unable to read PDF: {e}")


# DOCUMENT INFORMATION
if st.session_state.get("document_text"):

    text = st.session_state["document_text"]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">📄</div>
            <div class="metric-label">Document Uploaded</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(text):,}</div>
            <div class="metric-label">Characters Extracted</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{len(reader.pages)}</div>
            <div class="metric-label">Total Pages</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # DASHBOARD
    if page == "🏠 Dashboard":

        st.markdown("### 👋 Welcome to Your Workspace")

        st.markdown(f"""
        <div class="content-card">
            <h3>📑 Current Document</h3>
            <p>{st.session_state["document_name"]}</p>
            <p style="color:#94A3B8">
            Your document is ready for analysis.
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.info("Choose Document Summary or Ask Documents from the sidebar.")

    # DOCUMENT SUMMARY
    elif page == "📄 Document Summary":

        st.markdown("### 📝 AI Document Summary")

        st.write(
            "Generate a concise summary of your uploaded document."
        )

        if st.button("✨ Generate AI Summary"):

            if text.strip():

                try:
                    with st.spinner("AI is analyzing your document..."):

                        summarizer = load_summarizer()

                        result = summarizer(
                            text[:3000],
                            max_length=150,
                            min_length=40,
                            do_sample=False
                        )

                    st.markdown("#### 📋 Generated Summary")

                    st.markdown(
                        f'<div class="content-card">{result[0]["summary_text"]}</div>',
                        unsafe_allow_html=True
                    )

                except Exception as e:
                    st.error(f"Summary generation failed: {e}")

            else:
                st.warning("No readable text found.")

    # QUESTION ANSWERING
    elif page == "💬 Ask Documents":

        st.markdown("### 💬 Chat With Your Document")

        st.write(
            "Ask a question and find relevant information in your PDF."
        )

        question = st.text_input(
            "Your Question",
            placeholder="Example: What is the main topic of this document?"
        )

        if st.button("🔍 Find Answer"):

            if question.strip():

                sentences = re.split(r'(?<=[.!?])\s+', text)

                stopwords = {
                    "what", "is", "the", "a", "an", "of",
                    "in", "on", "to", "for", "and", "does",
                    "do", "this", "that", "which", "who",
                    "how", "when", "where", "my", "me",
                    "was", "are", "be", "can", "please"
                }

                keywords = [
                    word for word in re.findall(
                        r'\b\w+\b',
                        question.lower()
                    )
                    if word not in stopwords
                ]

                matches = []

                for sentence in sentences:

                    sentence_lower = sentence.lower()

                    score = sum(
                        keyword in sentence_lower
                        for keyword in keywords
                    )

                    if score > 0:
                        matches.append((score, sentence))

                matches.sort(reverse=True, key=lambda x: x[0])

                if matches:

                    st.markdown("#### 💡 Relevant Information")

                    for score, sentence in matches[:3]:

                        st.markdown(
                            f'<div class="content-card">{sentence}</div>',
                            unsafe_allow_html=True
                        )

                else:
                    st.warning(
                        "No relevant information found in this document."
                    )

            else:
                st.warning("Please enter a question.")


else:

    st.info("👆 Upload a PDF document to get started.")

    st.markdown("### 🚀 What You Can Do")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="content-card">
            <h3>📄</h3>
            <b>Upload Documents</b>
            <p style="color:#94A3B8">
            Easily upload and extract PDF content.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="content-card">
            <h3>📝</h3>
            <b>Smart Summaries</b>
            <p style="color:#94A3B8">
            Generate concise AI-powered summaries.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="content-card">
            <h3>💬</h3>
            <b>Ask Questions</b>
            <p style="color:#94A3B8">
            Find relevant information in your PDFs.
            </p>
        </div>
        """, unsafe_allow_html=True)


# FOOTER
st.markdown("""
<div class="footer">
    DOCUMIND © 2026 | AI-POWERED DOCUMENT INTELLIGENCE
</div>
""", unsafe_allow_html=True)
