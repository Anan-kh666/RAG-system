from llama_index.core import SimpleDirectoryReader
from llama_index.core.node_parser import SemanticSplitterNodeParser
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

def ingest_financial_docs(data_dir: str):
    print("1. Loading documents from data/ ...")
    documents = SimpleDirectoryReader(data_dir).load_data()
    
    print("2. Initializing Local Embedding Model (HuggingFace)...")
    embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")
    
    print("3. Initializing Semantic Splitter...")
    splitter = SemanticSplitterNodeParser(
        buffer_size=1, 
        breakpoint_percentile_threshold=95, 
        embed_model=embed_model
    )

    print("4. Chunking documents...")
    nodes = splitter.get_nodes_from_documents(documents)
    print(f"Created {len(nodes)} chunks.")
    
    return nodes