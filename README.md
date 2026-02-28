🎥 YouTube Video RAG Chatbot

An AI-powered chatbot that allows you to "talk" to any YouTube video. Using Retrieval-Augmented Generation (RAG), the app fetches video transcripts, indexes them into a vector database, and uses Llama 3 via Groq to answer questions based strictly on the video content.


✨ Features

Instant Transcript Indexing: Automatically fetches and processes YouTube transcripts.
Semantic Search: Uses all-MiniLM-L6-v2 embeddings for accurate context retrieval.
Fast Inference: Powered by Groq for near-instant responses.
Built-in Memory: Maintains a chat history for a seamless conversational experience.


🚀 Getting Started

  1. Prerequisites
    Python 3.10 or higher
    A Groq API Key (Get one for free at console.groq.com)

  2. Installation
    Clone the repository and navigate into the project folder:
      git clone https://github.com/Nits-007/YouTube_RAG.git
      cd YouTube_RAG
  
  3. Setup Environment
    Create a virtual environment and install the required dependencies:
      Create venv
        python -m venv venv
      Activate venv (Windows)
        venv\Scripts\activate
      Activate venv (Mac/Linux)
        source venv/bin/activate
      Install dependencies
        pip install -r requirements.txt
  
  4. Configuration
    Create a .env file in the root directory and add your Groq API key:
      GROQ_API_KEY=paste_your_key_here


🛠️ Usage

To run the app locally, execute
  uvicorn main:app --reload
  streamlit run app.py

Paste a YouTube URL in the sidebar.
Click "Process Video".
Once the "Ready to chat!" message appears, start asking questions in the chat box!


📦 Tech Stack

Frontend: Streamlit

LLM: Groq (Llama-3.1-8b-instant)

Orchestration: LangChain

Vector Database: FAISS

Embeddings: HuggingFace (all-MiniLM-L6-v2)
         
