import os
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")




async def ask_llm():
    llm = init_chat_model(
        model="gemini-3.5-flash-lite",
        model_provider="google_genai",
        api_key=api_key
    )
    response = llm.invoke("Hi bro")
    return response