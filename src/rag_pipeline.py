import os
import chromadb
from llama_index.core import VectorStoreIndex, Settings, StorageContext
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from ingestion import ingest_financial_docs

def setup_persistent_index():
    print("--- Starting Persistent RAG Setup ---")
    Settings.llm = Ollama(model="qwen3-coder:latest", request_timeout=300.0) 
    Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

    db_path = "../chroma_db"
    db = chromadb.PersistentClient(path=db_path)
    chroma_collection = db.get_or_create_collection("finance_report")
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    
    if chroma_collection.count() == 0:
        print("Database empty. Running initial ingestion...")
        nodes = ingest_financial_docs("../data") 
        storage_context = StorageContext.from_defaults(vector_store=vector_store)
        index = VectorStoreIndex(nodes, storage_context=storage_context)
    else:
        print(f"Found existing database with {chroma_collection.count()} chunks.")
        index = VectorStoreIndex.from_vector_store(vector_store=vector_store)

    # 🚨 CHANGED: We now return the raw index so the API can add files to it
    return index