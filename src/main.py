from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import List, Dict
import shutil

from rag_pipeline import setup_persistent_index
from llama_index.core.llms import ChatMessage
from llama_index.core import SimpleDirectoryReader, Settings
from llama_index.core.node_parser import SemanticSplitterNodeParser

app = FastAPI(title="Production Finance AI API")

print("Loading Vector Database...")
index = setup_persistent_index()

# 🚨 CHANGED: We upgrade to a Chat Engine with built-in memory
chat_engine = index.as_chat_engine(chat_mode="context", system_prompt="You are a professional financial AI.")
print("API is ready!")

# --- DEFINING OUR DATA EXPECTATIONS ---
class ChatRequest(BaseModel):
    question: str
    history: List[Dict[str, str]] = [] # Allows the frontend to send past messages

# --- ENDPOINT 1: Chat with Memory ---
@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        # Convert the frontend's history into LlamaIndex's memory format
        chat_history = [
            ChatMessage(role=msg["role"], content=msg["content"]) 
            for msg in request.history
        ]
        # Query Qwen3 with the history attached
        response = chat_engine.chat(request.question, chat_history=chat_history)
        return {"answer": str(response)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- ENDPOINT 2: Drag-and-Drop Uploader ---
@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # 1. Save the file to your data folder
        file_path = f"../data/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 2. Read only this new file
        documents = SimpleDirectoryReader(input_files=[file_path]).load_data()
        
        # 3. Chunk it using the exact same semantic settings
        splitter = SemanticSplitterNodeParser(
            buffer_size=1, 
            breakpoint_percentile_threshold=95, 
            embed_model=Settings.embed_model
        )
        nodes = splitter.get_nodes_from_documents(documents)
        
        # 4. Inject it into the live database instantly
        index.insert_nodes(nodes)
        
        return {"message": f"Successfully memorized {file.filename}!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))