from langchain_chroma import Chroma
from src.Services.Index_Phase.embeddings import embeddings

CHROMA_DIR="./data/chroma_db"

vector_db = Chroma(
    persist_directory=CHROMA_DIR,
    embedding_function=embeddings
)

def retrieve_chunks(question:str , k:int=3):
    return vector_db.similarity_search(
        question,
        k=k
    )