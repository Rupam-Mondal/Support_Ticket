import os
from src.Services.Retrieve_Phase.similarities_search import retrieve_chunks
from langchain.chat_models import init_chat_model
from src.config.prompt import get_prompt
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

llm = init_chat_model(
    model="gemini-3.5-flash-lite",
    model_provider="google_genai",
    api_key=api_key 
)

async def llm_response(query: str):
    query = query.strip()
    docs = retrieve_chunks(query , 6)

    context = "\n\n".join(doc.page_content for doc in docs)
    prompt = get_prompt(query , context)
    response = llm.invoke(
        prompt
    )
    return response.content

