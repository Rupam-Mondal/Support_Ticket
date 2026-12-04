from fastapi import FastAPI ,UploadFile, File, HTTPException , Form
import tempfile
from src.Services.llm.llm import ask_llm
from src.Services.Index_Phase.index_pipeline import index_phase
from src.Services.Retrieve_Phase.similarities_search import retrieve_chunks
from src.Services.Retrieve_Phase.ask_question import llm_response


app = FastAPI()

@app.get("/ping")
def ping_check():
    return {
        "message":"This is for backend check"
    }

@app.get("/chat")
async def chat_with_ai():
    response = await ask_llm()
    return {
        "response":response
    }
   
PATH="data/helpdesk_knowledge_base.md"


@app.post("/index_documents") 
async def indexing():     
    try:
        result = await index_phase(PATH)
        return {
            "message":"Indexed sucessfully",
            **result
        }
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))

@app.post("/ask_question")
async def ask_query(query:str = Form(...)):
    try:
        response = await llm_response(query)
        return {
            "message":"answered successfully",
            "data":response[0]["text"]
        }
    except Exception as e:
        raise HTTPException(status_code=500 , detail=str(e))
