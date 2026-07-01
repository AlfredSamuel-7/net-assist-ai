import os
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from rag_engine import NetworkRAGEngine

# Load environment variables
load_dotenv()

# App Configuration & Page setup
st.set_page_config(
    page_title="NetAssist AI - Network Troubleshooting Assistant",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium Styling (CSS)
st.markdown("""
<style>
    /* Google Fonts Import */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

    /* Variables and Theme Definitions */
    :root {
        --primary-gradient: linear-gradient(135deg, #6C63FF 0%, #3F37C9 100%);
        --accent-gradient: linear-gradient(135deg, #FF6584 0%, #F72585 100%);
        --glass-bg: rgba(26, 26, 46, 0.65);
        --glass-border: rgba(255, 255, 255, 0.08);
        --glow-shadow: 0 0 20px rgba(108, 99, 255, 0.25);
    }

    /* Core Page Styling */
    .stApp {
        background-color: #0B0B14;
        color: #E2E8F0;
        font-family: 'Inter', sans-serif;
    }

    /* Headers Styling */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        color: #FFFFFF;
    }

    .main-title {
        background: linear-gradient(120deg, #FFFFFF 30%, #8A84FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Outfit', sans-serif;
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0.2rem;
        letter-spacing: -1px;
    }

    .subtitle {
        color: #A0AEC0;
        font-size: 1.15rem;
        margin-bottom: 2rem;
        font-weight: 300;
    }

    /* Sidebar Custom Styling */
    section[data-testid="stSidebar"] {
        background-color: #0F0F23 !important;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #8A84FF;
        font-size: 1.25rem;
        border-bottom: 1px solid rgba(138, 132, 255, 0.2);
        padding-bottom: 0.5rem;
        margin-top: 1.5rem;
    }

    /* Glassmorphic Document Cards */
    .context-card {
        background: var(--glass-bg);
        border: 1px solid var(--glass-border);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(12px);
    }

    .context-card:hover {
        transform: translateY(-2px);
        border-color: rgba(108, 99, 255, 0.4);
        box-shadow: 0 8px 30px rgba(0, 0, 0, 0.4), 0 0 15px rgba(108, 99, 255, 0.1);
    }

    .card-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.75rem;
    }

    .badge-source {
        background: rgba(108, 99, 255, 0.15);
        color: #A5A1FF;
        border: 1px solid rgba(108, 99, 255, 0.3);
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        font-family: 'Outfit', sans-serif;
    }

    .badge-score {
        background: rgba(255, 255, 255, 0.05);
        color: #CBD5E0;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
    }

    .card-content {
        color: #E2E8F0;
        font-size: 0.9rem;
        line-height: 1.5;
        white-space: pre-wrap;
    }

    /* Custom Answer Box */
    .answer-container {
        background: linear-gradient(180deg, rgba(26, 26, 58, 0.8) 0%, rgba(15, 15, 35, 0.8) 100%);
        border: 1px solid rgba(138, 132, 255, 0.25);
        border-radius: 16px;
        padding: 2rem;
        box-shadow: var(--glow-shadow);
        backdrop-filter: blur(16px);
        margin-top: 1.5rem;
    }

    /* Info Alerts */
    .info-banner {
        background: rgba(108, 99, 255, 0.08);
        border-left: 4px solid #6C63FF;
        padding: 1rem;
        border-radius: 0 8px 8px 0;
        margin-bottom: 1.5rem;
    }

    /* Quick Question Badges */
    .query-suggestion {
        display: inline-block;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 0.4rem 1rem;
        margin: 0.25rem;
        color: #A0AEC0;
        cursor: pointer;
        transition: all 0.2s;
        font-size: 0.85rem;
    }

    .query-suggestion:hover {
        background: rgba(108, 99, 255, 0.15);
        border-color: #6C63FF;
        color: #FFFFFF;
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)

# Initialize RAG Engine
@st.cache_resource
def get_rag_engine():
    engine = NetworkRAGEngine(db_path="chroma_db", collection_name="network_knowledge")
    # Automatically run initial index if collection is empty
    if engine.get_collection_count() == 0:
        engine.index_knowledge_base("knowledge")
    return engine

try:
    rag_engine = get_rag_engine()
except Exception as e:
    st.error(f"Error initializing RAG engine: {e}")
    rag_engine = None

# Sidebar Setup
with st.sidebar:
    st.image("https://img.icons8.com/color/120/networking.png", width=60)
    st.markdown("### Config Panel")
    
    # API Key Input
    # Try to load API key from environment variable first
    default_key = os.getenv("GEMINI_API_KEY", "")
    api_key_input = st.text_input(
        "Gemini API Key",
        value=default_key,
        type="password",
        help="Provide your Gemini API key. Alternatively, set GEMINI_API_KEY in a .env file."
    )
    
    st.markdown("### Database Status")
    if rag_engine:
        doc_count = rag_engine.get_collection_count()
        st.metric(label="Indexed Chunks", value=doc_count)
        
        # Option to re-index files
        st.markdown("Need to update knowledge base? Add files to `knowledge/` and click below:")
        if st.button("🔄 Re-index Knowledge Base", use_container_width=True):
            with st.spinner("Scanning and embedding files..."):
                rag_engine.index_knowledge_base("knowledge")
                st.success("Indexing complete!")
                st.rerun()
    else:
        st.error("ChromaDB / Model failed to load.")

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.8rem; color:#718096;'>
        <b>Tech Stack:</b><br/>
        • Streamlit Frontend<br/>
        • Sentence Transformers<br/>
        • ChromaDB (Local Store)<br/>
        • Google Gemini LLM
    </div>
    """, unsafe_allow_html=True)

# Main Application Title
st.markdown("<div class='main-title'>NetAssist AI</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Intelligent RAG-Based Network Troubleshooting Assistant</div>", unsafe_allow_html=True)

# Explanation Banner
st.markdown("""
<div class='info-banner'>
    💡 <b>How it works:</b> Ask questions about networking issues (e.g., DNS, IP conflicts, packet loss). 
    The app will search your local markdown knowledge base, retrieve relevant sections, and use the Google Gemini LLM to construct a tailored troubleshooting solution.
</div>
""", unsafe_allow_html=True)

# Pre-defined query suggestion chips
st.markdown("##### Quick Suggestions")
suggestions = [
    "How do I flush DNS cache on Windows?",
    "What are the symptoms of an IP address conflict?",
    "How can I troubleshoot packet loss with traceroute?",
    "What causes DHCP server conflicts?"
]

cols = st.columns(len(suggestions))
clicked_suggestion = None
for idx, sug in enumerate(suggestions):
    if cols[idx].button(sug, key=f"sug_{idx}", use_container_width=True):
        clicked_suggestion = sug

# User Input text box
user_query = st.chat_input("Describe the network issue or ask a question...")

# Handle click suggestions
if clicked_suggestion:
    # Trigger submission of suggestion
    query_to_run = clicked_suggestion
else:
    query_to_run = user_query

if query_to_run:
    st.markdown(f"### 🔍 Searching & Generating for: *\"{query_to_run}\"*")
    
    if not rag_engine:
        st.error("RAG Engine is not available.")
    else:
        # Step 1: Retrieve context
        with st.spinner("Retrieving relevant context from database..."):
            retrieved_docs = rag_engine.retrieve_relevant_context(query_to_run, top_k=3)
        
        # Layout: 2 columns (Left: Generated Answer, Right: Retrieved Context Chunks)
        col_ans, col_ctx = st.columns([3, 2])
        
        with col_ctx:
            st.markdown("### 📚 Retrieved Context")
            if not retrieved_docs:
                st.warning("No relevant knowledge base chunks found. The model will respond using default training data.")
            else:
                for idx, doc in enumerate(retrieved_docs):
                    source = doc["metadata"].get("source", "Unknown")
                    section = doc["metadata"].get("section", "General")
                    text = doc["text"]
                    distance = doc.get("distance", 0.0)
                    
                    # Convert L2 distance to a pseudo-similarity percentage for user readability
                    similarity = max(0.0, 1.0 - distance) * 100
                    
                    st.markdown(f"""
                    <div class="context-card">
                        <div class="card-meta">
                            <span class="badge-source">{source} > {section}</span>
                            <span class="badge-score">Match: {similarity:.1f}%</span>
                        </div>
                        <div class="card-content">{text}</div>
                    </div>
                    """, unsafe_allow_html=True)

        with col_ans:
            st.markdown("### 🤖 Assistant Troubleshooting Guide")
            
            # Step 2: Set up LLM connection
            if not api_key_input:
                st.warning("⚠️ Google Gemini API Key is missing. Please set it in the sidebar or `.env` file.")
            else:
                with st.spinner("Generating step-by-step troubleshooting response..."):
                    try:
                        # Assemble prompt with context
                        context_str = "\n\n---\n\n".join([doc["text"] for doc in retrieved_docs])
                        
                        system_instructions = (
                            "You are an expert Network Troubleshooting Assistant.\n"
                            "Your goal is to guide the user step-by-step in resolving network problems.\n"
                            "Use the retrieved Context Chunks as your primary knowledge source.\n"
                            "If the Context Chunks are relevant, refer to them and structure your troubleshooting guide accordingly.\n"
                            "If the Context Chunks do not contain the answer, you may use your general network knowledge, but you MUST state that clearly at the start of your response."
                        )
                        
                        prompt = f"""
Context Chunks:
{context_str}

User Question:
{query_to_run}

Please provide a clear, professional, step-by-step troubleshooting guide based on the above information:
"""
                        
                        # Call Gemini API using the new google-genai SDK
                        client = genai.Client(api_key=api_key_input)
                        response = client.models.generate_content(
                            model="gemini-2.5-flash",
                            contents=prompt,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instructions,
                                temperature=0.2,
                            )
                        )
                        
                        # Render response in a styled container
                        st.markdown(f"""
                        <div class="answer-container">
                            {response.text}
                        </div>
                        """, unsafe_allow_html=True)
                        
                    except Exception as e:
                        st.error(f"Error calling Gemini API: {e}")
                        st.info("Check your API key and network connection.")
