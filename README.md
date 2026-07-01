# NetAssist AI: Network Troubleshooting Assistant

NetAssist AI is a simple, beginner-friendly **Retrieval-Augmented Generation (RAG)** application designed to help network engineers and system administrators debug network connectivity issues (like DNS resolution, IP address conflicts, and packet loss/latency) using a local knowledge base.

It utilizes **Sentence Transformers** for generating local text embeddings, **ChromaDB** as a vector database for storage and retrieval, and the **Google Gemini API** (`gemini-2.5-flash`) for creating tailored step-by-step troubleshooting guides.

---

## Folder Structure

```text
NET assist AI/
├── knowledge/                     # Markdown files containing local knowledge
│   ├── dns_issues.md
│   ├── ip_conflicts.md
│   └── packet_loss.md
├── src/
│   ├── __init__.py
│   ├── rag_engine.py              # Logic for chunking, embedding, indexing, and retrieval
│   └── app.py                     # Streamlit frontend UI & LLM interaction
├── .env.template                  # Template for credentials
├── requirements.txt               # Python package dependencies
└── README.md                      # Instructions on how to run the app
```

---

## Prerequisites

- **Python 3.8+** (Python 3.10 or 3.11 is recommended)
- A **Google Gemini API Key** (Get one from [Google AI Studio](https://aistudio.google.com/))

---

## Installation & Setup

1. **Clone or Open this folder** in your terminal.

2. **Create a virtual environment:**
   ```bash
   # On Windows
   python -m venv .venv

   # On macOS/Linux
   python3 -m venv .venv
   ```

3. **Activate the virtual environment:**
   ```bash
   # On Windows (Command Prompt)
   .venv\Scripts\activate
   
   # On Windows (PowerShell)
   .venv\Scripts\Activate.ps1

   # On macOS/Linux
   source .venv/bin/activate
   ```

4. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure your API Key:**
   - Copy `.env.template` to a new file named `.env`:
     ```bash
     cp .env.template .env
     ```
   - Open `.env` and replace `your_gemini_api_key_here` with your actual Google Gemini API key:
     ```env
     GEMINI_API_KEY=AIzaSy...
     ```
   - *Note: You can also enter the API key in the sidebar of the Streamlit application directly if you do not want to set it in the `.env` file.*

---

## Running the Application

1. Make sure your virtual environment is active.
2. Run the Streamlit server:
   ```bash
   streamlit run src/app.py
   ```
3. Open your browser to the local server URL (usually `http://localhost:8501`).

---

## How It Works

1. **Document Ingestion:** The app reads all markdown (`.md`) files inside the `knowledge/` directory.
2. **Semantic Chunking:** The `rag_engine.py` splits markdown files by markdown headings (`#`, `##`, `###`) to create meaningful, context-preserving segments.
3. **Local Embedding Generation:** Using the `sentence-transformers/all-MiniLM-L6-v2` model, the text chunks are converted into 384-dimensional dense vector embeddings.
4. **Vector Storage:** The embeddings and text metadata are stored in a local **ChromaDB** instance (`chroma_db/` directory).
5. **Similarity Retrieval:** When you enter a query, the RAG engine converts the query to an embedding, searches ChromaDB, and returns the top 3 most relevant context chunks.
6. **LLM Generation:** The retrieved chunks are structured into a prompt and sent to Gemini (`gemini-2.5-flash`) to generate a clear, step-by-step troubleshooting response.
