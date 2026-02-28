import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(page_title="YouTube RAG Chat")
st.title("YouTube Video RAG Chatbot")
st.write("Powered by FastAPI, Streamlit, and Groq")


if "messages" not in st.session_state:
    st.session_state.messages = []
if "video_processed" not in st.session_state:
    st.session_state.video_processed = False


with st.sidebar:
    st.header("Video Setup")
    video_url = st.text_input("Enter YouTube Video URL:")
    
    if st.button("Process Video"):
        if video_url:
            with st.spinner("Fetching transcript and building vector database"):
                try:
                    res = requests.post(f"{API_URL}/process_video", json={"url": video_url})
                    if res.status_code == 200:
                        st.success("Video processed successfully! You can now ask questions.")
                        st.session_state.video_processed = True
                        st.session_state.messages = [] 
                    else:
                        st.error(f"Error: {res.json().get('detail')}")
                except Exception as e:
                    st.error("Failed to connect to backend. Is FastAPI running?")
        else:
            st.warning("Please enter a URL first.")


if st.session_state.video_processed:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    if prompt := st.chat_input("Ask a question about the video"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking"):
                try:
                    res = requests.post(f"{API_URL}/chat", json={"question": prompt})
                    if res.status_code == 200:
                        answer = res.json().get("answer")
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                    else:
                        st.error(f"Error: {res.json().get('detail')}")
                except Exception as e:
                    st.error("Failed to connect to backend. Is FastAPI running?")
else:
    st.info("Please enter a YouTube URL in the sidebar and click 'Process Video' to get started.")






 