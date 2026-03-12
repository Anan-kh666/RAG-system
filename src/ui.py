import streamlit as st
import requests

API_CHAT_URL = "http://localhost:8000/api/chat"
API_UPLOAD_URL = "http://localhost:8000/api/upload"

st.set_page_config(page_title="Finance RAG Pro", page_icon="📈", layout="wide")
st.title("📈 Finance RAG Professional")

with st.sidebar:
    st.header("📄 Add Knowledge")
    st.markdown("Upload new reports to the AI's memory.")
    
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
    
    if st.button("Memorize Document"):
        if uploaded_file:
            with st.spinner("Chunking and saving to Vector DB..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                response = requests.post(API_UPLOAD_URL, files=files)
                
                if response.status_code == 200:
                    st.success(response.json()["message"])
                else:
                    st.error("Failed to upload document.")
        else:
            st.warning("Select a file first!")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your documents..."):

    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Qwen3 is analyzing..."):
            payload = {
                "question": prompt,
                "history": st.session_state.messages[:-1] 
            }
            
            try:
                response = requests.post(API_CHAT_URL, json=payload)
                if response.status_code == 200:
                    answer = response.json()["answer"]
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.error(f"API Error: {response.status_code}")
            except requests.exceptions.ConnectionError:
                st.error("❌ Could not connect to API. Is FastAPI running?")