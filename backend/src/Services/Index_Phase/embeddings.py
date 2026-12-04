import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

CHROMA_DIR = Path(__file__).resolve().parents[3] / "data" / "chroma_db"
# Keep the original LangChain collection name so existing local indexes still work.
COLLECTION_NAME = "langchain"

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    api_key=os.getenv("GEMINI_API_KEY"),
)

def vector_embeddings(chunks):
    """Replace the approved index so re-indexing cannot create duplicates."""
    existing_db = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
        embedding_function=embeddings,
    )
    existing_db.delete_collection()

    return Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_DIR),
    )
