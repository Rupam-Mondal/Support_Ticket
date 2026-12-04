from langchain_chroma import Chroma
from src.Services.Index_Phase.embeddings import CHROMA_DIR, COLLECTION_NAME, embeddings

vector_db = Chroma(
    collection_name=COLLECTION_NAME,
    persist_directory=str(CHROMA_DIR),
    embedding_function=embeddings,
)


def retrieve_chunks(question: str, k: int = 4, minimum_score: float = 0.35):
    """Return only sufficiently relevant chunks, including relevance scores."""
    results = vector_db.similarity_search_with_relevance_scores(question, k=k)
    return [
        (document, score)
        for document, score in results
        if score >= minimum_score
    ]
