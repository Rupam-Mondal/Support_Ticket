from src.Services.Index_Phase.chunk import chunking
from src.Services.Index_Phase.load import load_data
from src.Services.Index_Phase.embeddings import vector_embeddings


async def index_phase(file_path):
    documents = load_data(file_path)
    chunks = chunking(documents)
    vector_db = vector_embeddings(chunks)
    return {
        "message":"indexing phase is done",
        "chunks_number":len(chunks)
    }