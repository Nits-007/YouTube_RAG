from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import VideoUnavailable
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_classic.chains import create_retrieval_chain
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv


load_dotenv()

app = FastAPI(title="YouTube RAG API")


vector_store = None


class VideoRequest(BaseModel):
    url: str

class ChatRequest(BaseModel):
    question: str

def get_video_id(url: str) -> str:
   
    if "v=" in url:
        return url.split("v=")[1][:11]
    elif "youtu.be/" in url:
        return url.split("youtu.be/")[1][:11]
    return ""

@app.post("/process_video")
def process_video(req: VideoRequest):
    global vector_store
    video_id = get_video_id(req.url)
    
    if not video_id:
        raise HTTPException(status_code=400, detail="Invalid YouTube URL. Please provide a valid link.")

    try:
        # Fetch transcript
        api = YouTubeTranscriptApi()

        try:
            transcript_list = api.fetch(video_id)
        except VideoUnavailable:
            raise Exception("Video unavailable or has no transcript.")

        transcript_text = ""
        for d in transcript_list:
            #[{'text': 'Hello everyone', 'start': 0.0},{'text': 'welcome to the video', 'start': 2.1}]
            if isinstance(d, dict):
                transcript_text += d['text'] + " "
            else:
                # Transcript( text="Hello everyone", start=0.0)
                transcript_text += d.text + " " # Access as attribute if it's an object

        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_text(transcript_text)

        # Create Embeddings & Store in FAISS Vector DB
        
        embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        vector_store = FAISS.from_texts(chunks, embeddings)

        return {"message": "Video processed successfully", "chunks_created": len(chunks)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process video: {str(e)}")

@app.post("/chat")
def chat(req: ChatRequest):
    global vector_store
    if not vector_store:
        raise HTTPException(status_code=400, detail="Please process a video first.")

    llm = ChatGroq(
        groq_api_key=os.getenv("GROQ_API_KEY"), 
        model_name="llama-3.1-8b-instant"
    )

    prompt = ChatPromptTemplate.from_template("""
    Answer the following question based ONLY on the provided context from the YouTube video.
    If the answer is not in the context, say "I cannot answer this based on the video context."
    
    <context>
    {context}
    </context>
    
    Question: {input}
    """)

    # Create the RAG chain
    document_chain = create_stuff_documents_chain(llm, prompt)
    retriever = vector_store.as_retriever()
    retrieval_chain = create_retrieval_chain(retriever, document_chain)

    # Get the response
    response = retrieval_chain.invoke({"input": req.question})

    return {"answer": response["answer"]}
