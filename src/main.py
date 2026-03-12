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


chat_engine = index.as_chat_engine(chat_mode="context", system_prompt="You are a professional financial AI.")
print("API is ready!")


class ChatRequest(BaseModel):
    question: str
    history: List[Dict[str, str]] = []


@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        chat_history = [
            ChatMessage(role=msg["role"], content=msg["content"]) 
            for msg in request.history
        ]
        response = chat_engine.chat(request.question, chat_history=chat_history)
        return {"answer": str(response)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        file_path = f"../data/{file.filename}"
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        documents = SimpleDirectoryReader(input_files=[file_path]).load_data()

        splitter = SemanticSplitterNodeParser(
            buffer_size=1, 
            breakpoint_percentile_threshold=95, 
            embed_model=Settings.embed_model
        )
        nodes = splitter.get_nodes_from_documents(documents)

        index.insert_nodes(nodes)
        
        return {"message": f"Successfully memorized {file.filename}!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))